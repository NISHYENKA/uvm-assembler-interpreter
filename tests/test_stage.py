"""Stage 2 acceptance tests compare the real output file and diagnostics."""

from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from src.uvm.files import atomic_write
from test_cli import run_cli

expected_bytes = bytes.fromhex('1b020000 8b6e00 3f5900 f80700690000')


class StageTests(unittest.TestCase):
    """Check binary output, testing mode and failed writes."""

    def test_test_mode(self):
        """Match every byte line and the complete on-disk file."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'new folder' / 'out.bin'
            result = run_cli('--source', 'examples/specification.asm',
                             '--output', str(output), '--test')
            self.assertEqual(result.returncode, 0)
            self.assertEqual(output.read_bytes(), expected_bytes)
            self.assertEqual(result.stdout.splitlines(), [
                '0x1B, 0x02, 0x00, 0x00', '0x8B, 0x6E, 0x00',
                '0x3F, 0x59, 0x00',
                '0xF8, 0x07, 0x00, 0x69, 0x00, 0x00', 'Size: 16 bytes'])

    def test_normal_mode(self):
        """Replace old output and print only its byte count."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'out.bin'
            output.write_bytes(b'old content longer than 16 bytes')
            result = run_cli('--source', 'examples/specification.asm',
                             '--output', str(output))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), 'Size: 16 bytes')
            self.assertEqual(output.read_bytes(), expected_bytes)

    def test_write_failure(self):
        """Report a directory used as a file and remove temporary output."""
        with tempfile.TemporaryDirectory() as folder:
            result = run_cli('--source', 'examples/specification.asm',
                             '--output', folder)
            self.assertEqual(result.returncode, 1)
            self.assertIn('error:', result.stderr)
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_replace_failure(self):
        """Keep previous output and clean up if the OS rejects replacement."""
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / 'out.bin'
            output.write_bytes(b'old')
            with patch('src.uvm.files.os.replace', side_effect=OSError):
                with self.assertRaises(OSError):
                    atomic_write(output, b'new')
            self.assertEqual(output.read_bytes(), b'old')
            self.assertEqual(list(Path(folder).iterdir()), [output])
