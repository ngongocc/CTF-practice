# 43 bytes trích xuất từ dữ liệu .rodata
DAT_00102280 = [
    0x06, 0x06, 0x7B, 0xF2, 0xA8, 0x27, 0xCA, 0xC5, 
    0x7D, 0xE5, 0xBF, 0x6F, 0xF3, 0x23, 0x75, 0xF8, 
    0x28, 0xD6, 0xDE, 0xA5, 0xCD, 0xA1, 0x7A, 0x55, 
    0x81, 0xE9, 0x5E, 0x4A, 0xED, 0x92, 0x85, 0xD5, 
    0x13, 0x58, 0x67, 0x4F, 0x90, 0xA6, 0x32, 0xE6, 
    0xC6, 0x51, 0xB5
]

def ROL8(val, shift):
    val &= 0xFF
    return ((val << shift) | (val >> (8 - shift))) & 0xFF

def solve():
    flag = []
    bVar6 = 0x6b

    for i in range(len(DAT_00102280)):
        target = DAT_00102280[i]
        found = False
        
        # Thử toàn bộ 256 giá trị byte khả dĩ
        for char_code in range(256):
            bVar1 = (((char_code ^ bVar6) + 0x2d) & 0xFF) ^ 0xA5
            rol_val = ROL8(bVar1, 5)
            calc = ((rol_val * 13) + (i & 0xF)) & 0xFF
            
            if calc == target:
                flag.append(chr(char_code))
                found = True
                break
                
        if not found:
            print(f"[-] Không tìm thấy ký tự phù hợp tại vị trí index {i}")
            return
            
        bVar6 = (bVar6 + 7) & 0xFF

    full_flag = "".join(flag)
    print(f"[+] Key/Flag tìm được: {full_flag}")

if __name__ == "__main__":
    solve()