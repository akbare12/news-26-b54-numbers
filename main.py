#!/usr/bin/env python3
"""Entry program for news-image-20261126 (b54, layout V52).

The image is rendered at build time by gen.py (Pillow) and shipped in
this repository as entry.png. This program is standard-library only:
it copies entry.png into MAKEFUN_OUTPUT_DIR, byte for byte, twice
identically. It never touches the network and never reads anything
outside the repository directory it runs from.
"""
import hashlib
import os
import shutil
import sys


def repo_dir():
    """Directory holding this program file, i.e. the repo root."""
    return os.path.dirname(os.path.abspath(__file__))


def output_path():
    """Destination file inside the grader-provided output directory."""
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    return os.path.join(outdir, "entry.png")


def copy_entry():
    """Copy entry.png to the output dir and return (bytes, sha256)."""
    src = os.path.join(repo_dir(), "entry.png")
    dst = output_path()
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
    with open(dst, "rb") as fh:
        data = fh.read()
    return len(data), hashlib.sha256(data).hexdigest()


def check_entry():
    """Refuse to run when the shipped image breaks the bounty limits."""
    src = os.path.join(repo_dir(), "entry.png")
    if not os.path.isfile(src):
        print("missing entry.png next to main.py", file=sys.stderr)
        return False
    size = os.path.getsize(src)
    if size > 1048576:
        print("entry.png over 1 MiB: %d bytes" % size, file=sys.stderr)
        return False
    with open(src, "rb") as fh:
        head = fh.read(8)
    if not head.startswith(b"\x89PNG\r\n\x1a\n"):
        print("entry.png is not a PNG", file=sys.stderr)
        return False
    return True


def verify_copy():
    """Re-read source and destination; both digests must match."""
    src = os.path.join(repo_dir(), "entry.png")
    dst = output_path()
    digests = []
    for path in (src, dst):
        with open(path, "rb") as fh:
            digests.append(hashlib.sha256(fh.read()).hexdigest())
    if digests[0] != digests[1]:
        print("copy mismatch: %s != %s" % (digests[0], digests[1]),
              file=sys.stderr)
        return False
    return True


def main():
    if not check_entry():
        return 1
    size, digest = copy_entry()
    if not verify_copy():
        return 1
    print("wrote %s (%d bytes, sha256 %s)" % (output_path(), size, digest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
