# StudioNet verification

All three transactions reached `FINALIZED` with `SUCCESS` and `MAJORITY_AGREE`. Each receipt records validator execution. The deployed source matched commit `ebc718dc909f983817e593cd5fd80fa9f1b63c3e`.

- [Contract](https://explorer-studio.genlayer.com/address/0x34a92BA0F0d305A774E22c544A51a22004a38144)
- [Deployment receipt](https://explorer-studio.genlayer.com/transactions/0x286d35fb079ba2a00d40e1854adaa0706a0fb547a7a5a0a2bc9a3626df704452)
- `a-seven.wav` yielded `UNIQUE`. The index lists its digest under `A 7`. [Pinned recording](https://github.com/stoneforger10/morse-interval-decoder/blob/ebc718dc909f983817e593cd5fd80fa9f1b63c3e/fixtures/a-seven.wav) · [Receipt](https://explorer-studio.genlayer.com/transactions/0x254629470dc1d2a93f0f678850f85a487eb56ae69cb611fde08d765b7b9ab90e)
- `single-pulse.wav` yielded `AMBIGUOUS`. The observation holds `E` at dot durations of 100–150 ms and `T` at 40–50 ms, on the 5 ms grid. Both transcript entries are empty. [Pinned recording](https://github.com/stoneforger10/morse-interval-decoder/blob/ebc718dc909f983817e593cd5fd80fa9f1b63c3e/fixtures/single-pulse.wav) · [Receipt](https://explorer-studio.genlayer.com/transactions/0x0db813f2fb0685e1d982cb4efa6c9d98b30e550a50115a4847b909dc28c73b8c)

`PROOFS.json` records the receipts, timing measurements, candidate readings, and index lookups. `node scripts/live.mjs --verify-only` checks them against StudioNet using read-only RPC calls. [Machine-readable results](PROOFS.json)

GenVM lint, schema validation, and five direct tests passed. The direct tests adapt the SDK sandbox result envelope to the local harness and check that the validator rejects substituted audio. This release supersedes the first StudioNet deployment after correcting the error returned for altered or invalid recordings.
