import hashlib
import pytest
from src.ingest import build_chunks, split_long_text


def test_chunk_generation_count():
    sample_text = "BLOCK TRANSACTION GEATER THAN 1,00,000 and inform the user" * 200
    chunks = split_long_text(sample_text)
    assert len(chunks) >= 8, f"Expected at least 8 chunks, got {len(chunks)}"


def test_html_tag_stripping():
    chunks = build_chunks("gateway-errors.html")
    assert len(chunks) > 0
    assert "<h1>" not in chunks[0]["text"] and "<p>" not in chunks[0]["text"]


def test_deterministic_id_and_hash():
    chunks_run_1 = build_chunks("chargeback-sop.md")
    chunks_run_2 = build_chunks("chargeback-sop.md")
    assert chunks_run_1[0]["chunk_id"] == "chargeback-sop_sec_0"
    assert chunks_run_1[0]["content_hash"] == chunks_run_2[0]["content_hash"]


def test_rbac_metadata_tagging():
    hr_chunks = build_chunks("ops-compensation.md")
    assert hr_chunks[0]["role"] == "hr"


def test_hash_sensitivity_on_edit():
    original = "[UPI Limits > Daily Cap] Standard UPI limit is 1,00,000 INR."
    edited = "[UPI Limits > Daily Cap] Standard UPI limit is 2,00,000 INR."
    h1 = hashlib.sha256(original.encode("utf-8")).hexdigest()[:16]
    h2 = hashlib.sha256(edited.encode("utf-8")).hexdigest()[:16]
    assert h1 != h2


def test_unregistered_document_rejected():
    with pytest.raises(KeyError):
        build_chunks("unregistered_doc.md")


if __name__ == "__main__":
    test_chunk_generation_count()
    test_html_tag_stripping()
    test_deterministic_id_and_hash()
    test_rbac_metadata_tagging()
    test_hash_sensitivity_on_edit()
    test_unregistered_document_rejected()
    print("All 6 ingestion tests passed!")

