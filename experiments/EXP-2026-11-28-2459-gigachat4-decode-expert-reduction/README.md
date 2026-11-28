# EXP-2026-11-28-2459 — Fuse GigaChat4 decode expert reduction

Reuse the existing weighted-expert reduction for single-token GigaChat4
execution. One GPU operation replaces the broadcast multiplication
and seven separate additions. It starts from the first product and
adds the remaining products in the original order. The compiled
kernel uses separate FP32 multiply and add instructions. Multi-token
dispatch uses the existing size threshold. Set
`GOOSE_GIGACHAT4_DECODE_WEIGHTED=0` to disable the single-token path.

## Warm RTX 4070 inference

GigaChat4 Q4_K_M with both exact MMQ tiles, original EXP-2457 input
and placement, batch/ubatch 4096/4096. Each score followed a complete
warm-up and evaluated all input IDs without prefix reuse. Only the
GigaChat4 graph archive changed in the candidate. The full benchmark
used explicit enablement. The default-on executable was compiled
without repeating the long score.

| Workload | Run | Prefill tok/s | Decode tok/s | Client s | Peak process VRAM MiB |
| --- | --- | ---: | ---: | ---: | ---: |
| 8192/64 | EXP-2457 | 529.23 | 15.32 | 19.682 | 7716 |
| 8192/64 | Weighted reduction | 527.23 | 15.74 | 19.628 | 7716 |
| 32768/512 | EXP-2457 | 430.51 | 11.92 | 119.081 | 8426 |
| 32768/512 | Weighted reduction | 428.48 | 12.11 | 118.752 | 8426 |

Long decode improved 1.63% and observed prefill decreased 0.47%.
The short response matched all 64 IDs, text and stop type. The
long candidate matched all 512 IDs, text and stop type of the
archived Goose control. Long peak RSS fell from 24416808 to
24301408 KiB. Board VRAM peaked at 10112 MiB versus 10111 MiB.
The scored requests recorded no additional disk reads, process
swap or system swap-out.

| Artifact | SHA-256 |
| --- | --- |
| Comparison executable | `67c915aebf600f7371ed8ea201864c860dfbc64a1a1cb1f0d21b5c77d5428c59` |
| Default-on executable | `fdf0c44ce2a861981938436676e17b9e3f60d11e2ac196dbb8158a5952b2024f` |
| Frozen 32K/512 request | `864c3de5ba72e7528c9732339eb5e226b0ad2660d22b25d35e9e0bc1be956d5f` |
| Measured response | `e15c6cb98fae535098d020233137aa71db52078acdc523bd749233486958bd21` |
