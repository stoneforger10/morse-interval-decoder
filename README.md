# MorseIntervalDecoder

Index a recording by its decoded transcript when its pulse timing supports exactly one reading. Recordings with several valid readings stay available by digest, with every candidate and its compatible dot durations.

`record(coordinate, digest)` accepts a commit-pinned GitHub WAV path in `owner/repo/commit/file.wav` form and its lowercase SHA-256. The leader and validators independently download the complete recording, verify its digest, and measure its key-down and key-up durations. Exact GenLayer consensus compares every measured duration and transcript candidate. The accepted result determines insertion into the transcript index. Repeating a digest returns its original observation without duplicating the index entry.

- `get_recording(digest)` retrieves a result, or an empty object for an unknown digest.
- `find(transcript, start, limit)` lists digests for that exact transcript in insertion order. Page sizes run from 1 to 32.

The decoder supports A–Z and 0–9 from the international Morse alphabet. It accepts clean, fixed-rate recordings in 8 kHz mono PCM-16 WAV with a canonical 44-byte header and 5 ms-aligned samples, up to 10 seconds. A frame is active if at least 8 of 40 samples have absolute magnitude of at least 1024. It checks every nominal dot duration from 40 to 200 ms in 5 ms increments and applies a 20% duration tolerance to the nominal mark and gap lengths. The returned runs omit leading and trailing silence. The index records acoustic interpretations under these rules. [ITU-R M.1677](https://www.itu.int/rec/R-REC-M.1677-1-200910-I/) · [GenLayer non-determinism](https://docs.genlayer.com/developers/intelligent-contracts/features/non-determinism)

The synthetic `a-seven.wav` resolves to `A 7`. The 120 ms tone in `single-pulse.wav` can be `E` or `T` at different speeds, so the index admits neither reading for that recording.

```sh
node scripts/fixtures.mjs
python -m pip install -r requirements-dev.txt
genvm-lint check contracts/MorseIntervalDecoder.py
python -m pytest tests -q
```

[StudioNet contract](https://explorer-studio.genlayer.com/address/0x34a92BA0F0d305A774E22c544A51a22004a38144) · [Live verification](LIVE_PROOFS.md) · [Submission](SUBMISSION.md)
