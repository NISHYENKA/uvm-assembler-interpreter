"""Interpreter CLI and XML dump of an inclusive data address range."""

import argparse
from pathlib import Path
from xml.etree import ElementTree

from .cli import check_paths
from .files import atomic_write
from .machine import Machine


def parse_options(arguments):
    """Read machine-code path, dump path and inclusive address bounds."""
    parser = argparse.ArgumentParser(description='Variant 12 interpreter')
    parser.add_argument('--binary', required=True, type=Path)
    parser.add_argument('--dump', required=True, type=Path)
    parser.add_argument('--start', required=True, type=int)
    parser.add_argument('--end', required=True, type=int)
    return parser.parse_args(arguments)


def make_dump(memory, start, end):
    """Serialize each requested cell, including untouched zero cells."""
    minimum = 0
    if not minimum <= start <= end:
        raise ValueError('require 0 <= start <= end')
    root = ElementTree.Element('memory', start=str(start), end=str(end))
    for address in range(start, end + 1):
        ElementTree.SubElement(root, 'cell', address=str(address),
                               value=str(memory.get(address, 0)))
    ElementTree.indent(root)
    return ElementTree.tostring(root, encoding='utf-8', xml_declaration=True)


def interpret(arguments):
    """Execute code and save a dump only after successful execution."""
    options = parse_options(arguments)
    check_paths(options.binary, options.dump)
    minimum = 0
    if not minimum <= options.start <= options.end:
        raise ValueError('require 0 <= start <= end')
    machine = Machine(options.binary.read_bytes())
    machine.run()
    data = make_dump(machine.memory, options.start, options.end)
    atomic_write(options.dump, data)
    print(f'Executed: {machine.executed}; dump: {options.dump}')
