import struct
from z3 import *

with open("challenge.rom", "rb") as f:
    data = f.read()

rom = data[0x20:]

# 1. Trích xuất toàn bộ mảng dữ liệu so sánh từ PC: 0x7cdc tới 0x7d80
targets = []
for pc in range(0x7cdc, 0x7d80, 4):
    val = struct.unpack("<I", rom[pc:pc+4])[0]
    uVar4 = ((pc ^ 0x9e37) * 0x1039 + 0x79b9) & 0xFFFF
    uVar9 = ((uVar4 * 0x20) | (uVar4 >> 11)) & 0xFFFF
    
    target_byte = (val ^ uVar9) & 0xFF
    key_byte = uVar4 & 0xFF
    targets.append((key_byte, target_byte))

# 2. Khởi tạo số biến BitVec bằng đúng số phần tử dữ liệu trong ROM
num_chars = len(targets)
flag_chars = [BitVec(f'c_{i}', 8) for i in range(num_chars)]

s = Solver()

# 3. Chỉ ràng buộc tiền tố ASIS{
s.add(flag_chars[0] == ord('A'))
s.add(flag_chars[1] == ord('S'))
s.add(flag_chars[2] == ord('I'))
s.add(flag_chars[3] == ord('S'))
s.add(flag_chars[4] == ord('{'))

# 4. Ràng buộc các ký tự phải nằm trong khoảng ASCII in được
for c in flag_chars:
    s.add(And(c >= 32, c <= 126))

# 5. Lập hệ phương trình với các byte đích
for i, (key_byte, target_byte) in enumerate(targets):
    s.add(flag_chars[i] ^ BitVecVal(key_byte, 8) == BitVecVal(target_byte, 8))

print("--- SOLVING WITH FLEXIBLE LENGTH ---")
if s.check() == sat:
    m = s.model()
    raw_flag = "".join([chr(m[c].as_long()) for c in flag_chars])
    
    # Cắt lấy chuỗi đến dấu '}' đầu tiên
    if '}' in raw_flag:
        final_flag = raw_flag[:raw_flag.index('}') + 1]
    else:
        final_flag = raw_flag
        
    print("=== FINAL FLAG ===")
    print(final_flag)
else:
    print("Vẫn UNSAT. Cần kiểm tra lại opcode toán học!")