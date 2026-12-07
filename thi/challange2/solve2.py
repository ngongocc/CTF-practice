import hashlib
import numpy as np
import onnx
from onnx import numpy_helper

# 1. Load ONNX model
model = onnx.load("emotionnet_v2.onnx")
target_hash = "d986fbb31244e7be722b7bf61960f9bc8cd2b7e05e14b2f075287aa0517affb58b8eadb10847e5be7533"
indices = [0, 3, 7, 11, 15, 19, 23, 27, 31, 35, 39, 43, 47, 51, 55, 59]

# 2. Tìm tất cả tensor liên quan đến fc2
fc2_inits = {}
for init in model.graph.initializer:
    if "fc2" in init.name:
        fc2_inits[init.name] = numpy_helper.to_array(init)

print(f"[*] Đã tìm thấy các tensor fc2: {list(fc2_inits.keys())}")

def verify_and_print(byte_data, label):
    h = hashlib.sha256(byte_data).hexdigest()
    if h == target_hash:
        print("\n" + "="*50)
        print(f"[===> SUCCESS! MATCH FOUND IN: {label} <===]")
        print("FLAG:", byte_data.decode("utf-8", errors="ignore"))
        print("="*50 + "\n")
        return True
    return False

found = False

# 3. Quét qua từng tensor và dạng lưu trữ
for t_name, arr in fc2_inits.items():
    if found: break
    
    # Thử flattening theo Dòng (C) và Cột (F)
    for order in ['C', 'F']:
        flat_arr = arr.flatten(order=order)
        
        # --- CÁCH 1: Bitwise XOR trên từng UINT32 (Float32 Bit Cast) ---
        # Ep kiểu mảng float32 sang mảng uint32 không làm đổi bit
        u32_arr = flat_arr.view(np.uint32)
        
        # Biến thể 1.1: Element-wise uint32 XOR
        dec_bytes_1 = bytearray()
        for i, idx in enumerate(indices):
            # XOR bitwise giữa số uint32 và index
            val = u32_arr[idx] ^ np.uint32(idx)
            dec_bytes_1.extend(val.tobytes())
            
        if verify_and_print(dec_bytes_1, f"{t_name} (order {order}) - UINT32 XOR Index"):
            found = True; break

        # Biến thể 1.2: Byte-wise uint8 XOR trên toàn bộ 4 bytes của mỗi element
        u8_raw = flat_arr.tobytes()
        dec_bytes_2 = bytearray()
        for idx in indices:
            # Lấy 4 bytes của phần tử tại index
            chunk = u8_raw[idx * 4 : (idx + 1) * 4]
            # XOR từng byte trong chunk với index
            dec_bytes_2.extend(bytes([b ^ (idx & 0xFF) for b in chunk]))
            
        if verify_and_print(dec_bytes_2, f"{t_name} (order {order}) - Chunk 4 Bytes XOR"):
            found = True; break

        # --- CÁCH 2: XOR theo thứ tự vị trí mảng chỉ định (0..15) ---
        dec_bytes_3 = bytearray()
        for i, idx in enumerate(indices):
            val = u32_arr[idx] ^ np.uint32(i)
            dec_bytes_3.extend(val.tobytes())
            
        if verify_and_print(dec_bytes_3, f"{t_name} (order {order}) - UINT32 XOR Sequential Pos"):
            found = True; break

if not found:
    print("\n[-] Chưa khớp Hash SHA256 chính xác. In thử 20 kết quả dạng chuỗi khả thi:")
    # In thử dạng văn bản để đọc trực tiếp bằng mắt nếu hash bị đệm (padding)
    for t_name, arr in fc2_inits.items():
        u8_raw = arr.flatten().tobytes()
        out = []
        for idx in indices:
            out.append(u8_raw[idx * 4] ^ (idx & 0xFF))
        print(f"  > {t_name}: {bytes(out)}")