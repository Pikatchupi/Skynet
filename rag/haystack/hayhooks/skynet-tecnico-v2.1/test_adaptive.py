import unittest
from unittest.mock import Mock

from test_pipeline import p, CAT, plan


def context(id, product, text="Evidence"):
    return {
        "id": id,
        "label": "D1",
        "meta": {
            "file_name": product + ".pdf",
            "page_number": 1,
            "product": product,
            "version": "11.3"
        },
        "text": text,
        "protected": False
    }


class AdaptiveTests(unittest.TestCase):

    def run_adaptive(self, question, original, domain,
                     extra=None):

        classify = Mock(return_value=domain)
        fetch = Mock(return_value=(extra or [], [], []))

        result = p.adaptive_retrieve(
            plan(question),
            (original, [], []),
            classify,
            fetch,
            CAT
        )

        return result, classify, fetch

    def test_explicit_product(self):
        r, c, f = self.run_adaptive(
            "Solaris ¿qué es ZFS?", [], "solaris"
        )
        self.assertEqual(r[3]["decision"], "bypass")
        c.assert_not_called()
        f.assert_not_called()

    def test_exact_identifier(self):
        r, c, f = self.run_adaptive(
            "ORA-01552", [], "oracle-db"
        )
        self.assertEqual(r[3]["decision"], "bypass")
        c.assert_not_called()
        f.assert_not_called()

    def test_comparison(self):
        r, c, f = self.run_adaptive(
            "Diferencias entre ZFS y LVM", [], "solaris"
        )
        self.assertEqual(r[3]["decision"], "bypass")
        c.assert_not_called()
        f.assert_not_called()

    def test_domain_present(self):
        original = [context("1", "solaris")]

        r, c, f = self.run_adaptive(
            "¿Qué es ZFS?", original, "solaris"
        )

        self.assertEqual(r[3]["decision"], "domain_present")
        self.assertEqual(r[0], original)
        f.assert_not_called()

    def test_domain_missing(self):
        original = [context("1", "oracle-db")]
        extra = [context("2", "solaris")]

        r, c, f = self.run_adaptive(
            "¿Qué es una zona no global?",
            original, "solaris", extra
        )

        self.assertEqual(r[3]["decision"], "enriched")
        self.assertEqual([x["id"] for x in r[0]], ["1", "2"])
        self.assertEqual(r[0][1]["label"], "D2")
        self.assertIsNone(f.call_args.args[0]["filters"])
        self.assertIn(
            "Solaris",
            f.call_args.args[0]["search"]
        )

    def test_general(self):
        r, c, f = self.run_adaptive(
            "¿Cómo hago una tortilla?",
            [context("1", "postgresql")],
            "GENERAL"
        )
        self.assertEqual(r[3]["decision"], "general_no_rag")
        self.assertEqual(r[0], [])
        f.assert_not_called()

    def test_ambiguous(self):
        r, c, f = self.run_adaptive(
            "¿Qué es MVCC?", [], "AMBIGUOUS"
        )
        self.assertEqual(r[3]["decision"], "keep_original")
        f.assert_not_called()

    def test_other(self):
        r, c, f = self.run_adaptive(
            "¿Cómo configuro SELinux?", [], "OTHER"
        )
        self.assertEqual(r[3]["decision"], "keep_original")
        f.assert_not_called()

    def test_unmatched(self):
        r, c, f = self.run_adaptive(
            "Pregunta técnica", [], "UNMATCHED"
        )
        self.assertEqual(r[3]["decision"], "keep_original")
        f.assert_not_called()

    def test_wrong_extra_domain(self):
        original = [context("1", "oracle-db")]
        extra = [context("2", "postgresql")]

        r, c, f = self.run_adaptive(
            "¿Qué es una zona no global?",
            original, "solaris", extra
        )

        self.assertEqual(r[3]["decision"], "no_gain")
        self.assertEqual(r[0], original)

    def test_budget(self):
        original = [
            context("1", "oracle-db", "x" * 64000)
        ]
        extra = [
            context("2", "solaris", "y" * 5000)
        ]

        r, c, f = self.run_adaptive(
            "¿Qué es una zona no global?",
            original, "solaris", extra
        )

        self.assertEqual(r[3]["decision"], "no_gain")
        self.assertEqual(r[0], original)

    def test_classifier_error(self):
        original = [context("1", "oracle-db")]
        classifier = Mock(side_effect=RuntimeError("test"))
        fetch = Mock()

        r = p.adaptive_retrieve(
            plan("¿Qué es una zona no global?"),
            (original, [], []),
            classifier,
            fetch,
            CAT
        )

        self.assertEqual(
            r[3]["decision"],
            "classifier_or_retry_error"
        )
        self.assertEqual(r[0], original)
        fetch.assert_not_called()

    def test_retry_error(self):
        original = [context("1", "oracle-db")]

        r = p.adaptive_retrieve(
            plan("¿Qué es una zona no global?"),
            (original, [], []),
            Mock(return_value="solaris"),
            Mock(side_effect=RuntimeError("test")),
            CAT
        )

        self.assertEqual(
            r[3]["decision"],
            "classifier_or_retry_error"
        )
        self.assertEqual(r[0], original)


if __name__ == "__main__":
    unittest.main(verbosity=2)
