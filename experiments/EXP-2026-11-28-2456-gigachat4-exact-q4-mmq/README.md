# EXP-2026-11-28-2456 — Tile GigaChat4 Q4_K with control accumulation

EXP-2454 used the Q4_K and Q6_K reference tiles together and measured
531.33 prefill tok/s at 8192/64. It first differed from the control at
token 59. In separate diagnostic requests either reference kernel was
sufficient to change that token. The control's top two logits were
separated by 0.00656. The competing IDs were 8393 and 1153. Restoring
control activation packing while keeping both reference tiles did
not restore token parity.

With the same packed Q8 operands on RTX 4070, the reference Q4_K
and Q6_K matrix kernels still produced different FP32 results.
The Q4_K reference uses fused multiply-add where the control rounds
the products separately. Q6_K combines two integer groups before
floating scaling and changes the accumulation order. The launch
settings that change the greedy result are established. This test
does not attribute the full logit shift to one intermediate tensor.

The new dense Q4_K entry keeps the 128-by-256 shared-memory tile and
uses the control pack and ordered nonfused FP32 accumulation.
Its scope is planned GigaChat4 prefill on SM89 with eligible dense
Q4_K windows. Other operations use their existing dispatch. Set
`GOOSE_GIGA_MMQ_Q4_DENSE_EXACT=0` to disable it.

## Component check

The registered entry compared bit for bit with the generic kernel
on synthetic matrices with 2560 inputs and 2560 output rows. For
256 and 4096 columns, respectively, it matched all 655360 and
10485760 FP32 values. On the 4096-column shape CUDA event medians
were 4.708 ms for the generic kernel and 1.180 ms for the exact tile.

## Warm RTX 4070 inference

GigaChat4 Q4_K_M, context 36864, batch/ubatch 4096/4096, 8/16 threads,
4093 MiB expert cache, certified DSA and the frozen requests from
EXP-2444 and EXP-2449. Every measured request had a separate full
warm-up and zero reused prompt tokens. Candidate speed was measured
with the tile enabled explicitly. The default-on SM89 build was
compiled without a second performance run.

| Workload | Run | Prefill tok/s | Decode tok/s | Client s | Peak process VRAM MiB |
| --- | --- | ---: | ---: | ---: | ---: |
| 8192/64 | Control | 470.29 | 15.43 | 21.588 | 7716 |
| 8192/64 | Exact Q4_K tile | 516.59 | 15.37 | 20.039 | 7716 |
| 32768/512 | EXP-2449 control | 391.67 | 11.93 | 126.530 | 8426 |
| 32768/512 | Exact Q4_K tile | 421.23 | 11.97 | 120.594 | 8426 |

The 32768/512 candidate improved prefill by 7.55% and observed
decode by 0.30%. Its warm and measured requests match all 512 IDs,
text and stop type from the archived Goose reference. The shorter
candidate matched all 64 IDs, text and stop type of its control.
Peak board VRAM was 10111 MiB versus 10096 MiB in the long comparison.
Peak RSS was 24416148 KiB versus 24300860 KiB, an increase of
115288 KiB. There were no additional process disk reads, process
swap or system swap-out during either candidate score.

| Artifact | SHA-256 |
| --- | --- |
| Comparison executable | `2a5a3f7673dae132ccd64d0fc12e41c40fbcaaa30397248fbaf4921ab9e8abb0` |
| Default-on SM89 executable | `1d7e90e3b7b61a8c24b1b59d199699ca05b058a0e3be608baee65d067f729e64` |
| Exact component cubin | `8d7c9c78206e1bf8d5d5211f12c4f905c6197f28afcbe9c14878b34c567f58e6` |
| Frozen 32K/512 request | `864c3de5ba72e7528c9732339eb5e226b0ad2660d22b25d35e9e0bc1be956d5f` |
| Measured response | `0340ab55cbfa88dd2861bb912cabc4b03091a889c93f08e9602c81aec2236fba` |
