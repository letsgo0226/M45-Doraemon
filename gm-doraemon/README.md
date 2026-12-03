# GM-DORAEMON-Ω v0.1
Offline symbolic checkpoint recovery. Run `python3 -m unittest -v` in this directory. Four local tests passed on reconstructed source. Trusted checkpoint is an external assumption, not authentication. No durable storage, network, automatic execution, deployment, consciousness or indefinite survival. Conceptual links to ST44/ST45, PRST-001, DARC-Net and GM-LIFE; adapters not implemented. Independent human review required.

## v0.2: bounded local checkpoint recovery

Run from this directory on a POSIX system: `python3 -B -m unittest -v`.
Only call the library explicitly. The demonstration uses synthetic state:

```python
from continuity import save, inspect, repair
from verify_v02 import verify

roots = ["./backup-a", "./backup-b"]  # create these trusted directories first
state = {"P": "symbolic-v2", "M": ["example"], "I": "test", "H": []}
pin = save(roots, state)["pin"]       # store the pin separately in trusted history
report = inspect(roots, [pin])       # approved digests, newest first
assert report["status"] == "recovered"
assert verify(pin, report["certificate"]) == state
# repair(roots, pin)                 # optional explicit write, for this one digest
```

The tuple is serialized as canonical ASCII JSON before Gödel encoding.
The P field is an identifier, never executed. Save creates digest-addressed
copies using same-directory atomic replacement and file/directory fsync.
This is **per-file** atomicity, not a transactional commit over directories.
A crashed or failed save can leave temporary or partial copies; they do not
become trusted pins. Temporary files are ignored and can be removed manually
after all writers stop. Preserve earlier pins externally to allow rollback.
An operator must manage retention and erase all copies and pins when deleting;
the prototype does not enforce a global disk quota or promise secure erasure.

Inspect is read-only, with at most 5 directories × 16 approved versions and
16 KiB per input file. It checks each replica of a version, returns the newest
readable approved version, and reports missing, damaged or unavailable replicas.
A rollback returns data only; it does not rewrite history or promote a version.
Repair uses surviving matching bytes for one explicit version, rechecks replicas
once and reports incomplete or unrecoverable, without inventing memory.
Every entry point supports `stop=True` before any file access. There is no
background job, retry loop, remote migration, account access or auto-execution.
The Quine prints a fixed program to stdout only; it does not copy a running system.

The verifier reimplements decoding and canonicalization without importing the
writer. Its evidence is integrity of the bytes against a separately trusted pin,
not authorship, availability, integrity of the operator's history, or authority.
The receipt contains the full encoded checkpoint: treat it as sensitive data,
not an anonymized proof. Tests use synthetic data. Assume trusted directories
with no concurrent unauthorized mutation and local filesystems that honor fsync.
Replicas in separate local directories are not necessarily independent failure
domains; crash-injection is not a real power-loss or cross-host test.

ST44/ST45, PRST-001, DARC-Net, GM-LIFE-Ω, GM-Ω and Schumann-machine links
remain conceptual. Live adapters, authorized cross-node migration, high-order
repair-policy optimization and human independent review are not implemented.
UDCC remains unknown; no finite test proves unbounded survival or identity.
