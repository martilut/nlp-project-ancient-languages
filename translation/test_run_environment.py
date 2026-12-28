from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from .run_environment import create_trial, PACKAGES


class Trial(TestCase):
    @patch("translation.run_environment.version", return_value="1.0")
    def test_clean_run(self, version):
        with TemporaryDirectory() as root:
            for name in ("ref", "q4-7", "q8-42"):
                folder = Path(root) / "results" / name
                create_trial(folder)
                self.assertEqual(
                    (folder / "environment.txt").read_bytes(),
                    "".join(f"{p}==1.0\n" for p in PACKAGES).encode(),
                )
                with self.assertRaises(FileExistsError):
                    create_trial(folder)
