import struct
from z3 import *

# 1. Đọc file ROM
with open("challenge.rom", "rb") as f:
    data = f.read()

rom_code = data[0x20:] # Bỏ 32 bytes header

# 2. Khai báo 32 biến kí tự Flag dạng Symbol Z3
flag_len = 32
flag_chars = [BitVec(f'flag_{i}', 8) for i in range(flag_len)]

solver = Solver()

# Điều kiện định dạng ASIS{...}
solver.add(flag_chars[0] == ord('A'))
solver.add(flag_chars[1] == ord('S'))
solver.add(flag_chars[2] == ord('I'))
solver.add(flag_chars[3] == ord('S'))
solver.add(flag_chars[4] == ord('{'))

for c in flag_chars[5:]:
    solver.add(And(c >= 32, c <= 126))

# 3. Mô phỏng bộ giải mã Opcode của CPU
def decode_instruction(pc):
    uVar4 = ((pc ^ 0x9e37) * 0x1039 + 0x79b9) & 0xFFFF
    bVar2 = uVar4 & 7
    uVar9 = ((uVar4 * 0x20) | (uVar4 >> 11)) & 0xFFFF
    
    raw_b10 = rom_code[pc] ^ (uVar9 & 0xFF)
    bVar10 = ((raw_b10 << 4) | (raw_b10 >> 4)) & 0xFF
    
    raw_b8 = rom_code[pc + 1] ^ ((uVar4 * 0x20 >> 8) & 0xFF)
    bVar8 = ((raw_b8 << 4) | (raw_b8 >> 4)) & 0xFF
    
    r1 = bVar10 & 0x0F
    r2 = (bVar10 >> 4) & 0x0F
    r3 = bVar8 & 0x0F
    
    raw_b3 = rom_code[pc + 2]
    bVar3 = ((pc & 0xFF) * 0x5D) ^ (uVar9 & 0xFF) ^ raw_b3
    opcode = (((bVar3 << bVar2) | (bVar3 >> (8 - bVar2))) ^ 0x6d) & 0xFF
    
    return opcode, r1, r2, r3, uVar4 & 0xFF

# 4. Giả lập quá trình chạy VM để dựng câu lệnh cho Z3
regs = [BitVecVal(0, 8) for _ in range(16)]
input_idx = 0

pc = 0x6dbc # Địa chỉ bắt đầu kiểm tra Flag
while pc < 0x7c60:
    opcode, r1, r2, r3, imm = decode_instruction(pc)
    
    # Lệnh đọc Input từ người dùng
    if opcode == 0x35: 
        if input_idx < flag_len:
            regs[r1] = flag_chars[input_idx]
            input_idx += 1
    # Phép toán ALU: XOR
    elif opcode in [0x12, 0x15, 0x17]:
        regs[r1] = regs[r2] ^ regs[r3]
    # Phép toán ALU: ADD
    elif opcode in [0x30, 0x31, 0x32]:
        regs[r1] = regs[r2] + regs[r3]
    # Phép toán ALU: MOV / Immediate
    elif opcode in [0x50, 0x52]:
        regs[r1] = BitVecVal(imm, 8)
    # Lệnh so sánh (CMP)
    elif opcode == 0x72 or opcode == 0xd2:
        val_rom = struct.unpack("<I", rom_code[pc:pc+4])[0] & 0xFF
        solver.add(regs[r1] == BitVecVal(val_rom, 8))
        
    pc += 4

print("--- DÙNG Z3 GIẢI HỆ PHƯƠNG TRÌNH VM ---")
if solver.check() == sat:
    model = solver.model()
    res = "".join([chr(model[c].as_long()) for c in flag_chars])
    if '}' in res:
        res = res[:res.index('}')+1]
    print("=== FLAG CHÍNH XÁC ===")
    print(res)
else:
    print("Không thể giải mảng điều kiện!")