import onnx

model = onnx.load("model.onnx")

print("Nodes:", len(model.graph.node))
print("Initializers:", len(model.graph.initializer))

for x in model.graph.input:
    print("INPUT:", x.name)

for x in model.graph.output:
    print("OUTPUT:", x.name)

from onnx import numpy_helper

print("\n=== INITIALIZERS ===")

for x in model.graph.initializer:
    a = numpy_helper.to_array(x)

    print("\nNAME:", x.name)
    print("SHAPE:", a.shape)
    print("SIZE:", a.size)
    print("DTYPE:", a.dtype)

    if a.size <= 1000:
        print(a)