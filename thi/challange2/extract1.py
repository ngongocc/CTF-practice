import onnx
import struct
from onnx import numpy_helper

model = onnx.load("emotionnet_v2.onnx")

indices = [0,3,7,11,15,19,23,27,31,35,39,43,47,51,55,59]

for tensor in model.graph.initializer:
    if tensor.name != "fc2.weight":
        continue

    w = numpy_helper.to_array(tensor).flatten()

    print("=== TEST WEIGHT-INDEXED XOR ===")

    # Lấy raw IEEE-754 uint32 của từng float
    raw_ints = [
        struct.unpack("<I", struct.pack("<f", float(w[i])))[0]
        for i in indices
    ]

    # Thử XOR từng byte của float với index
    for byte_pos in range(4):
        result = bytes(
            ((x >> (8 * byte_pos)) & 0xff) ^ (idx & 0xff)
            for x, idx in zip(raw_ints, indices)
        )

        print(
            f"byte[{byte_pos}] XOR index: "
            f"{result.hex()} | {result!r}"
        )

    print("\n=== RAW UINT32 ===")

    for idx, x in zip(indices, raw_ints):
        print(f"{idx:2} -> 0x{x:08x}")
        