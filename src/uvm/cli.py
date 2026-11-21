"""Command-line settings and protection of the source file."""

import argparse
from pathlib import Path


def parse_args(arguments=None):
    """Read required source/output paths and optional testing mode."""
    parser = argparse.ArgumentParser(description='Variant 12 assembler')
    parser.add_argument('--source', required=True, type=Path,
                        help='UTF-8 algebraic assembly file')
    parser.add_argument('--output', required=True, type=Path,
                        help='binary output path (reserved at stage 1)')
    parser.add_argument('--test', action='store_true',
                        help='show assembled instruction representation')
    return parser.parse_args(arguments)


def check_paths(source, output):
    """Reject identical paths, symlinks and hardlinks to the source."""
    if source.resolve() == output.resolve():
        raise ValueError('source and output must be different files')
    if source.exists() and output.exists() and source.samefile(output):
        raise ValueError('source and output refer to the same file')
