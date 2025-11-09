import memory

def to_hex(n):
    return f"{n:08x}"

def disassemble_inst(inst, addr):
    opcode = inst & 0x7f
    rd     = (inst >> 7) & 0x1f
    funct3 = (inst >> 12) & 0x7
    rs1    = (inst >> 15) & 0x1f
    rs2    = (inst >> 20) & 0x1f
    funct7 = (inst >> 25) & 0x7f

    # RV32I instructions
    if opcode == 0x33:  # R-type
        if funct3 == 0x0 and funct7 == 0x00:
            mnemonic = f"add x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x0 and funct7 == 0x20:
            mnemonic = f"sub x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x4:
            mnemonic = f"xor x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x6:
            mnemonic = f"or x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x7:
            mnemonic = f"and x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x1:
            mnemonic = f"sll x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x5 and funct7 == 0x00:
            mnemonic = f"srl x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x5 and funct7 == 0x20:
            mnemonic = f"sra x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x2:
            mnemonic = f"slt x{rd},x{rs1},x{rs2}"
        elif funct3 == 0x3:
            mnemonic = f"sltu x{rd},x{rs1},x{rs2}"
        else:
            mnemonic = "unknown"

    elif opcode == 0x13:  # I-type
        imm = (inst >> 20) & 0xfff
        if imm & 0x800:
            imm -= 0x1000  # sign-extend
        if funct3 == 0x0:
            mnemonic = f"addi x{rd},x{rs1},{imm}"
        elif funct3 == 0x4:
            mnemonic = f"xori x{rd},x{rs1},{imm}"
        elif funct3 == 0x6:
            mnemonic = f"ori x{rd},x{rs1},{imm}"
        elif funct3 == 0x7:
            mnemonic = f"andi x{rd},x{rs1},{imm}"
        elif funct3 == 0x1:
            shamt = rs2  # in RV32I encoding, shift imm is lower 5 bits of rs2
            mnemonic = f"slli x{rd},x{rs1},{shamt}"
        elif funct3 == 0x5:
            shamt = rs2
            if funct7 == 0x00:
                mnemonic = f"srli x{rd},x{rs1},{shamt}"
            elif funct7 == 0x20:
                mnemonic = f"srai x{rd},x{rs1},{shamt}"
            else:
                mnemonic = "unknown"
        elif funct3 == 0x2:
            mnemonic = f"slti x{rd},x{rs1},{imm}"
        elif funct3 == 0x3:
            mnemonic = f"sltiu x{rd},x{rs1},{imm}"

        else:
            mnemonic = "unknown"

    elif opcode == 0x03:  # Loads
        imm = (inst >> 20) & 0xfff
        if imm & 0x800:
            imm -= 0x1000
        if funct3 == 0x0:
            mnemonic = f"lb x{rd},{imm}(x{rs1})"
        elif funct3 == 0x1:
            mnemonic = f"lh x{rd},{imm}(x{rs1})"
        elif funct3 == 0x2:
            mnemonic = f"lw x{rd},{imm}(x{rs1})"
        elif funct3 == 0x4:
            mnemonic = f"lbu x{rd},{imm}(x{rs1})"
        elif funct3 == 0x5:
            mnemonic = f"lhu x{rd},{imm}(x{rs1})"
        else:
            mnemonic = "unknown"

    elif opcode == 0x23:  # Stores
        imm = ((inst >> 7) & 0x1f) | (((inst >> 25) & 0x7f) << 5)
        if imm & 0x800:
            imm -= 0x1000
        if funct3 == 0x0:
            mnemonic = f"sb x{rs2},{imm}(x{rs1})"
        elif funct3 == 0x1:
            mnemonic = f"sh x{rs2},{imm}(x{rs1})"
        elif funct3 == 0x2:
            mnemonic = f"sw x{rs2},{imm}(x{rs1})"
        else:
            mnemonic = "unknown"

    elif opcode == 0x63:  # Branches
        imm = ((inst >> 7) & 0x1e) >> 1
        imm |= ((inst >> 25) & 0x3f) << 4
        imm |= ((inst >> 7) & 0x01) << 10
        imm |= ((inst >> 31) & 0x1) << 11
        if imm & 0x800:
            imm -= 0x1000
        if funct3 == 0x0:
            mnemonic = f"beq x{rs1},x{rs2},{addr+imm}"
        elif funct3 == 0x1:
            mnemonic = f"bne x{rs1},x{rs2},{addr+imm}"
        elif funct3 == 0x4:
            mnemonic = f"blt x{rs1},x{rs2},{addr+imm}"
        elif funct3 == 0x5:
            mnemonic = f"bge x{rs1},x{rs2},{addr+imm}"
        elif funct3 == 0x6:
            mnemonic = f"bltu x{rs1},x{rs2},{addr+imm}"
        elif funct3 == 0x7:
            mnemonic = f"bgeu x{rs1},x{rs2},{addr+imm}"
        else:
            mnemonic = "unknown"

    elif opcode == 0x6f:  # JAL
        imm = ((inst >> 12) & 0xff) << 12
        mnemonic = f"jal x{rd},{addr+imm}"

    elif opcode == 0x67:  # JALR
        imm = (inst >> 20) & 0xfff
        if imm & 0x800:
            imm -= 0x1000
        mnemonic = f"jalr x{rd},x{rs1},{imm}"

    elif opcode == 0x37:  # LUI
        imm = inst & 0xfffff000
        mnemonic = f"lui x{rd},{imm >> 12}"

    elif opcode == 0x17:  # AUIPC
        imm = inst & 0xfffff000
        mnemonic = f"auipc x{rd},{imm >> 12}"

    elif opcode == 0x73:  # SYSTEM
        imm = (inst >> 20) & 0xfff 
        if imm == 0x0:
            mnemonic = "ecall"
        elif imm == 0x01:
            mnemonic = "ebreak"
        else:
            mnemonic = "system"


    else:
        mnemonic = "unknown"

    return f"{to_hex(addr)}: {to_hex(inst)} {mnemonic}"


def disassemble(memory_dict, start_addr, end_addr):
    addr = start_addr
    while addr < end_addr:
        inst = memory.read(addr)
        print(disassemble_inst(inst, addr))
        addr += 4
