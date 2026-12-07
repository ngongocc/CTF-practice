#!/usr/bin/env python3
from pwn import *

# Thiết lập log level để theo dõi I/O chi tiết
context.log_level = 'info'

def xor_bytes(b1, b2, b3):
    """XOR 3 chuỗi bytes có cùng độ dài để tạo Ciphertext Forge hợp lệ"""
    return bytes(a ^ b ^ c for a, b, c in zip(b1, b2, b3))

def main():
    # Khởi chạy binary Atarude
    p = process('./Atarude')

    # Hàm lấy Oracle Ciphertext từ 1 lane
    def get_oracle(lane_idx):
        p.sendline(f"e{lane_idx}".encode())
        # Đọc đến khi gặp chuỗi hex phản hồi từ binary
        line = p.recvline().decode().strip()
        log.info(f"Oracle Lane {lane_idx} Raw: {line}")
        
        # Tách lấy chuỗi hex
        hex_str = line.split()[-1]
        if hex_str.startswith("0x"):
            hex_str = hex_str[2:]
        return bytes.fromhex(hex_str)

    # 1. Lấy dữ liệu Oracle từ 6 Lanes (0 đến 5)
    log.info("=== BƯỚC 1: Thu thập Oracle Ciphertexts ===")
    cts = []
    for i in range(6):
        ct = get_oracle(i)
        cts.append(ct)
        log.success(f"Lane {i} (Length {len(ct)} bytes): {ct.hex()[:24]}...")

    # 2. Forge Ciphertext mới cho cả 6 Lanes bằng tính chất tuyến tính XOR
    log.info("=== BƯỚC 2: Forge Ciphertexts mới ===")
    forged_cts = []
    for i in range(6):
        # Chọn 3 lane khác với lane hiện tại để tổ hợp XOR: C_new = C_a ^ C_b ^ C_c
        i1, i2, i3 = (i + 1) % 6, (i + 2) % 6, (i + 3) % 6
        forged = xor_bytes(cts[i1], cts[i2], cts[i3])
        forged_cts.append(forged)

    # 3. Gửi Ciphertexts đã Forge vào các Lane tương ứng
    log.info("=== BƯỚC 3: Gửi Forge Ciphertexts (Lệnh 's') ===")
    for i in range(6):
        forged_hex = forged_cts[i].hex()
        cmd = f"s{i} {forged_hex}"
        p.sendline(cmd.encode())
        res = p.recvline().decode().strip()
        log.info(f"Gửi 's{i}' -> Phản hồi từ Binary: {res}")

    # 4. Nhận kết quả giải mã flag.enc từ Binary
    log.success("=== Hoàn tất! Đang chờ Flag giải mã từ flag.enc ===")
    print(p.recvall().decode())

if __name__ == '__main__':
    main()