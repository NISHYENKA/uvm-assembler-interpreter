"""Stage 3 stack machine with separate code and sparse data memory."""

from .spec import layouts


def decode(code):
    """Decode all commands, rejecting unknown opcodes and invalid padding."""
    program = []
    position = 0
    while position < len(code):
        opcode = code[position] & 31
        if opcode not in layouts:
            raise ValueError('unknown opcode')
        size, fields = layouts[opcode]
        chunk = code[position:position + size]
        if len(chunk) != size:
            raise ValueError('truncated instruction')
        word = int.from_bytes(chunk, 'little')
        instruction = {'a': opcode}
        used = 5
        for name, offset, width in fields:
            instruction[name] = (word >> offset) & ((1 << width) - 1)
            used = max(used, offset + width)
        if word >> used:
            raise ValueError('nonzero padding bits')
        program.append(instruction)
        position += size
    return program


class Machine:
    """Execute basic stack operations; absent data cells contain zero."""

    def __init__(self, code):
        """Keep immutable code separate from mutable stack and memory."""
        self.code = bytes(code)
        self.stack = []
        self.memory = {}
        self.executed = 0

    def execute(self, instruction):
        """Execute load, read or write with RHS popped before the address."""
        opcode, offset = instruction['a'], instruction['b']
        load, read, write = 27, 11, 31
        if opcode == load:
            self.stack.append(offset)
            return
        if opcode not in (read, write):
            raise ValueError('comparison requires stage 4')
        required = 2 if opcode == write else 1
        if len(self.stack) < required:
            raise ValueError('stack underflow')
        if opcode == read:
            address = self.stack.pop() + offset
            self.stack.append(self.memory.get(address, 0))
        else:
            value = self.stack.pop()
            address = self.stack.pop() + offset
            self.memory[address] = value

    def run(self):
        """Decode the code stream and execute commands in source order."""
        for instruction in decode(self.code):
            self.execute(instruction)
            self.executed += 1
