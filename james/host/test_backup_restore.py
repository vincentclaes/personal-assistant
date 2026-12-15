import importlib.util
import tempfile
import unittest
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


spec = importlib.util.spec_from_file_location(
    "decrypt_backup", Path(__file__).with_name("decrypt-backup.py")
)
backup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(backup)


class BackupRestoreTest(unittest.TestCase):
    def test_round_trip_permissions_overwrite_and_authentication(self):
        with tempfile.TemporaryDirectory() as directory:
            directory = Path(directory)
            key = directory / "key"
            key.write_bytes(bytes(range(32)))
            nonce = bytes(range(12))
            encryptor = Cipher(
                algorithms.AES(key.read_bytes()), modes.GCM(nonce)
            ).encryptor()
            encryptor.authenticate_additional_data(backup.MAGIC)
            plaintext = b"Private restore fixture"
            ciphertext = encryptor.update(plaintext) + encryptor.finalize()
            archive = directory / "archive"
            archive.write_bytes(backup.MAGIC + nonce + ciphertext + encryptor.tag)
            output = directory / "output"

            backup.decrypt(archive, key, output)
            self.assertEqual(output.read_bytes(), plaintext)
            self.assertEqual(output.stat().st_mode & 0o777, 0o600)
            with self.assertRaises(FileExistsError):
                backup.decrypt(archive, key, output)
            self.assertEqual(output.read_bytes(), plaintext)

            output.unlink()
            damaged = bytearray(archive.read_bytes())
            damaged[-1] ^= 1
            archive.write_bytes(damaged)
            with self.assertRaises(InvalidTag):
                backup.decrypt(archive, key, output)
            self.assertFalse(output.exists())
