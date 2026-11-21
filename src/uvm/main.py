"""Stage 1 CLI: translate text into intermediate instruction fields."""

from pathlib import Path
import sys

if __package__ in (None, ''):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
    __package__ = 'src.uvm'

from .cli import check_paths, parse_args
from .parser import format_fields, parse_program


def main(arguments=None):
    """Parse the source and print IR in test mode; report input errors."""
    options = parse_args(arguments)
    try:
        check_paths(options.source, options.output)
        source = options.source.read_text(encoding='utf-8-sig')
        program = parse_program(source)
        if options.test:
            for instruction in program:
                print(format_fields(instruction))
        print(f'Instructions: {len(program)}; stage 1: no binary written')
    except (OSError, ValueError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
