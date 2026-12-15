# Shared simulator and baseline tests

These 27 regression tests and their input helpers were written by Jungbin Oh
for the integrated Team B2 project. The simulator they check was implemented by
Taehyung Kim. They are included for complete-project verification, not claimed
as Juhee Lee's individual tests.

The original files and comments are preserved without modification. Their
revision and SHA-256 hashes are recorded in
[`team_sources.lock.json`](../team_sources.lock.json).

Run from the repository root:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Juhee Lee's separate 15 Part C tests are in
[`experiment/test_c.py`](../experiment/test_c.py).
