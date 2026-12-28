import unittest
from packet import span, render
from study import protect, fidelity, transform


class Checks(unittest.TestCase):
    def test_restore(self):
        self.assertEqual(protect("Ochs und", "Tier, auch")[0], "Ochs, auch")
        self.assertEqual(protect("Ochs", "")[1]["unresolved"], 1)

    def test_actor_blindness(self):
        self.assertEqual(fidelity("he cuts left", "you cuts left"), 1)
        self.assertIsNone(fidelity("a", "a"))

    def test_mapping(self):
        self.assertEqual(transform("He then", "pronoun"), "They then")

    def test_packet(self):
        self.assertEqual(span("😀a", 1, 2), [2, 3])
        self.assertNotIn("</script><img", render(["</script><img"]))
