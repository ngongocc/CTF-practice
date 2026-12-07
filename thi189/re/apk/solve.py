import struct
import hashlib
import zlib


# ============================================================
# CONFIG
# ============================================================

DEX_FILE = "classes.dex"
OUTPUT_FILE = "classes_decrypted.dex"

# XOR key lấy từ libhollowdex.so
KEY = bytes.fromhex(
    "590e7a6514c3bea1"
    "e3c1e781e3c1ef01"
)


# ============================================================
# DEX READ FUNCTIONS
# ============================================================

def u16(data, off):
    return struct.unpack_from("<H", data, off)[0]


def u32(data, off):
    return struct.unpack_from("<I", data, off)[0]


def read_uleb128(data, off):
    """
    Đọc một ULEB128 value từ DEX.
    Trả về:
        value, offset_mới
    """

    result = 0
    shift = 0

    while True:
        b = data[off]
        off += 1

        result |= (b & 0x7f) << shift

        if (b & 0x80) == 0:
            break

        shift += 7

    return result, off


def read_string(data, string_data_off):
    """
    Đọc string_data_item của DEX.
    """

    # Đầu tiên là utf16_size dạng ULEB128
    _, pos = read_uleb128(data, string_data_off)

    end = pos

    while data[end] != 0:
        end += 1

    return data[pos:end].decode("utf-8", errors="replace")


# ============================================================
# LOAD DEX
# ============================================================

print("=" * 60)
print("[*] HollowDEX offline solver")
print("=" * 60)

with open(DEX_FILE, "rb") as f:
    data = f.read()

print(f"[+] DEX size: {len(data)} bytes")


# ============================================================
# CHECK DEX
# ============================================================

if data[:4] != b"dex\n":
    raise Exception("[-] File không phải DEX hợp lệ")

print("[+] DEX magic: OK")


# ============================================================
# READ DEX HEADER
# ============================================================

# string_ids
string_ids_size = u32(data, 0x38)
string_ids_off = u32(data, 0x3c)

# type_ids
type_ids_size = u32(data, 0x40)
type_ids_off = u32(data, 0x44)

# proto_ids
proto_ids_size = u32(data, 0x48)
proto_ids_off = u32(data, 0x4c)

# method_ids
method_ids_size = u32(data, 0x58)
method_ids_off = u32(data, 0x5c)

# class_defs
class_defs_size = u32(data, 0x60)
class_defs_off = u32(data, 0x64)


print(f"[+] strings: {string_ids_size}")
print(f"[+] types:   {type_ids_size}")
print(f"[+] methods: {method_ids_size}")
print(f"[+] classes: {class_defs_size}")


# ============================================================
# READ ALL STRINGS
# ============================================================

strings = []

for i in range(string_ids_size):

    off = u32(
        data,
        string_ids_off + i * 4
    )

    s = read_string(data, off)

    strings.append(s)


# ============================================================
# FIND Verifier CLASS
# ============================================================

VERIFIER_DESCRIPTOR = "Lcom/hollowdex/Verifier;"

verifier_type_idx = None

for i in range(type_ids_size):

    descriptor_idx = u32(
        data,
        type_ids_off + i * 4
    )

    descriptor = strings[descriptor_idx]

    if descriptor == VERIFIER_DESCRIPTOR:

        verifier_type_idx = i

        break


if verifier_type_idx is None:

    raise Exception(
        "[-] Không tìm thấy Lcom/hollowdex/Verifier;"
    )


print(
    f"[+] Verifier type_idx = "
    f"{verifier_type_idx}"
)


# ============================================================
# FIND verifyFlag METHOD ID
# ============================================================

VERIFY_NAME = "verifyFlag"

verify_method_idx = None

for i in range(method_ids_size):

    off = method_ids_off + i * 8

    class_idx = u16(data, off)

    proto_idx = u16(
        data,
        off + 2
    )

    name_idx = u32(
        data,
        off + 4
    )

    name = strings[name_idx]

    if (
        class_idx == verifier_type_idx
        and name == VERIFY_NAME
    ):

        verify_method_idx = i

        print(
            f"[+] Found verifyFlag "
            f"method_idx = {i}"
        )

        break


if verify_method_idx is None:

    raise Exception(
        "[-] Không tìm thấy verifyFlag"
    )


# ============================================================
# FIND Verifier class_def
# ============================================================

class_data_off = None

for i in range(class_defs_size):

    off = class_defs_off + i * 32

    class_idx = u32(
        data,
        off
    )

    if class_idx == verifier_type_idx:

        # class_def_item:
        #
        # 0x00 class_idx
        # 0x04 access_flags
        # 0x08 superclass_idx
        # 0x0c interfaces_off
        # 0x10 source_file_idx
        # 0x14 annotations_off
        # 0x18 class_data_off
        # 0x1c static_values_off
        #

        class_data_off = u32(
            data,
            off + 0x18
        )

        break


if class_data_off is None:

    raise Exception(
        "[-] Không tìm thấy class_data của Verifier"
    )


print(
    f"[+] class_data_off = "
    f"{hex(class_data_off)}"
)


# ============================================================
# READ class_data_item
# ============================================================

pos = class_data_off

static_fields_size, pos = read_uleb128(
    data,
    pos
)

instance_fields_size, pos = read_uleb128(
    data,
    pos
)

direct_methods_size, pos = read_uleb128(
    data,
    pos
)

virtual_methods_size, pos = read_uleb128(
    data,
    pos
)


print(
    f"[+] direct methods: "
    f"{direct_methods_size}"
)

print(
    f"[+] virtual methods: "
    f"{virtual_methods_size}"
)


# ============================================================
# SKIP STATIC FIELDS
# ============================================================

field_idx = 0

for _ in range(static_fields_size):

    diff, pos = read_uleb128(
        data,
        pos
    )

    access_flags, pos = read_uleb128(
        data,
        pos
    )

    field_idx += diff


# ============================================================
# SKIP INSTANCE FIELDS
# ============================================================

field_idx = 0

for _ in range(instance_fields_size):

    diff, pos = read_uleb128(
        data,
        pos
    )

    access_flags, pos = read_uleb128(
        data,
        pos
    )

    field_idx += diff


# ============================================================
# FIND verifyFlag IN DIRECT METHODS
# ============================================================

method_idx = 0
code_off = None
access_flags = None

for _ in range(direct_methods_size):

    diff, pos = read_uleb128(
        data,
        pos
    )

    access_flags, pos = read_uleb128(
        data,
        pos
    )

    current_code_off, pos = read_uleb128(
        data,
        pos
    )

    method_idx += diff

    if method_idx == verify_method_idx:

        code_off = current_code_off

        print(
            "[+] verifyFlag found "
            "in direct methods!"
        )

        break


# ============================================================
# FIND verifyFlag IN VIRTUAL METHODS
# ============================================================

if code_off is None:

    method_idx = 0

    for _ in range(virtual_methods_size):

        diff, pos = read_uleb128(
            data,
            pos
        )

        access_flags, pos = read_uleb128(
            data,
            pos
        )

        current_code_off, pos = read_uleb128(
            data,
            pos
        )

        method_idx += diff

        if method_idx == verify_method_idx:

            code_off = current_code_off

            print(
                "[+] verifyFlag found "
                "in virtual methods!"
            )

            break


if code_off is None:

    raise Exception(
        "[-] verifyFlag không có code_off"
    )


print(
    f"[+] code_off = {hex(code_off)}"
)

print(
    f"[+] access_flags = "
    f"{hex(access_flags)}"
)


# ============================================================
# READ DEX code_item
# ============================================================

#
# code_item structure:
#
# +0x00 registers_size
# +0x02 ins_size
# +0x04 outs_size
# +0x06 tries_size
# +0x08 debug_info_off
# +0x0c insns_size
# +0x10 instructions
#

registers_size = u16(
    data,
    code_off
)

ins_size = u16(
    data,
    code_off + 2
)

outs_size = u16(
    data,
    code_off + 4
)

tries_size = u16(
    data,
    code_off + 6
)

debug_info_off = u32(
    data,
    code_off + 8
)

insns_size = u32(
    data,
    code_off + 0x0c
)


# DEX instructions là 16-bit code units
byte_size = insns_size * 2

insns_off = code_off + 0x10


print()
print("[+] code_item       =", hex(code_off))
print("[+] registers_size  =", registers_size)
print("[+] ins_size        =", ins_size)
print("[+] outs_size       =", outs_size)
print("[+] tries_size      =", tries_size)
print("[+] insns_size      =", hex(insns_size))
print("[+] bytecode size   =", hex(byte_size))
print("[+] instructions    =", hex(insns_off))


# ============================================================
# CHECK BOUNDS
# ============================================================

if insns_off + byte_size > len(data):

    raise Exception(
        "[-] Bytecode vượt quá kích thước DEX"
    )


# ============================================================
# GET ENCRYPTED BYTECODE
# ============================================================

encrypted = data[
    insns_off:
    insns_off + byte_size
]


print()
print(
    "[+] Encrypted bytecode:"
)

print(
    encrypted.hex(" ")
)


# ============================================================
# XOR DECRYPT
# ============================================================

print()
print("[+] Decrypting...")


decrypted = bytearray(
    len(encrypted)
)


for i in range(len(encrypted)):

    key_byte = KEY[i & 0x0F]

    decrypted[i] = (
        encrypted[i]
        ^ key_byte
    )


print(
    "[+] XOR completed"
)


# ============================================================
# SHOW DECRYPTED BYTECODE
# ============================================================

print()
print(
    "[+] Decrypted bytecode:"
)

print(
    bytes(decrypted).hex(" ")
)


# ============================================================
# PATCH DEX
# ============================================================

patched = bytearray(data)

patched[
    insns_off:
    insns_off + byte_size
] = decrypted


# ============================================================
# UPDATE DEX SHA-1 SIGNATURE
# ============================================================

#
# DEX:
#
# 0x00 - 0x07  magic
# 0x08 - 0x0b  checksum
# 0x0c - 0x1f  SHA-1 signature
# 0x20 - ...    rest of DEX
#
#
# SHA-1 is calculated over:
#
# data[0x20:]
#

signature = hashlib.sha1(
    patched[0x20:]
).digest()


patched[
    0x0c:
    0x20
] = signature


print()
print(
    "[+] SHA-1 signature updated:"
)

print(
    signature.hex()
)


# ============================================================
# UPDATE DEX ADLER-32 CHECKSUM
# ============================================================

#
# Adler-32 is calculated over:
#
# data[0x0c:]
#

checksum = zlib.adler32(
    patched[0x0c:]
) & 0xffffffff


patched[
    0x08:
    0x0c
] = checksum.to_bytes(
    4,
    "little"
)


print()
print(
    "[+] Adler-32 checksum updated:"
)

print(
    f"{checksum:08x}"
)


# ============================================================
# SAVE
# ============================================================

with open(
    OUTPUT_FILE,
    "wb"
) as f:

    f.write(patched)


# ============================================================
# FINAL
# ============================================================

print()
print("=" * 60)

print(
    "[+] DONE!"
)

print(
    f"[+] Output: {OUTPUT_FILE}"
)

print(
    f"[+] Patched offset: "
    f"{hex(insns_off)}"
)

print(
    f"[+] Patched size: "
    f"{hex(byte_size)} "
    f"({byte_size} bytes)"
)

print("=" * 60)