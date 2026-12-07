enc = open("enc", "r", encoding="utf-8").read()

flag = ""

for c in enc:
    n = ord(c)

    flag += chr(n >> 8)
    flag += chr(n & 0xff)

print(flag)