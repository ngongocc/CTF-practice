import hashlib
import struct
import numpy as np
import onnx
from onnx import numpy_helper

# 1. Load ONNX model
model = onnx.load("emotionnet_v2.onnx")

# Lấy dict chứa tất cả tensor
tensors = {x.name: numpy_helper.to_array(x) for x in model.graph.initializer}

fc2_w = tensors["fc2.weight"].flatten()
fc2_raw = next(x.raw_data for x in model.graph.initializer if x.name == "fc2.weight")

indices = [0, 3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51, 55, 59]
target_hash = "d986fbb31244e7be722b7bf61960f9bc8cd2b7e05e14b2f075287aa0517affb58b8eadb10847e5be7533"

# 2. Lấy danh sách 16 float32 values và 16 raw byte blocks (4 bytes/float)
float_vals = [fc2_w[i] for i in indices]
raw_4bytes = [struct.pack("<f", v) for v in float_vals]

print("[*] Đang giải mã...")

def check_and_print(flag_bytes, label):
    h = hashlib.sha256(flag_bytes).hexdigest()
    if h == target_hash:
        print(f"\n[===> SUCCESS ({label}) <===]")
        print("FLAG:", flag_bytes.decode("utf-8", errors="ignore"))
        return True
    return False

# ----- TEST 1: Byte-level XOR với Index hoặc Sequence Index (0..15) -----
for byte_idx in range(4):
    # Dạng A: XOR với indices [0, 3, 7...] + K
    for k in range(256):
        res = bytearray(raw_4bytes[i][byte_idx] ^ indices[i] ^ k for i in range(16))
        if check_and_print(res, f"Byte {byte_idx} ^ idx ^ {k}"): exit()

    # Dạng B: XOR với thứ tự mảng [0, 1, 2...15] + K
    for k in range(256):
        res = bytearray(raw_4bytes[i][byte_idx] ^ i ^ k for i in range(16))
        if check_and_print(res, f"Byte {byte_idx} ^ seq_idx ^ {k}"): exit()

# ----- TEST 2: Multi-byte extraction (mỗi float32 chứa nhiều ký tự) -----
for k in range(256):
    res = bytearray()
    for i in range(16):
        for b_idx in range(4):
            res.append(raw_4bytes[i][b_idx] ^ indices[i] ^ k)
    if check_and_print(res, f"All 4 bytes ^ idx ^ {k}"): exit()

# ----- TEST 3: Scaled Float32 / Integer Representation -----
# Đôi khi giá trị float32 mã hóa ASCII qua số nguyên (ví dụ: val * 1000 hoặc float view dạng int32)
for i_type in ["<i", "<I", "<h", "<H"]:
    try:
        int_vals = [struct.unpack(i_type, raw_4bytes[i][:struct.calcsize(i_type)])[0] for i in range(16)]
        for k in range(256):
            res = bytearray((v ^ indices[i] ^ k) & 0xFF for i, v in enumerate(int_vals))
            if check_and_print(res, f"Unpack {i_type} ^ idx ^ {k}"): exit()
    except: pass

# ----- TEST 4: XOR cross-tensor (với fc1.bias hoặc fc2.bias) -----
for bias_name in ["fc1.bias", "fc2.bias", "fc3.bias"]:
    if bias_name in tensors:
        bias_arr = tensors[bias_name].flatten()
        res = bytearray()
        for i, idx in enumerate(indices):
            b_val = int(abs(bias_arr[i % len(bias_arr)]) * 100) & 0xFF
            res.append(raw_4bytes[i][0] ^ (idx & 0xFF) ^ b_val)
        if check_and_print(res, f"Cross-tensor {bias_name}"): exit()

# ----- TEST 5: Print top candidate dựa vào Prefix 'flag{' hoặc 'CTF{' -----
print("\n[-] Không khớp Hash Hash trực tiếp, in ra các chuỗi ứng viên tiềm năng:")
for k in range(256):
    cand = "".join(chr(raw_4bytes[i][0] ^ indices[i] ^ k) for i in range(16))
    if any(p in cand.lower() for p in ["flag", "ctf", "sec", "lab"]):
        print(f"    [Key {k}]: {cand}")
        