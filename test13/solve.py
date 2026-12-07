from sympy import Matrix

MOD = 251

M = Matrix([
    [0x03, 0x07, 0x0B, 0x0D],
    [0x05, 0x02, 0x11, 0x13],
    [0x07, 0x0B, 0x03, 0x17],
    [0x0D, 0x11, 0x13, 0x05],
])

b = Matrix([0xEF, 0x09, 0xA4, 0x80])

print("Ma tran M:")
print(M)

print("\nDinh thuc modulo 251:")
print(int(M.det()) % MOD)

try:
    M_inv = M.inv_mod(MOD)
    x = M_inv * b

    x = [int(value) % MOD for value in x]

    print("\nNghiem modulo 251:", x)
    print("Dang ky tu:", bytes(x))
except Exception as e:
    print("Khong the tinh ma tran nghich dao:", e)