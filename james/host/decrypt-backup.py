#!/usr/bin/env python3
"""Decrypt a James backup into a new private file. Requires cryptography."""

import argparse
import os
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


MAGIC = b"JAMESBK1\n"
HEADER_SIZE = len(MAGIC) + 12


def decrypt(archive: Path, key_path: Path, output: Path) -> None:
    key = key_path.read_bytes()
    if len(key) != 32:
        raise ValueError("The backup key must contain exactly 32 bytes")
    with archive.open("rb") as source:
        if source.read(len(MAGIC)) != MAGIC:
            raise ValueError("Unknown backup format")
        nonce = source.read(12)
        size = source.seek(0, os.SEEK_END)
        if size < HEADER_SIZE + 16:
            raise ValueError("Truncated backup")
        source.seek(-16, os.SEEK_END)
        decryptor = Cipher(
            algorithms.AES(key), modes.GCM(nonce, source.read(16))
        ).decryptor()
        decryptor.authenticate_additional_data(MAGIC)
        source.seek(HEADER_SIZE)
        remaining = size - HEADER_SIZE - 16
        fd = os.open(output, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        try:
            with os.fdopen(fd, "wb") as destination:
                while remaining:
                    chunk = source.read(min(1024 * 1024, remaining))
                    if not chunk:
                        raise ValueError("Truncated backup")
                    remaining -= len(chunk)
                    destination.write(decryptor.update(chunk))
                destination.write(decryptor.finalize())
        except BaseException:
            output.unlink()
            raise


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("key", type=Path)
    parser.add_argument("output", type=Path, help="New file; must not already exist")
    args = parser.parse_args()
    decrypt(args.archive, args.key, args.output)
    print("Backup authenticated and decrypted. Keep the output private.")
