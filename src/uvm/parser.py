"""Parse an algebraic language without evaluating Python expressions."""

import re

from .spec import validate

number = r'([0-9]+)'
rules = (
    (rf'push\s*\(\s*{number}\s*\)', 27),
    (rf'push\s*\(\s*memory\s*\[\s*pop\s*\(\s*\)'
     rf'\s*\+\s*{number}\s*\]\s*\)', 11),
    (rf'memory\s*\[\s*pop\s*\(\s*\)\s*\+\s*{number}'
     r'\s*\]\s*=\s*pop\s*\(\s*\)', 31),
    (rf'memory\s*\[\s*{number}\s*\]\s*=\s*pop\s*\(\s*\)'
     rf'\s*<\s*memory\s*\[\s*{number}\s*\]', 24),
)


def parse_line(text):
    """Translate a complete expression into validated lowercase IR fields."""
    for pattern, opcode in rules:
        match = re.fullmatch(pattern, text)
        if match:
            result = {'a': opcode}
            result.update(zip(('b', 'c'), map(int, match.groups())))
            validate(result)
            return result
    raise ValueError('invalid instruction syntax')


def parse_program(source):
    """Parse one instruction per line; retain line numbers in errors."""
    program = []
    for line_number, line in enumerate(source.splitlines(), start=1):
        text = line.partition('#')[0].strip()
        if not text:
            continue
        try:
            program.append(parse_line(text))
        except ValueError as error:
            raise ValueError(f'line {line_number}: {error}') from error
    if not program:
        raise ValueError('program contains no instructions')
    return program


def format_fields(instruction):
    """Display IR using uppercase field labels from the specification."""
    return ', '.join(f'{key.upper()}={value}'
                     for key, value in instruction.items())
