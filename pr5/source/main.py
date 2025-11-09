import memory
import disassembler
import sys
import loader

TEXT_START = 0x80000000

filename = sys.argv[1]
end_addr = loader.load_pr(filename, TEXT_START)
disassembler.disassemble(memory.MEMORY, TEXT_START, end_addr)

