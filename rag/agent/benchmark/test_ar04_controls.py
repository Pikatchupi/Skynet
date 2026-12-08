import json
from pathlib import Path
import runpy
import unittest


CONTROLS = runpy.run_path(str(Path(__file__).with_name("ar04-controls-replay.py")))
source_ids = CONTROLS["source_ids"]
render = CONTROLS["render"]


def tool_result(source):
    evidence = {
        "query": "fixture",
        "missing_exact": [],
        "sources": [source],
        "documentation": (
            "Unattributed introduction.\n"
            "[D1] Archivo: sample.pdf\n"
            "Páginas físicas registradas de los fragmentos: 6, 8\n"
            "A cited definition.\n"
            "[D9] Archivo: unmatched.pdf\n"
            "An unmatched extract."
        ),
    }
    return {"type": "function_call_output", "output": [{"text": json.dumps(evidence)}]}


class CitationControls(unittest.TestCase):
    def setUp(self):
        self.payload = {
            "input": [
                tool_result({"label": "D1", "id": "a", "file": "a.pdf", "pages": [6, 8]}),
                tool_result({"label": "D1", "id": "b", "file": "b.pdf", "pages": [10]}),
            ]
        }
        self.catalog = source_ids(self.payload)

    def test_trace_local_labels_are_remapped_and_unbound_text_is_removed(self):
        self.assertEqual(list(self.catalog), ["S1", "S2"])
        self.assertEqual(self.catalog["S2"]["file"], "b.pdf")
        document = json.loads(self.payload["input"][0]["output"][0]["text"])["documentation"]
        self.assertEqual(document.strip(), "[S1]\nA cited definition.")

    def test_references_preserve_gaps_in_physical_pages(self):
        answer = {"claims": [{"text": "Claim", "sql": None, "source_ids": ["S1"]}], "incomplete": False}
        self.assertEqual(render(answer, self.catalog)["claims"][0]["sources"][0]["pages"], [6, 8])

    def test_rejects_claims_with_missing_or_unknown_sources(self):
        for invalid in [[], ["D1"], ["S9"], [None]]:
            with self.subTest(source_ids=invalid), self.assertRaises(ValueError):
                render({"claims": [{"text": "Claim", "sql": "SELECT 1", "source_ids": invalid}],
                        "incomplete": False}, self.catalog)

    def test_accepts_abstention_without_claims(self):
        answer = {"claims": [], "incomplete": True}
        self.assertEqual(render(answer, {}), answer)
        with self.assertRaises(ValueError):
            render({"claims": [], "incomplete": False}, {})

    def test_rejects_sql_or_free_text_outside_a_cited_claim(self):
        answer = {"claims": [], "incomplete": True, "missing": "SELECT 1"}
        with self.assertRaises(ValueError):
            render(answer, self.catalog)


if __name__ == "__main__":
    unittest.main()
