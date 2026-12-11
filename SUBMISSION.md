# MorseIntervalDecoder — An Audio Evidence Index

**Contribution type**

Builder → Intelligent Contracts

MorseIntervalDecoder indexes recordings by the message they encode. A publisher submits a commit-pinned WAV path and its SHA-256. Every validator independently downloads the recording, verifies its bytes, measures signal and gap durations, and computes all messages that fit the supported timing model. Exact consensus covers the full timing trace and every candidate reading.

Only a uniquely decoded recording enters the transcript index. Ambiguous recordings retain all candidates and their compatible speeds in a digest-addressed observation. The index is permissionless and deduplicates identical audio bytes.

One synthetic recording has a unique reading of `A 7`. A second contains a single 120 ms tone. It can be a dot at a slower speed or a dash at a faster speed, yielding both `E` and `T`. That recording stays out of both transcript entries. The detector supports clean, 8 kHz mono PCM-16 recordings, the A–Z and 0–9 alphabet, and a documented range of dot durations.

StudioNet finalized the deployment and both recording transactions. The deployed source matched GitHub. Contract reads confirmed that `A 7` had one indexed recording, while `E` and `T` had zero.

[GitHub repository](https://github.com/stoneforger10/morse-interval-decoder) · [StudioNet contract](https://explorer-studio.genlayer.com/address/0x34a92BA0F0d305A774E22c544A51a22004a38144) · [Live verification](LIVE_PROOFS.md)
