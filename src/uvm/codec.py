"""Encode variant 12 instructions with little-endian byte order."""

from .spec import validate


def encode_instruction(instruction):
    """Validate and pack one command, leaving unused high bits zero."""
    size, fields = validate(instruction)
    word = instruction['a']
    for name, offset, _ in fields:
        word |= instruction[name] << offset
    return word.to_bytes(size, byteorder='little')


def encode_program(program):
    """Encode every instruction into a separate byte sequence."""
    return [encode_instruction(instruction) for instruction in program]


def format_bytes(data):
    """Format bytes exactly like the specification examples."""
    return ', '.join(f'0x{value:02X}' for value in data)
