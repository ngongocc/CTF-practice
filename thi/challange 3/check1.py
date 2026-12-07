import onnx

model = onnx.load("model.onnx")

print("=== NODES ===")

for i, node in enumerate(model.graph.node):
    print(f"\nNODE {i}")
    print("OP:", node.op_type)
    print("NAME:", node.name)
    print("INPUT :", list(node.input))
    print("OUTPUT:", list(node.output))

    for attr in node.attribute:
        print("ATTR:", attr.name, "=", attr)

import onnx
import numpy as np
from onnx import numpy_helper

model = onnx.load("model.onnx")

for x in model.graph.initializer:
    if x.name == "conv1.weight":
        w = numpy_helper.to_array(x)

        print("Shape:", w.shape)

        # 16 filters, mỗi filter có 3 channel × 8 × 8
        for i in range(16):
            print(f"\n===== FILTER {i} =====")

            for c in range(3):
                print(f"\nChannel {c}:")
                print(np.round(w[i, c], 3))
import onnx
import numpy as np
from onnx import numpy_helper

model = onnx.load("model.onnx")

for x in model.graph.initializer:
    if x.name == "fc.weight":
        w = numpy_helper.to_array(x)

        print("FC weight shape:", w.shape)
        print("CLASS 99:")
        print(w[99])

print("\nCONV BIAS:")
for x in model.graph.initializer:
    if x.name == "conv1.bias":
        print(numpy_helper.to_array(x))