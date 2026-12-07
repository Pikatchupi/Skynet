import unittest

from test_pipeline import p, CAT


class RegressionTests(unittest.TestCase):

    def test_follow_complex_question(self):
        history = [
            {
                "role": "user",
                "content": (
                    "Oracle 19c: ¿Cuál es la causa oficial "
                    "del ORA-01552 y qué acción recomienda "
                    "la documentación oficial?"
                )
            },
            {
                "role": "assistant",
                "content": "Respuesta anterior"
            },
            {
                "role": "user",
                "content": "¿Cómo puedo diagnosticarlo?"
            }
        ]

        result = p.interpret(history, CAT)

        self.assertEqual(result["products"], ["oracle-db"])
        self.assertEqual(result["versions"]["oracle-db"], ["19c"])
        self.assertIn("ORA-01552", result["anchors"])
        self.assertIn("diagnosticarlo", result["search"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
