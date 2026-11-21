"""Independent golden bytes and boundary encodings for variant 12."""

import unittest

from src.uvm.codec import encode_instruction, encode_program, format_bytes


class CodecTests(unittest.TestCase):
    """Check lengths, endian order, field positions and unused bits."""

    def test_specification(self):
        """Match all four byte sequences printed in the guide."""
        cases = [({'a': 27, 'b': 16}, '1b020000'),
                 ({'a': 11, 'b': 884}, '8b6e00'),
                 ({'a': 31, 'b': 713}, '3f5900'),
                 ({'a': 24, 'b': 63, 'c': 105}, 'f80700690000')]
        for instruction, expected in cases:
            with self.subTest(instruction=instruction):
                self.assertEqual(encode_instruction(instruction),
                                 bytes.fromhex(expected))

    def test_zero_fields(self):
        """Only the opcode remains when all operands are zero."""
        cases = [({'a': 27, 'b': 0}, '1b000000'),
                 ({'a': 11, 'b': 0}, '0b0000'),
                 ({'a': 31, 'b': 0}, '1f0000'),
                 ({'a': 24, 'b': 0, 'c': 0}, '180000000000')]
        for instruction, expected in cases:
            self.assertEqual(encode_instruction(instruction).hex(), expected)

    def test_maximum_fields(self):
        """Fill each defined field while leaving padding bits clear."""
        cases = [({'a': 27, 'b': 4194303}, 'fbffff07'),
                 ({'a': 11, 'b': 32767}, 'ebff0f'),
                 ({'a': 31, 'b': 32767}, 'ffff0f'),
                 ({'a': 24, 'b': 524287, 'c': 524287}, 'f8ffffffff07')]
        for instruction, expected in cases:
            self.assertEqual(encode_instruction(instruction).hex(), expected)

    def test_distinct_address_fields(self):
        """Check that B and C are not swapped or shifted together."""
        self.assertEqual(encode_instruction({'a': 24, 'b': 1, 'c': 0}),
                         bytes.fromhex('380000000000'))
        self.assertEqual(encode_instruction({'a': 24, 'b': 0, 'c': 1}),
                         bytes.fromhex('180000010000'))

    def test_invalid_ir(self):
        """Reject overflow instead of silently truncating operands."""
        for instruction in ({'a': 27, 'b': 4194304},
                            {'a': 24, 'b': 0, 'c': 524288}):
            with self.assertRaises(ValueError):
                encode_instruction(instruction)

    def test_command_order(self):
        """Retain boundaries and input order for mixed command lengths."""
        program = [{'a': 31, 'b': 0}, {'a': 27, 'b': 0}]
        self.assertEqual(encode_program(program),
                         [bytes.fromhex('1f0000'), bytes.fromhex('1b000000')])

    def test_byte_format(self):
        """Include leading zeroes and comma separators."""
        self.assertEqual(format_bytes(bytes([0, 15, 255])),
                         '0x00, 0x0F, 0xFF')
