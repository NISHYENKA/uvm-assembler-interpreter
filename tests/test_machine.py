"""Stage 3 integration, decoder and stack semantics tests."""

from pathlib import Path
import tempfile
import unittest
from xml.etree import ElementTree

from src.uvm.codec import encode_program
from src.uvm.machine import Machine, decode
from src.uvm.parser import parse_program
from src.uvm.interpreter import make_dump
from test_cli import run_cli


def machine_for(source):
    """Assemble a source string into a fresh machine."""
    return Machine(b''.join(encode_program(parse_program(source))))


class MachineTests(unittest.TestCase):
    """Verify actual array copying and malformed inputs."""

    def test_copy(self):
        """Copy distinct boundary values and preserve their source cells."""
        source = Path('examples/copy_array.asm').read_text('utf-8')
        machine = machine_for(source)
        original_code = machine.code
        machine.run()
        for start in (10, 20):
            self.assertEqual([machine.memory[start + i] for i in range(3)],
                             [7, 0, 4194303])
        self.assertEqual(machine.stack, [])
        self.assertEqual(machine.code, original_code)
        self.assertEqual(machine.executed, 21)

    def test_offsets_and_pop_order(self):
        """Pop the value before the base address when writing."""
        source = ('push(100)\npush(42)\nmemory[pop() + 3] = pop()\n'
                  'push(99)\npush(memory[pop() + 4])')
        machine = machine_for(source)
        machine.run()
        self.assertEqual(machine.memory, {103: 42})
        self.assertEqual(machine.stack, [42])

    def test_zero_read(self):
        """Read untouched data as zero without confusing it with code."""
        machine = machine_for('push(0)\npush(memory[pop() + 0])')
        machine.run()
        self.assertEqual(machine.stack, [0])

    def test_underflow(self):
        """Reject insufficient operands on both memory operations."""
        for source in ('push(memory[pop() + 0])',
                       'memory[pop() + 0] = pop()',
                       'push(1)\nmemory[pop() + 0] = pop()'):
            with self.assertRaisesRegex(ValueError, 'underflow'):
                machine_for(source).run()

    def test_comparison_unavailable(self):
        """Keep execution of the ALU operation for the fourth stage."""
        with self.assertRaisesRegex(ValueError, 'stage 4'):
            machine_for('memory[1] = pop() < memory[2]').run()

    def test_bad_code(self):
        """Reject unknown opcodes, truncated commands and padding."""
        for code in (b'\x00', b'\x1b', bytes.fromhex('1b000080')):
            with self.assertRaises(ValueError):
                decode(code)

    def test_empty_code(self):
        """Treat an empty binary as a program with no instructions."""
        machine = Machine(b'')
        machine.run()
        self.assertEqual(machine.executed, 0)

    def test_xml(self):
        """Include both endpoints and untouched zero cells in XML."""
        root = ElementTree.fromstring(make_dump({2: 42}, 1, 3))
        self.assertEqual([cell.attrib for cell in root], [
            {'address': '1', 'value': '0'},
            {'address': '2', 'value': '42'},
            {'address': '3', 'value': '0'}])
        for start, end in ((-1, 2), (3, 2)):
            with self.assertRaises(ValueError):
                make_dump({}, start, end)

    def test_cli_copy(self):
        """Run both real CLI modes and inspect the generated XML file."""
        with tempfile.TemporaryDirectory() as folder:
            binary = str(Path(folder) / 'copy.bin')
            dump = str(Path(folder) / 'copy.xml')
            assembled = run_cli('--source', 'examples/copy_array.asm',
                                '--output', binary)
            self.assertEqual(assembled.returncode, 0, assembled.stderr)
            result = run_cli('interpret', '--binary', binary, '--dump', dump,
                             '--start', '20', '--end', '22')
            self.assertEqual(result.returncode, 0, result.stderr)
            values = [int(cell.get('value')) for cell in ElementTree.parse(dump)
                      .getroot()]
            self.assertEqual(values, [7, 0, 4194303])

    def test_failed_execution_preserves_dump(self):
        """Do not replace a prior dump when execution fails."""
        with tempfile.TemporaryDirectory() as folder:
            binary, dump = Path(folder) / 'bad.bin', Path(folder) / 'out.xml'
            binary.write_bytes(bytes.fromhex('0b0000'))
            dump.write_text('original', encoding='utf-8')
            result = run_cli('interpret', '--binary', str(binary),
                             '--dump', str(dump), '--start', '0', '--end', '1')
            self.assertEqual(result.returncode, 1)
            self.assertEqual(dump.read_text('utf-8'), 'original')
