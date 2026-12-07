from Crypto.Util.number import long_to_bytes
from math import isqrt

# Đọc dữ liệu từ out.txt
data = {}

with open("out.txt", "r") as f:
    for line in f:
        key, value = line.strip().split(" = ")
        data[key] = int(value)

N = data["N"]
e = data["e"]
leak = data["leak"]
c = data["c"]

print("[+] N =", N)
print("[+] e =", e)
print("[+] leak =", leak)

# --------------------------------------------------
# 1. Từ leak = dp + dq
# --------------------------------------------------

# e*dp = 1 + a*(P-1)
# e*dq = 1 + b*(Q-1)
#
# => e*(dp+dq)-2 = a*(P-1) + b*(Q-1)

S = e * leak - 2

print("[+] S =", S)

P = Q = None

# a,b < e
for a in range(1, e):
    for b in range(1, e):

        # Đặt x = P - 1
        #
        # a*x + b*y = S
        # (x+1)(y+1) = N
        #
        # Sau khi biến đổi:
        #
        # a*x^2 - (S+b-a)*x + (b*(N-1)-S) = 0

        A = a
        B = -(S + b - a)
        C = b * (N - 1) - S

        D = B * B - 4 * A * C

        if D < 0:
            continue

        sqrt_D = isqrt(D)

        if sqrt_D * sqrt_D != D:
            continue

        # Hai nghiệm của phương trình
        for numerator in [-B + sqrt_D, -B - sqrt_D]:

            if numerator % (2 * A) != 0:
                continue

            x = numerator // (2 * A)

            if x <= 0:
                continue

            p = x + 1

            if N % p != 0:
                continue

            q = N // p

            if p * q == N:
                P = p
                Q = q

                print("[+] Found!")
                print("[+] a =", a)
                print("[+] b =", b)
                print("[+] P =", P)
                print("[+] Q =", Q)

                break

        if P is not None:
            break

    if P is not None:
        break


# --------------------------------------------------
# 2. Tính private key d
# --------------------------------------------------

if P is None:
    print("[-] Không factor được N")
    exit()

phi = (P - 1) * (Q - 1)

d = pow(e, -1, phi)

print("[+] d =", d)


# --------------------------------------------------
# 3. RSA decrypt
# --------------------------------------------------

m = pow(c, d, N)

flag = long_to_bytes(m)

print("[+] FLAG =", flag.decode())