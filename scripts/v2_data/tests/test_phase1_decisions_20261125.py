"""Schema tests for Command 9 (2026-11-25): REL_PRE_EVENT code and the record-correction pattern. Synthetic only."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import v2_schema  # noqa: E402

T0 = "2027-01-01T00:00:00Z"
CHAIN = ["DISCOVERED", "URL_CANONICAL", "FETCH_PENDING", "TEXT_OK", "AUTO_QC", "RELEVANCE_PENDING"]


def rows(aid="SYN-A1"):
    return [dict(qc_row_id=f"QC-{aid}-{i:02d}", article_id=aid, state=s, flags=[], decided_by="RULE", decided_utc=T0)
            for i, s in enumerate(CHAIN, start=1)]


def human(aid, n, state, code, sup, note="CORRECTION: evidence + reason"):
    return dict(qc_row_id=f"QC-{aid}-{n:02d}", article_id=aid, state=state, reason_code=code, flags=[],
                rule_id="PHASE1-CORRECTION-v1", decided_by="HUMAN", reviewer_role="R1-researcher-decision",
                decided_utc=T0, supersedes_qc_row_id=sup, note=note)


class Phase1DecisionSchemaTests(unittest.TestCase):
    def _validate(self, qc):
        with tempfile.TemporaryDirectory() as d:
            v2_schema.append_rows(os.path.join(d, "qc_states.csv"), "qc_states", qc)
            return v2_schema.validate_dir(d)

    def test_rel_pre_event_is_a_valid_reason_code(self):
        self.assertIn("REL_PRE_EVENT", v2_schema.REASON_CODES)
        qc = rows() + [dict(qc_row_id="QC-SYN-A1-07", article_id="SYN-A1", state="INELIGIBLE",
                            reason_code="REL_PRE_EVENT", flags=[], decided_by="HUMAN", reviewer_role="R1",
                            decided_utc=T0)]
        self.assertTrue(self._validate(qc)["valid"])

    def test_existing_codes_unchanged(self):
        for code in ("REL_OFF_EVENT", "REL_PASSING_MENTION", "REL_MULTI_STORY", "NOT_AN_ARTICLE", "UNREADABLE",
                     "BODY_MISMATCH", "TEXT_PARTIAL_TEASER"):
            self.assertIn(code, v2_schema.REASON_CODES)

    def test_unreadable_correction_supersedes_and_keeps_history(self):
        qc = rows() + [human("SYN-A1", 7, "TEXT_FAILED", "UNREADABLE", "QC-SYN-A1-06")]
        rep = self._validate(qc)
        self.assertTrue(rep["valid"], rep["errors"])
        self.assertEqual(rep["derived_current_qc_state"]["SYN-A1"], "TEXT_FAILED")
        self.assertEqual(rep["row_counts"]["qc_states"], 7)  # superseded row kept

    def test_teaser_and_mismatch_corrections_valid(self):
        qc = rows("SYN-T") + [human("SYN-T", 7, "TEXT_PARTIAL", "TEXT_PARTIAL_TEASER", "QC-SYN-T-06")] \
            + rows("SYN-M") + [human("SYN-M", 7, "TEXT_FAILED", "BODY_MISMATCH", "QC-SYN-M-06")]
        self.assertTrue(self._validate(qc)["valid"])

    def test_correction_without_reason_code_or_note_rejected(self):
        rep = self._validate(rows() + [human("SYN-A1", 7, "TEXT_FAILED", "", "QC-SYN-A1-06")])
        self.assertFalse(rep["valid"])
        rep = self._validate(rows() + [human("SYN-A1", 7, "TEXT_FAILED", "UNREADABLE", "QC-SYN-A1-06", note="")])
        self.assertFalse(rep["valid"])


if __name__ == "__main__":
    unittest.main()
