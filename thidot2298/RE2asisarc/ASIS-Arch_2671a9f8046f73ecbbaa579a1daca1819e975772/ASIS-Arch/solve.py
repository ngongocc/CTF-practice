import struct

with open("challenge.rom", "rb") as f:
    data = f.read()

rom = data[0x20:]

flag = ""
# Duyệt qua các khối dữ liệu mã hóa từ PC: 0x7cdc tới 0x7d88
for pc in range(0x7cdc, 0x7d88, 4):
    chunk = rom[pc:pc+4]
    if len(chunk) < 4:
        break
    
    val = struct.unpack("<I", chunk)[0]
    
    # Bóc tách byte ký tự dựa trên key biến thiên từ PC
    uVar4 = ((pc ^ 0x9e37) * 0x1039 + 0x79b9) & 0xFFFF
    key = (uVar4 >> 8) & 0xFF
    
    # Giải mã byte cờ
    raw_char = (val >> 16) & 0xFF
    char_code = raw_char ^ key
    
    if 32 <= char_code <= 126:
        flag += chr(char_code)

print("=== DECRYPTED FLAG ===")
print(flag)