"""Instruction fields and unsigned ranges from variant 12."""

layouts = {
    27: (4, (('b', 5, 22),)),
    11: (3, (('b', 5, 15),)),
    31: (3, (('b', 5, 15),)),
    24: (6, (('b', 5, 19), ('c', 24, 19))),
}


def validate(instruction):
    """Validate exact IR fields, integer types and unsigned bit ranges."""
    opcode = instruction.get('a')
    if type(opcode) is not int or opcode not in layouts:
        raise ValueError('unknown opcode')
    size, fields = layouts[opcode]
    expected = {'a'} | {name for name, _, _ in fields}
    if set(instruction) != expected:
        raise ValueError('unexpected instruction fields')
    minimum = 0
    for name, _, width in fields:
        value = instruction[name]
        limit = 1 << width
        if type(value) is not int or not minimum <= value < limit:
            raise ValueError(f'{name.upper()} must be in 0..{limit - 1}')
    return size, fields
