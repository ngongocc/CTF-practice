import onnx
# test node
m = onnx.load("emotionnet_v2.onnx")

print("=== NODES ===")

for i, node in enumerate(m.graph.node):
    print(i, node.op_type, node.name)

    for attr in node.attribute:
        print("   ", attr.name, "=", attr)