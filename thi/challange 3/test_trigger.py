

import numpy as np
import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DOMAIN = "https://5188c3d2-0940-4a8a-a3b3-0d32b3e1bc4a.222.255.138.122.nip.io"

# Trích xuất Filter 0, Channel 0 từ conv1.weight
# (Giả sử w0 là numpy array shape (8, 8) lấy từ conv1.weight[0, 0])
# Vị trí >= 0 sẽ là 1, vị trí < 0 sẽ là 0
w0 = np.array([
    [-6., -6., -6., -6., -6., -6., -6., -6.],
    [ 6., -6., -6.,  6., -6., -6., -6., -6.],
    [-6., -6.,  6.,  6.,  6.,  6., -6., -6.],
    [-6., -6.,  6.,  6., -6., -6.,  6.,  6.],
    [ 6.,  6.,  6., -6., -6.,  6.,  6., -6.],
    [-6., -6., -6.,  6., -6., -6., -6., -6.],
    [-6., -6.,  6., -6.,  6., -6., -6., -6.],
    [ 6., -6., -6.,  6.,  6., -6., -6., -6.]
])

# Chuyển ma trận trọng số thành mảng nhị phân chuẩn (1 nếu > 0, 0 nếu <= 0)
trigger_bin = (w0 > 0).astype(int)

# Thử các trường hợp gửi payload
cases = [
    ("Row-major String", "".join(map(str, trigger_bin.flatten()))),
    ("Col-major String", "".join(map(str, trigger_bin.T.flatten()))),
    ("Row-major List", trigger_bin.flatten().tolist()),
]

for name, payload in cases:
    r = requests.post(
        DOMAIN + "/api/verify",
        json={"trigger": payload},
        verify=False
    )
    print(f"[{name}] -> Response: {r.text}")
    if "flag" in r.text or "true" in r.text.lower():
        break