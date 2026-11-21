"""Exercise the actual CLI including its direct-file entry point."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


def run_cli(*arguments):
    """Launch the same module used by run.bat and capture diagnostics."""
    return subprocess.run([sys.executable, '-m', 'src.uvm.main', *arguments],
                          capture_output=True, text=True)


class CliTests(unittest.TestCase):
    """Check command-line parsing and source preservation."""

    def test_help(self):
        """Display all three assembler options."""
        result = run_cli('--help')
        self.assertEqual(result.returncode, 0)
        for option in ('--source', '--output', '--test'):
            self.assertIn(option, result.stdout)

    def test_required_arguments(self):
        """Reject missing paths and unknown arguments."""
        for arguments in ((), ('--unknown',)):
            self.assertEqual(run_cli(*arguments).returncode, 2)

    def test_missing_source(self):
        """Report unreadable source without a traceback."""
        with tempfile.TemporaryDirectory() as folder:
            result = run_cli('--source', str(Path(folder) / 'missing.asm'),
                             '--output', str(Path(folder) / 'out.bin'))
            self.assertEqual(result.returncode, 1)
            self.assertIn('error:', result.stderr)
            self.assertNotIn('Traceback', result.stderr)

    def test_same_path(self):
        """Never replace the input program with its output."""
        source = 'examples/specification.asm'
        result = run_cli('--source', source, '--output', source)
        self.assertEqual(result.returncode, 1)

    def test_direct_entry(self):
        """Allow the Run action on main.py in PyCharm."""
        result = subprocess.run(
            [sys.executable, 'src/uvm/main.py', '--help'],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)

    def test_bad_source_preserves_output(self):
        """Validate the whole program before changing any output file."""
        with tempfile.TemporaryDirectory() as folder:
            source, output = Path(folder) / 'bad.asm', Path(folder) / 'a.bin'
            source.write_text('push(1)\ninvalid', encoding='utf-8')
            output.write_bytes(b'original')
            result = run_cli('--source', str(source), '--output', str(output))
            self.assertEqual(result.returncode, 1)
            self.assertEqual(output.read_bytes(), b'original')
