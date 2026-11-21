"""Stage 1 acceptance: fields are printed and no binary is created."""

from pathlib import Path
import tempfile
import unittest

from test_cli import run_cli


class StageTests(unittest.TestCase):
    """Check the first stage independently of any later implementation."""

    def test_test_mode(self):
        """Compare every printed instruction with the specification."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'out.bin'
            result = run_cli('--source', 'examples/specification.asm',
                             '--output', str(output), '--test')
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.splitlines()[:4], [
                'A=27, B=16', 'A=11, B=884', 'A=31, B=713',
                'A=24, B=63, C=105'])
            self.assertFalse(output.exists())

    def test_normal_mode(self):
        """Keep reserved output untouched and hide testing fields."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'out.bin'
            output.write_bytes(b'original')
            result = run_cli('--source', 'examples/specification.asm',
                             '--output', str(output))
            self.assertEqual(result.returncode, 0)
            self.assertNotIn('A=', result.stdout)
            self.assertEqual(output.read_bytes(), b'original')
