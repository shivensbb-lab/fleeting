# Recordings

- `test_run.mp4` (24 s, 1086×864): a screen recording of the one-command sandbox test, `bash mara/tools/test_all.sh`,
  running in a terminal at its real speed and ending in `ALL CHECKS PASSED`. It shows the **sandbox test** (Python
  tests, test-vector freshness, C++/Python parity, Unreal files compiled against the stub engine), **not the game
  running in Unreal**. `test_run.log` is the same output as text.
- Re-record any time: `python3 mara/tools/record_test_run.py` (needs ffmpeg and Pillow). The commit it tested is in
  the video's title bar.
