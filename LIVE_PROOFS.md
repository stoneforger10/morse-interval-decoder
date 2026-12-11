# StudioNet verification

All three transactions reached `FINALIZED` with `SUCCESS` and `MAJORITY_AGREE`. Each receipt records three agreeing votes and validator execution. The deployed source matched commit `9718a7b0038444efecc9e1d6aff444a26713c440`.

- [Contract](https://explorer-studio.genlayer.com/address/0x9957204445f4AC208A2E9FBCeEDEAF92a34daBC0)
- [Deployment receipt](https://explorer-studio.genlayer.com/transactions/0x2c9a3b20d6e0f5fd551093cb11ca1fad752efc0a761f4c2c656c0c1c91abb25e)
- `a-seven.wav` yielded `UNIQUE`. The index lists its digest under `A 7`. [Pinned recording](https://github.com/stoneforger10/morse-interval-decoder/blob/9718a7b0038444efecc9e1d6aff444a26713c440/fixtures/a-seven.wav) · [Receipt](https://explorer-studio.genlayer.com/transactions/0x86fd1fb3cbaaa170f0c9b2ccc488ebfdaa1c1bf495abc58e88332ba198cf5980)
- `single-pulse.wav` yielded `AMBIGUOUS`. The observation holds `E` at dot durations of 100–150 ms and `T` at 40–50 ms, on the 5 ms grid. Both transcript entries are empty. [Pinned recording](https://github.com/stoneforger10/morse-interval-decoder/blob/9718a7b0038444efecc9e1d6aff444a26713c440/fixtures/single-pulse.wav) · [Receipt](https://explorer-studio.genlayer.com/transactions/0xc8ccaf0dc3cedc3c9346a65396ef3fe5e3969c6079186f2bb7fc7c1a2ea51c4e)

`PROOFS.json` records the receipts, timing measurements, candidate readings, and index lookups. `node scripts/live.mjs --verify-only` checks them against StudioNet using read-only RPC calls. [Machine-readable results](PROOFS.json)

GenVM linter 0.11.0 validated the contract schema and reported `E025` and `E026` on the inline consensus callback and subsequent storage writes. StudioNet executed the callback and index writes in separate execution contexts, with the observed state shown above.
