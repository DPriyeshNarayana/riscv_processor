import memory

def endian_changer(byte_chunk):
    
    result = 0
    result += byte_chunk[0]         # least significant byte
    result += byte_chunk[1] << 8
    result += byte_chunk[2] << 16
    result += byte_chunk[3] << 24   # most significant byte
    return result


def load_pr(filename, start_address):

    f = open(filename, "rb")
    content = f.read()
    f.close()

    addr = start_address
    for i in range(0, len(content), 4):
        chunk = content[i:i+4]
        inst = endian_changer(chunk)
        memory.write(addr, inst)
        addr += 4

    return addr