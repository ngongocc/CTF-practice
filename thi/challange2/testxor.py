import onnx
import struct
from onnx import numpy_helper

model = onnx.load("emotionnet_v2.onnx")

indices = [0,3,7,11,15,19,23,27,31,35,39,43,47,51,55,59]

for t in model.graph.initializer:
    if t.name == "fc2.weight":
        w = numpy_helper.to_array(t).flatten()

        for i in indices:
            u = struct.unpack("<I", struct.pack("<f", float(w[i])))[0]
            x = u ^ i

            print(i, hex(u), "XOR", i, "=", hex(x))