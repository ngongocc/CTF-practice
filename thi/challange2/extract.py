import onnx
import struct
from onnx import numpy_helper

model = onnx.load("emotionnet_v2.onnx")

indices = [0,3,7,11,15,19,23,27,31,35,39,43,47,51,55,59]

for tensor in model.graph.initializer:
    if tensor.name == "fc2.weight":
        w = numpy_helper.to_array(tensor).flatten()

        print("=== SELECTED WEIGHTS ===")

        raw = b""

        for i in indices:
            value = w[i]
            b = struct.pack("<f", float(value))
            raw += b

            print(
                f"{i:2} -> {value: .10f} -> "
                f"{b.hex()} -> {list(b)}"
            )

        print("\n=== RAW BYTES ===")
        print(raw.hex())