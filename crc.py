import hashlib


def crc32(s):
    sa = s.encode("utf-8")
    crc = 0xFFFFFFFF
    poly = 0x04C11DB7
    for byte in sa:
        crc ^= (byte << 24)
        for i in range(8):
            if crc & 0x80000000:
                crc = ((crc << 1) & 0xFFFFFFFF) ^ poly
            else:
                crc = (crc << 1) & 0xFFFFFFFF
    crc ^= 0xFFFFFFFF
    return hex(crc)


s = input()
print(crc32(s))


