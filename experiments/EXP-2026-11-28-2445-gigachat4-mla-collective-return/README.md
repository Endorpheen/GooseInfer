# EXP-2026-11-28-2445 — Restore CUDA collective results in GigaChat4 MLA

The CUDA wrapper generator introduced in EXP-2406 emits a warp ballot
and a block popcount that write a local result. It omitted the return
from both nonvoid wrappers. This discarded the ballot result in
the generated device code. The GigaChat4 image build now treats a
missing return as a compilation error.

On a 4096-row MLA batch with 8192 cache cells, the host received 261
selected keys for every row and fell back to the ordinary MMA tile.
On independent synthetic masks, the current compactor returned 259
keys per row. Top-K and scatter produced the correct 2048-key masks.
The archived and corrected compactors both returned exactly 2048 keys
per row in ascending order on that fixture. The failing PTX did not
connect the ballot output to its two population counts. Corrected
machine code preserves that data flow. The runtime launcher and
Goose kernel source remain identical.

## Warm RTX 4070 inference

This comparison uses the EXP-2444 32K/512 request and model profile.
Only the embedded MLA image changed. GigaChat4 DSA certification was
disabled for this comparison. Each binary completed a full warm-up
and ran the measured request with zero prefix reuse.

| Run | Prefill tok/s | Decode tok/s | Client s | Process VRAM MiB | Board VRAM MiB | Peak RSS KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EXP-2444 control | 194.89 | 11.80 | 211.539 | 8372 | 10046 | 24352104 |
| Corrected collective | 324.37 | 11.68 | 144.850 | 8372 | 10051 | 24366556 |

Prefill improves 66.44% and decode changes by -0.99%. Both candidate
runs match the archived Goose EXP-2209 on all 512 IDs, text and stop
type. Zero disk reads, process swap and system swap-out growth were
recorded during the measurement. The archived Goose performance
thresholds and parity with llama.cpp remain open.

| Artifact | SHA-256 |
| --- | --- |
| Corrected executable | `ccbf5ad44308119d0eb4b5ee115e84e10e43623ffab1f40b1b2f6ec718749917` |
| Corrected MLA cubin | `7da4af3470e8775c55e5ab6a98ac548b53eb5bd61ac9f3683701d6beb75124c1` |
| Frozen request | `864c3de5ba72e7528c9732339eb5e226b0ad2660d22b25d35e9e0bc1be956d5f` |
| Measured response | `9169792e77c53ef1b5ad641e3a46703f72338fea380f846bad43b885c22fc77d` |
