"""Independent verifier. No imports from the writer/recovery implementation."""
import hashlib
import json
import re

LIMIT = 16384


def verify(expected, certificate):
    """Return the pinned P,M,I,H state or raise ValueError; no proof of availability."""
    if (type(expected) is not str or not re.fullmatch("[0-9a-f]{64}", expected)
            or type(certificate) is not dict or set(certificate) != {"pin", "godel"}
            or certificate["pin"] != expected):
        raise ValueError("pin")
    code = certificate["godel"]
    if (type(code) is not str or len(code) > 2 * LIMIT + LIMIT // 500 + 4
            or not re.fullmatch("0x[1-9a-f][0-9a-f]*", code)):
        raise ValueError("encoding")
    n = int(code, 16)
    data = bytearray()
    while n > 1:
        n, digit = divmod(n - 1, 257)
        if digit == 256 or len(data) == LIMIT:
            raise ValueError("encoding")
        data.append(digit)
    if n != 1:
        raise ValueError("encoding")
    raw = bytes(reversed(data))
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("checkpoint hash")
    try:
        obj = json.loads(raw)
        canonical = json.dumps(obj, sort_keys=True, ensure_ascii=True,
                               separators=(",", ":"), allow_nan=False).encode("ascii")
    except (ValueError, RecursionError) as exc:
        raise ValueError("state") from exc
    if (canonical != raw or type(obj) is not dict or set(obj) != {"P", "M", "I", "H"}
            or type(obj["P"]) is not str or type(obj["I"]) is not str
            or type(obj["M"]) not in (dict, list) or type(obj["H"]) is not list):
        raise ValueError("state")
    return obj
