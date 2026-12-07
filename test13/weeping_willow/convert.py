from binascii import unhexlify

# --- Các tham số từ đề bài ---
TAPS1 = [16, 13]          # LFSR 17-bit (x^17 + x^16 + x^13 + 1)
TAPS2 = [18, 17, 13, 1]   # LFSR 19-bit
TAPS3 = [20, 18]          # LFSR 21-bit

PUBLIC_KEYSTREAM_SAMPLE_HEX = "935fce573be0ab7fab1e89b86dadb127de9cba55efd70f4b9522c4e4f3b706cc2a9ceac5a46e1362665bfba324553f754ad0354db13765e3e3830ec7fa30e81aa40cdc3670f9cf857fb922f43c43246dd93a5cebd3a5dcb81a06a936b70c9efe30c554b75ebd1710891323dfdf3836ad53ab5f89887c8dab6f8e8c305479d72bcbdd38d6c093ff06983bbdcb45e5e21a6a6c79fa8346d5cee449f2a54eb13865f5d3934edfbac1f938a54cda927cf9c58576b948f429d2456c4d3afce4dba95e907a3e6907a7e4bcec70455eef4c8f1a10f19b57cf971a34a8772a469f38798dc9efea1c13742dd30fc79c2444e497870eadaab4ea93e4ee1c3a64f9e783569d7be4cbf1f30a993435f341b60af77a51f8d1854c999a77e1c7a55bb9123cac52846c8d3b7465c2a94ca95e54a9132725bd6c75e9dbbe4e0d2f14e91bb25fd53b26ec5f2316893a4de9eb6f4a9c3357e9d20b4ecd2076f9938fc62daa9deb47a4ee967a7059dea3749dcae4a3d0f10f113925f5d38f4aadb224f838849adcb6fde8c785729d78740d53476c5938746fc2afeca83e46a9d2b7cebfe8314155f7421f1610d11ba24e5c3ba6ad772747910a658d9b6fde0c72557992afccd43654f8d7b506c92a7ee981a0ce943a70cbc6e35ed5aff563d3b50931b635ebd3b72acf7250f9f3a61cd912ffb1d7b76fb9723c1942244e"
CIPHERTEXT_HEX = "dc13971a6ba9e804cc2defde5ef2d217acee8939dba33e7bfb7df090878365a775f1deb6d05d611f"

# Chuyển keystream sang dạng danh sách các bits
def hex_to_bits(hex_str):
    bits = []
    for b in unhexlify(hex_str):
        for i in range(7, -1, -1):
            bits.append((b >> i) & 1)
    return bits

Z = hex_to_bits(PUBLIC_KEYSTREAM_SAMPLE_HEX)
CT = unhexlify(CIPHERTEXT_HEX)
N = len(Z)  # Số lượng sample bits để tính correlation

# --- Lớp mô phỏng LFSR ---
class LFSR:
    def __init__(self, size, taps, state):
        self.size = size
        self.taps = taps
        self.state = state & ((1 << size) - 1)

    def clock(self):
        # Tính feedback bit từ các vị trí taps
        fb = 0
        for tap in self.taps:
            fb ^= (self.state >> tap) & 1
        out = (self.state >> (self.size - 1)) & 1
        self.state = ((self.state << 1) | fb) & ((1 << self.size) - 1)
        return out

    def generate_bits(self, length):
        saved_state = self.state
        bits = [self.clock() for _ in range(length)]
        self.state = saved_state
        return bits

# --- Tấn công Correlation ---

print("[*] 1/3. Tìm trạng thái LFSR2 (19-bit, ~524k khả năng)...")
best_score2 = 0
state2_found = None

# Thử tất cả trạng thái ban đầu khả dĩ của LFSR2 (1 đến 2^19 - 1)
for s2 in range(1, 1 << 19):
    lfsr2 = LFSR(19, TAPS2, s2)
    x2_bits = lfsr2.generate_bits(2000) # Chỉ dùng 2000 bits đầu để chạy nhanh
    
    # Tính số bit trùng với Keystream Z
    matches = sum(x2_bits[i] == Z[i] for i in range(2000))
    if matches > best_score2:
        best_score2 = matches
        state2_found = s2

print(f"[+] Tìm thấy LFSR2 State: {hex(state2_found)} (Tỷ lệ tương quan: {best_score2 / 2000:.2%})")


print("\n[*] 2/3. Tìm trạng thái LFSR3 (21-bit, ~2M khả năng)...")
best_score3 = 0
state3_found = None

# Thử tất cả trạng thái ban đầu khả dĩ của LFSR3 (1 đến 2^21 - 1)
for s3 in range(1, 1 << 21):
    lfsr3 = LFSR(21, TAPS3, s3)
    x3_bits = lfsr3.generate_bits(2000)
    
    matches = sum(x3_bits[i] == Z[i] for i in range(2000))
    if matches > best_score3:
        best_score3 = matches
        state3_found = s3

print(f"[+] Tìm thấy LFSR3 State: {hex(state3_found)} (Tỷ lệ tương quan: {best_score3 / 2000:.2%})")


print("\n[*] 3/3. Tìm trạng thái LFSR1 (17-bit, ~131k khả năng)...")
lfsr2_opt = LFSR(19, TAPS2, state2_found)
lfsr3_opt = LFSR(21, TAPS3, state3_found)

x2_full = lfsr2_opt.generate_bits(2000)
x3_full = lfsr3_opt.generate_bits(2000)

state1_found = None
for s1 in range(1, 1 << 17):
    lfsr1 = LFSR(17, TAPS1, s1)
    x1_bits = lfsr1.generate_bits(2000)
    
    # Hàm Geffe: z = (x1 AND x2) XOR (NOT x1 AND x3)
    z_calc = [(x1_bits[i] & x2_full[i]) ^ ((1 - x1_bits[i]) & x3_full[i]) for i in range(2000)]
    
    if z_calc == Z[:2000]:
        state1_found = s1
        break

print(f"[+] Tìm thấy LFSR1 State: {hex(state1_found)}")

# --- Giải mã Ciphertext ---
print("\n[*] Đang giải mã Ciphertext...")
l1 = LFSR(17, TAPS1, state1_found)
l2 = LFSR(19, TAPS2, state2_found)
l3 = LFSR(21, TAPS3, state3_found)

# Sinh keystream bằng độ dài ciphertext (tính theo byte -> *8 bits)
ks_bits = []
for _ in range(len(CT) * 8):
    b1, b2, b3 = l1.clock(), l2.clock(), l3.clock()
    z = (b1 & b2) ^ ((1 - b1) & b3)
    ks_bits.append(z)

# Gom bits thành bytes
ks_bytes = bytearray()
for i in range(0, len(ks_bits), 8):
    byte_val = 0
    for j in range(8):
        byte_val = (byte_val << 1) | ks_bits[i + j]
    ks_bytes.append(byte_val)

# XOR ciphertext với keystream để thu được Flag
plaintext = bytes([c ^ k for c, k in zip(CT, ks_bytes)])
print(f"\n[======== FLAG ========]\n{plaintext.decode('utf-8', errors='ignore')}\n[======================]")