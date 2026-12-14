"""Tests for the chapter 14 offline helpers in trailhead_ai.ch14_documents, on an author-written fixture."""
import json
from pathlib import Path

from trailhead_ai.ch14_documents import chunk_markdown, citation, field_value, fields_needing_review, split_pages

FIXTURE = json.loads((Path(__file__).resolve().parents[2] / "labs" / "ch14" / "fixtures" / "damage_form_result.json").read_text())
CONTENT = FIXTURE["result"]["contents"][0]


def test_field_value_reads_the_typed_value():
    fields = CONTENT["fields"]
    assert field_value(fields["BookingNumber"]) == "TG-2027-00418"
    assert field_value(fields["TotalFeesEur"]) == 62
    assert field_value(fields["CustomerInformed"]) is True
    assert field_value(fields["StaffName"]) is None


def test_review_list_uses_thresholds_by_criticality():
    criticality = {"TotalFeesEur": "critical", "BookingNumber": "important", "CustomerInformed": "non_critical"}
    assert fields_needing_review(CONTENT["fields"], criticality) == [
        ("DamageType", "no confidence score"),
        ("StaffName", "no value"),
        ("TotalFeesEur", "confidence 0.84 below 0.90"),
    ]


def test_the_same_confidence_passes_at_a_lower_criticality():
    criticality = {"TotalFeesEur": "important"}
    names = [name for name, _ in fields_needing_review(CONTENT["fields"], criticality)]
    assert "TotalFeesEur" not in names
    assert "CustomerInformed" in names       # 0.76 is below the default threshold of 0.80


def test_split_pages_reads_page_numbers_and_removes_comments():
    pages = split_pages(CONTENT["markdown"])
    assert [p["page"] for p in pages] == [1, 2]
    assert all("<!--" not in p["text"] for p in pages)
    assert pages[1]["text"].startswith("## Fees")


def test_split_pages_falls_back_to_position():
    assert split_pages("first<!-- PageBreak -->second<!-- PageBreak -->  ") == [
        {"page": 1, "text": "first"}, {"page": 2, "text": "second"}]


def test_chunks_follow_headings_and_keep_tables_whole():
    chunks = chunk_markdown(CONTENT["markdown"], "damage_form.pdf")
    assert [(c["page"], c["heading"]) for c in chunks] == [
        (1, "Damage report"), (1, "Findings"), (2, "Fees"), (2, "Customer statement")]
    findings = chunks[1]["text"]
    assert findings.count("<table>") == 1 and findings.count("</table>") == 1
    assert "Total fees: 62 euros" in chunks[2]["text"]
    assert "☒ Customer was informed of the fees" in chunks[3]["text"]


def test_every_chunk_has_a_citation():
    chunks = chunk_markdown(CONTENT["markdown"], "damage_form.pdf")
    assert citation(chunks[2]) == "damage_form.pdf, page 2, Fees"
    assert citation({"source": "a.pdf", "page": 1, "heading": "", "text": "x"}) == "a.pdf, page 1"
