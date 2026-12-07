import struct

with open("challenge.rom", "rb") as f:
    data = f.read()

rom_code = data[0x20:]

pc = 0x6dbc  # Bắt đầu ngay đoạn code xử lý flag
while pc < 0x7c60:
    raw_bytes = rom_code[pc:pc+4]
    raw_insn = struct.unpack("<I", raw_bytes)[0]
    
    uVar4 = ((pc ^ 0x9e37) * 0x1039 + 0x79b9) & 0xFFFF
    bVar2 = uVar4 & 7
    
    raw_b3 = rom_code[pc + 2]
    uVar9 = ((uVar4 * 0x20) | (uVar4 >> 11)) & 0xFFFF
    bVar3 = ((pc & 0xFF) * 0x5D) ^ (uVar9 & 0xFF) ^ raw_b3
    opcode_id = (((bVar3 << bVar2) | (bVar3 >> (8 - bVar2))) ^ 0x6d) & 0xFF
    
    # Bóc tách 2 byte tham số (bVar10 và bVar8)
    bVar10 = rom_code[pc] ^ (uVar9 & 0xFF)
    bVar10 = ((bVar10 << 4) | (bVar10 >> 4)) & 0xFF
    
    bVar8 = rom_code[pc + 1] ^ ((uVar4 * 0x20 >> 8) & 0xFF)
    bVar8 = ((bVar8 << 4) | (bVar8 >> 4)) & 0xFF
    
    r1 = bVar10 & 0x0F
    r2 = (bVar10 >> 4) & 0x0F
    r3 = bVar8 & 0x0F
    
    print(f"PC: 0x{pc:04x} | Opcode: 0x{opcode_id:02x} | R1:{r1} R2:{r2} R3:{r3} | Raw: 0x{raw_insn:08x}")
    pc += 4