# Replay Backup Check

Command-line tool for checking whether local copies of game recordings match their originals. Requires Python 3.9+ and no extra packages.

```sh
python3 replay_check.py "/path/to/originals" "/path/to/backups"
python3 replay_check.py "/path/to/originals" "/path/to/backups" --json
python3 -m unittest -v
```

Keeps paths relative to each root, checks sizes and SHA-256, and flags missing, empty or changed files. Extra backups are reported but don't fail verification. Exit codes: 0 for all originals matched, 1 for discrepancies, 2 when verification cannot run (including an empty source).

Read-only: no account sign-in, upload, copy, delete or rename. Symlinks are ignored. Use local folders or fully downloaded copies in a sync folder. This does not verify cloud sync or video playback, and won't match renamed files. Compare files after transfers have finished. Hashing reads the full contents of each matching pair, so large archives take time.

## What to do with the report

Keep the originals until the report shows all expected files as verified.
A checksum mismatch means the two files differ, even when their sizes match.
An extra file is left alone. Keep JSON reports private if filenames are sensitive.

Run the unit tests with `python3 -m unittest -v`. When reporting a problem,
include the Python version and a minimal example with non-sensitive filenames
and synthetic data. Please do not attach private recordings.
