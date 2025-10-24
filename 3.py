import hashlib


def to_hex_and_bits(data, bits_length):
    hex_str = format(data, f'0{bits_length // 4}x')
    bit_str = format(data, f'0{bits_length}b')
    return hex_str, bit_str


s = input("Введите строку: ")

crc_value = 0xFFFFFFFF
poly = 0x04C11DB7
for byte in s.encode("utf-8"):
    crc_value ^= (byte << 24)
    for i in range(8):
        if crc_value & 0x80000000:
            crc_value = ((crc_value << 1) & 0xFFFFFFFF) ^ poly
        else:
            crc_value = (crc_value << 1) & 0xFFFFFFFF
crc_value ^= 0xFFFFFFFF

crc_hex, crc_bits = to_hex_and_bits(crc_value, 32)
print(f"CRC32 (hex):    {crc_hex}")
print(f"CRC32 (биты):   {crc_bits}")

# SHA256
sha_hash = hashlib.sha256(s.encode("utf-8")).digest()
sha_int = int.from_bytes(sha_hash, 'big')
sha_hex, sha_bits = to_hex_and_bits(sha_int, 256)
print(f"SHA256 (hex):   {sha_hex}")
print(f"SHA256 (биты):  {sha_bits}")

if s:
    smena = list(s)
    smena[0] = chr(ord(smena[0]) + 1)
    s_changed = "".join(smena)

    print(f"\nИзмененная строка: '{s_changed}'")

    crc_changed = 0xFFFFFFFF
    for byte in s_changed.encode("utf-8"):
        crc_changed ^= (byte << 24)
        for i in range(8):
            if crc_changed & 0x80000000:
                crc_changed = ((crc_changed << 1) & 0xFFFFFFFF) ^ poly
            else:
                crc_changed = (crc_changed << 1) & 0xFFFFFFFF
    crc_changed ^= 0xFFFFFFFF

    crc_hex_changed, crc_bits_changed = to_hex_and_bits(crc_changed, 32)
    print(f"CRC32 (hex):    {crc_hex_changed}")
    print(f"CRC32 (биты):   {crc_bits_changed}")

    # SHA256 для измененной строки
    sha_hash_changed = hashlib.sha256(s_changed.encode("utf-8")).digest()
    sha_int_changed = int.from_bytes(sha_hash_changed, 'big')
    sha_hex_changed, sha_bits_changed = to_hex_and_bits(sha_int_changed, 256)
    print(f"SHA256 (hex):   {sha_hex_changed}")
    print(f"SHA256 (биты):  {sha_bits_changed}")

    # Сравнение битов
    matching_crc = sum(1 for a, b in zip(crc_bits, crc_bits_changed) if a == b)
    matching_sha = sum(1 for a, b in zip(sha_bits, sha_bits_changed) if a == b)

    print(f"CRC32:  {matching_crc}/32")
    print(f"SHA256: {matching_sha}/256")
