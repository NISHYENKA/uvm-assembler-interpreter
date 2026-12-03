"""Assembler and stage 3 interpreter entry point."""

from pathlib import Path
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = 'src.uvm'

from .cli import check_paths, parse_args
from .codec import encode_program, format_bytes
from .files import atomic_write
from .parser import parse_program
from .interpreter import interpret


def main(arguments=None):
    """Validate source, write machine code and report byte count or errors."""
    arguments = list(sys.argv[1:] if arguments is None else arguments)
    try:
        if arguments and arguments[0] == 'interpret':
            interpret(arguments[1:])
            return 0
        options = parse_args(arguments)
        check_paths(options.source, options.output)
        source = options.source.read_text(encoding='utf-8-sig')
        program = parse_program(source)
        commands = encode_program(program)
        data = b''.join(commands)
        atomic_write(options.output, data)
        if options.test:
            for command in commands:
                print(format_bytes(command))
        print(f'Size: {len(data)} bytes')
    except (OSError, ValueError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
