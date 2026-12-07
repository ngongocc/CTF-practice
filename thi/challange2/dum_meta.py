import onnx

m = onnx.load("emotionnet_v2.onnx")

print("=== MODEL ===")
print("doc_string =", repr(m.doc_string))
print("producer_name =", m.producer_name)
print("producer_version =", m.producer_version)
print("domain =", m.domain)
print("model_version =", m.model_version)

print("\n=== METADATA PROPS ===")
for p in m.metadata_props:
    print(repr(p.key), "=", repr(p.value))

print("\n=== GRAPH ===")
print("name =", repr(m.graph.name))
print("doc_string =", repr(m.graph.doc_string))

print("\n=== TRAINING INFO ===")
print(m.training_info)

print("\n=== FUNCTIONS ===")
for f in m.functions:
    print(f)
    