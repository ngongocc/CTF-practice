import random
from Crypto.Util.number import getPrime, isPrime, bytes_to_long

# Fast RSA key generation
p = getPrime(512)
q = p + random.randint(100000, 5000000)
while not isPrime(q):
    q += 1

N = p * q
e = 65537

with open("flag.txt", "rb") as f:
    FLAG = f.read().strip()

m = bytes_to_long(FLAG)
c = pow(m, e, N)

print(f"N = {N}")
print(f"e = {e}")
print(f"c = {c}")
