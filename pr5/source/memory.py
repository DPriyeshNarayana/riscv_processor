MEMORY = {}

def read(addr):
    if addr in MEMORY:
        return MEMORY[addr]
    else:
        return 0

def write(addr, value):
    MEMORY[addr] = value
