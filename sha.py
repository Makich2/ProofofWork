import hashlib


def sha256(s):
    sa = s.encode("utf-8")
    sha256_hash = hashlib.sha256(sa)
    return sha256_hash.hexdigest()


print(sha256(input()))
