"""Bounded, manually invoked checkpoint operations; no background or network I/O."""
import hashlib
from itertools import islice
import json
import os
from pathlib import Path
import re
import stat
import tempfile

from core import encode

MAX_BYTES = 16_384
MAX_VERSIONS = 16
MAX_ROOTS = 5


def canonical(state):
    if type(state) is not dict or set(state) != {"P", "M", "I", "H"}:
        raise ValueError("expected P, M, I, H")
    if (type(state["P"]) is not str or type(state["I"]) is not str
            or type(state["M"]) not in (list, dict) or type(state["H"]) is not list):
        raise ValueError("invalid state fields")
    raw = json.dumps(state, ensure_ascii=True, sort_keys=True,
                     separators=(",", ":"), allow_nan=False).encode("ascii")
    if len(raw) > MAX_BYTES:
        raise ValueError("checkpoint too large")
    return raw


def _digest(raw):
    return hashlib.sha256(raw).hexdigest()


def _validate_digest(s):
    if type(s) is not str or not re.fullmatch(r"[a-f0-9]{64}", s):
        raise ValueError("expected lowercase SHA-256 pin")


def _roots(roots):
    roots = tuple(islice(roots, MAX_ROOTS + 1))
    if not 2 <= len(roots) <= MAX_ROOTS:
        raise ValueError("supply two to five backup directories")
    paths = tuple(Path(r).resolve(strict=False) for r in roots)
    if len(set(paths)) != len(paths):
        raise ValueError("duplicate backup directories")
    if any(p in q.parents for p in paths for q in paths):
        raise ValueError("nested backup directories")
    return paths


def _filename(root, pin):
    return root / (pin + ".json")


def _atomic(path, raw):
    # Caller owns these existing directories; do not create or scan them.
    fd, temporary = tempfile.mkstemp(prefix=".gm-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(raw)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass


def _read(root, pin):
    try:
        fd = os.open(_filename(root, pin), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as f:
            if not stat.S_ISREG(os.fstat(f.fileno()).st_mode):
                return "unavailable", None
            raw = f.read(MAX_BYTES + 1)
    except FileNotFoundError:
        return "missing", None
    except OSError:
        return "unavailable", None
    if len(raw) > MAX_BYTES or _digest(raw) != pin:
        return "damaged", None
    try:
        state = json.loads(raw)
        if canonical(state) != raw:
            return "damaged", None
    except (ValueError, TypeError, RecursionError):
        return "damaged", None
    return "valid", raw


def save(roots, state, *, stop=False):
    """Return a pin only after all writes succeed. Keep it outside this store."""
    if stop:
        return {"status": "stopped"}
    roots, raw = _roots(roots), canonical(state)
    if canonical(json.loads(raw)) != raw:
        raise ValueError("state not round-trip canonical")
    pin = _digest(raw)
    for root in roots:
        _atomic(_filename(root, pin), raw)
    return {"status": "saved", "pin": pin}


def inspect(roots, pins, *, stop=False):
    """Read-only search of externally ordered and approved pins, newest first."""
    if stop:
        return {"status": "stopped"}
    roots, pins = _roots(roots), tuple(islice(pins, MAX_VERSIONS + 1))
    if not 1 <= len(pins) <= MAX_VERSIONS:
        raise ValueError("supply one to sixteen approved pins")
    for pin in pins:
        _validate_digest(pin)
    if len(set(pins)) != len(pins):
        raise ValueError("duplicate pins")
    gaps = []
    for index, pin in enumerate(pins):
        row = [_read(root, pin) for root in roots]
        gaps.append([flag for flag, _ in row])
        for slot, (_, raw) in enumerate(row):
            if raw is not None:
                return {"status": "recovered" if index == 0 else "rolled_back",
                        "index": index, "slot": slot, "gaps": gaps,
                        "certificate": {"pin": pin, "godel": hex(encode(raw))}}
    return {"status": "unrecoverable", "gaps": gaps}


def repair(roots, pin, *, stop=False):
    """Manually repair one pinned version from a verified copy, never invent data."""
    if stop:
        return {"status": "stopped"}
    roots = _roots(roots)
    _validate_digest(pin)
    before = [_read(root, pin) for root in roots]
    source = next((raw for _, raw in before if raw is not None), None)
    if source is None:
        return {"status": "unrecoverable", "gaps": [flag for flag, _ in before]}
    for root, (flag, _) in zip(roots, before):
        if flag in ("missing", "damaged"):
            try:
                _atomic(_filename(root, pin), source)
            except OSError:
                continue
    # Reclassify evidence after repairing; no retry loop.
    remaining = [_read(root, pin)[0] for root in roots]
    return {"status": "repaired" if all(x == "valid" for x in remaining)
            else "incomplete", "before": [flag for flag, _ in before],
            "gaps": remaining}
