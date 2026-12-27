"""Document ingestion and chunk construction for the Nexafin knowledge base."""

import hashlib
import os
import re
from pathlib import Path
from bs4 import BeautifulSoup

BASE_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = str(BASE_DIR / "data" / "nexafin_docs")
MAX_WORDS = 150
OVERLAP_WORDS = 25

DOC_REGISTRY = {
    "upi-limits.md": {"title": "UPI Transaction Limits", "dept": "payments", "role": "public", "updated": "2026-01-10"},
    "kyc-guide.txt": {"title": "Merchant KYC Guide", "dept": "onboarding", "role": "public", "updated": "2026-01-12"},
    "gateway-errors.html": {"title": "Payment Gateway Errors", "dept": "engineering", "role": "support-agent", "updated": "2026-01-15"},
    "chargeback-sop.md": {"title": "Chargeback Handling SOP", "dept": "disputes", "role": "support-agent", "updated": "2026-01-18"},
    "fraud-triggers.md": {"title": "Automated Fraud Rules", "dept": "risk", "role": "compliance", "updated": "2026-01-20"},
    "ops-compensation.md": {"title": "Ops Shift & Bonus Policy", "dept": "hr", "role": "hr", "updated": "2026-01-22"},
}

def ensure_sample_docs():
    """Create the configured sample documents when they are absent."""
    os.makedirs(DOCS_DIR, exist_ok=True)
    samples = {
        "upi-limits.md": "# UPI Transaction Limits\n## Standard Users\nIndividual users can transfer up to 1,00,000 INR per day across 20 transactions.",
        "kyc-guide.txt": "Merchant KYC Guide\nMerchants must submit PAN, Aadhaar, and a valid GST certificate before enabling live payouts.",
        "gateway-errors.html": "<html><body><h1>Payment Gateway Errors</h1><h2>Error PS-104</h2><p>Bank server timeout. Ask the customer to wait 5 minutes before retrying.</p></body></html>",
        "chargeback-sop.md": "# Chargeback Handling SOP\n## High Value Disputes\nAny chargeback above 25,000 INR requires manual L2 review within 24 hours.",
        "fraud-triggers.md": "# Automated Fraud Rules\n## Velocity Checks\nBlock accounts with 5 or more failed UPI PIN attempts in 10 minutes.",
        "ops-compensation.md": "# Ops Shift & Bonus Policy\n## Night Shift Allowance\nConfidential: Payment Ops engineers receive 800 INR per shift for night duty.",
    }
    for fname, body in samples.items():
        path = os.path.join(DOCS_DIR, fname)
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                f.write(body)

def parse_md(path):
    """Read and return a Markdown document as text.

    Args:
        path: Path to the Markdown file.

    Returns:
        The file contents.
    """
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def parse_txt(path):
    """Read a text document and convert it to Markdown-like headings.

    Args:
        path: Path to the text file.

    Returns:
        The first non-empty line as a level-one heading, followed by the
        remaining lines under a general guidelines heading.
    """
    with open(path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f if line.strip()]
    if not lines:
        return ""
    return f"# {lines[0]}\n\n## General Guidelines\n" + "\n".join(lines[1:])

def parse_html(path):
    """Extract headings and paragraphs from an HTML document as Markdown.

    Args:
        path: Path to the HTML file.

    Returns:
        Extracted level-one/level-two headings and paragraphs joined as text.
    """
    with open(path, "r", encoding="utf-8") as f:
        soup = BeautifulSoup(f.read(), "html.parser")
    blocks = []
    for tag in soup.find_all(["h1", "h2", "p"]):
        prefix = {"h1": "# ", "h2": "## "}.get(tag.name, "")
        blocks.append(prefix + tag.get_text(" ", strip=True))
    return "\n\n".join(blocks)

PARSERS = {
    ".md": parse_md,
    ".txt": parse_txt,
    ".html": parse_html,
}

def ingest_file(filename):
    """Parse one registered document directory file according to its extension.

    Args:
        filename: Name of a file in ``DOCS_DIR``.

    Returns:
        Parsed document text.

    Raises:
        ValueError: If the file extension has no configured parser.
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext not in PARSERS:
        raise ValueError(f"Unsupported format: {ext}")
    return PARSERS[ext](os.path.join(DOCS_DIR, filename))

def split_long_text(text, max_words=MAX_WORDS, overlap=OVERLAP_WORDS):
    """Split text into overlapping word windows.

    Args:
        text: Text to split.
        max_words: Maximum words in each window.
        overlap: Number of words shared by consecutive windows.

    Returns:
        A list containing the original text or one or more word windows.
    """
    words = text.split()
    if len(words) <= max_words:
        return [text]
    step = max_words - overlap
    return [" ".join(words[i : i + max_words]) for i in range(0, len(words), step)]

def build_chunks(filename):
    """Build indexed chunk dictionaries for a registered document.

    Args:
        filename: Name of a document in ``DOC_REGISTRY``.

    Returns:
        Chunk dictionaries containing identifiers, source metadata, text, and
        word counts.

    Raises:
        KeyError: If the document is not registered.
    """
    fname = os.path.basename(filename)
    if fname not in DOC_REGISTRY:
        raise KeyError(f"Unregistered document: {fname}")

    meta = DOC_REGISTRY[fname]
    raw = ingest_file(fname)
    sections = re.split(r"^## ", raw, flags=re.M)[1:]

    chunks = []
    base_name = os.path.splitext(fname)[0]

    for i, sec in enumerate(sections):
        heading, _, body = sec.partition("\n")
        clean_body = " ".join(body.split())
        if not clean_body:
            continue

        windows = split_long_text(clean_body)
        for w_idx, window in enumerate(windows):
            text = f"[{meta['title']} > {heading.strip()}] {window}"
            content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
            chunk_id = f"{base_name}_sec_{i}" if len(windows) == 1 else f"{base_name}_sec_{i}_w{w_idx}"

            chunks.append({
                "chunk_id": chunk_id,
                "content_hash": content_hash,
                "source_file": fname,
                "title": meta["title"],
                "section": heading.strip(),
                "text": text,
                "dept": meta["dept"],
                "role": meta["role"],
                "updated": meta["updated"],
                "word_count": len(window.split()),
            })
    return chunks

def ingest_all():
    """Ensure sample documents exist and build chunks for all registered files.

    Returns:
        Combined chunk dictionaries for every registered document.
    """
    ensure_sample_docs()
    all_chunks = []
    for fname in DOC_REGISTRY:
        all_chunks.extend(build_chunks(fname))
    return all_chunks

if __name__ == "__main__":
    chunks = ingest_all()
    print(f"Ingested {len(chunks)} chunks across {len(DOC_REGISTRY)} documents.")

