# Testing Replay Backup Check

Try two small local folders first. Copy a disposable video into both, then remove it from the backup folder and run the check again. Expect `verified` when both copies match and `missing` when the backup copy is absent. Never use your only copy for a test.

```sh
python3 replay_check.py ./originals ./backups
python3 -m unittest -v
```

To report a problem, include your operating system, Python version, the command with generic folder names, and the expected and actual statuses. A minimal example with synthetic files is enough. Please do not share recordings, personal folder paths, or full archive reports.
