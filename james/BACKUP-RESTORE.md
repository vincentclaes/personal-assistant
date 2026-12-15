# James backup and restore

The private backup is stored locally in `james/private/backups/`. Git ignores
this directory. A Git clone does **not** contain the backup or its key.

Keep a second protected copy of both before replacing or losing this laptop:

- Archive and verification manifest: directory named in `james/private/backups/LATEST`.
- Key: `/Users/vincent/.config/james-backups/<backup timestamp>.key`.

The archive uses AES-256-GCM. It contains credentials, messages, memories,
sessions, browser profiles, home directories and host configuration.
Never commit the archive's decrypted contents or the key.

## Verify and decrypt

From the repository root, with Python 3 and `cryptography` installed:

```sh
backup="james/private/backups/$(cat james/private/backups/LATEST)"
python3 - "$backup" <<'PY'
import hashlib, json, pathlib, sys
p = pathlib.Path(sys.argv[1])
m = json.loads((p / 'manifest.json').read_text())
with (p / m['archive']).open('rb') as f:
    assert hashlib.file_digest(f, 'sha256').hexdigest() == m['sha256']
print('Archive checksum matches')
PY
umask 077
python3 james/host/decrypt-backup.py \
  "$backup/state.tar.gz.enc" \
  "/Users/vincent/.config/james-backups/$(basename "$backup").key" \
  "$backup/state.tar.gz"
```

Decryption fails if the key is wrong or the archive was changed. The output
must be a new file. Delete the decrypted archive after use.

## Restore on a replacement host

1. Follow [the rebuild prerequisites](README.md#host-recovery-and-private-state).
   Reinstall the OS, Node, OpenClaw and Chromium; their binaries are not in this
   state backup. Use the versions recorded in the retirement inventory.
2. Keep OpenClaw stopped and automatic startup disabled while restoring. Check
   that no other host is polling Telegram with these credentials.
3. Decrypt and inspect the archive in a protected staging directory. Restore
   `/home/openclaw` with its original ownership, permissions and extended
   attributes. Review `/etc` before copying individual service, credential,
   sudo and network files. Do not overwrite a new host's entire `/etc` or SSH
   host keys. `/home/ubuntu` and `/root` are included for recovery reference.
4. Validate configuration as `openclaw`, then start only the intended service.
   Verify Telegram connectivity and a fresh isolated model reply separately.

The backup verification checks authenticated decryption, a complete archive
read, extraction of regular files, required state, JSON configuration and
SQLite integrity. It does not prove a complete replacement host boots or
delivers Telegram messages.
