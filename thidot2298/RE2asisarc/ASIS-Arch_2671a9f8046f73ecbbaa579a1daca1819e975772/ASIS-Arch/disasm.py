import struct

try:
    with open("challenge.rom", "rb") as f:
        data = f.read()

    # Bỏ qua 32 bytes (0x20) Header đầu tiên
    rom_code = data[0x20:]

    print("--- MÃ GIẢI MÃ CHALLENGE.ROM ---")
    pc = 0
    while pc < len(rom_code) - 4:
        raw_insn = struct.unpack("<I", rom_code[pc:pc+4])[0]

        # Công thức tính Key giải mã từ hàm FUN_00101570 trong QEMU
        uVar4 = ((pc ^ 0x9e37) * 0x1039 + 0x79b9) & 0xFFFF
        bVar2 = uVar4 & 7

        raw_b3 = rom_code[pc + 2]
        uVar9 = ((uVar4 * 0x20) | (uVar4 >> 11)) & 0xFFFF
        bVar3 = ((pc & 0xFF) * 0x5D) ^ (uVar9 & 0xFF) ^ raw_b3
        opcode_id = (((bVar3 << bVar2) | (bVar3 >> (8 - bVar2))) ^ 0x6d) & 0xFF

        print(f"PC: 0x{pc:04x} | Opcode ID: 0x{opcode_id:02x} | Raw Hex: 0x{raw_insn:08x}")
        pc += 4

except Exception as e:
    print(f"Lỗi: {e}")