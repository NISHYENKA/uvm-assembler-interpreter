"""Independent IR and grammar tests for every variant 12 instruction."""

from pathlib import Path
import unittest

from src.uvm.parser import format_fields, parse_program
from src.uvm.spec import validate


class ParserTests(unittest.TestCase):
    """Check specification fields, boundaries and invalid input."""

    def test_specification(self):
        """Compare all four commands against independently written IR."""
        source = Path('examples/specification.asm').read_text('utf-8')
        expected = [{'a': 27, 'b': 16}, {'a': 11, 'b': 884},
                    {'a': 31, 'b': 713}, {'a': 24, 'b': 63, 'c': 105}]
        self.assertEqual(parse_program(source), expected)

    def test_field_output(self):
        """Match the field/value notation used in the guide."""
        self.assertEqual(format_fields({'a': 24, 'b': 63, 'c': 105}),
                         'A=24, B=63, C=105')

    def test_whitespace_and_comments(self):
        """Ignore blank lines and comments and allow expression spacing."""
        source = '# test\n  push ( 0016 ) # constant\n\n'
        self.assertEqual(parse_program(source), [{'a': 27, 'b': 16}])

    def test_unsigned_boundaries(self):
        """Accept both endpoints for every immediate field."""
        templates = [('push({})', 22),
                     ('push(memory[pop() + {}])', 15),
                     ('memory[pop() + {}] = pop()', 15),
                     ('memory[{}] = pop() < memory[0]', 19),
                     ('memory[0] = pop() < memory[{}]', 19)]
        for template, width in templates:
            for value in (0, (1 << width) - 1):
                with self.subTest(template=template, value=value):
                    self.assertTrue(parse_program(template.format(value)))
            with self.assertRaises(ValueError):
                parse_program(template.format(1 << width))

    def test_invalid_syntax(self):
        """Reject arbitrary code, wrong operators and trailing garbage."""
        sources = ['push(-1)', 'push(1.5)', 'push(0x10)', 'push(True)',
                   'push(1); push(2)', 'push(1) junk', 'PUSH(1)',
                   'memory[1] = pop() > memory[2]', 'import os',
                   'memory[pop() - 1] = pop()', '', '# comment only']
        for source in sources:
            with self.subTest(source=source), self.assertRaises(ValueError):
                parse_program(source)

    def test_error_line(self):
        """Report the original source line including skipped comments."""
        with self.assertRaisesRegex(ValueError, 'line 3:'):
            parse_program('# heading\npush(1)\npush(-2)')

    def test_invalid_ir(self):
        """Reject unknown fields, bools, floats and out-of-range IR."""
        cases = [{}, {'a': True}, {'a': 0}, {'a': 27},
                 {'a': 27, 'b': True}, {'a': 27, 'b': -1},
                 {'a': 27, 'b': 1.0}, {'a': 27, 'b': 4194304},
                 {'a': 27, 'b': 1, 'c': 2}]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(ValueError):
                validate(case)
