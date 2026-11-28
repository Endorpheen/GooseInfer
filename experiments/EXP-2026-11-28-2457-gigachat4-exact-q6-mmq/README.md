# EXP-2026-11-28-2457 — Tile GigaChat4 Q6_K with control accumulation

Keep the 128-by-128 dense Q6_K shared-memory tile and original Q8
activation values. The K-major pack changes the physical layout.
The tile scales and accumulates each 16-product integer group in
the order used by the control. Existing reference tiles still
combine pairs before floating scaling.

This path is limited to eligible dense windows during planned
GigaChat4 prefill on SM89. It uses the existing packing buffer.
The earlier exact Q4_K path remains enabled. Set
`GOOSE_GIGA_MMQ_Q6_DENSE_EXACT=0` to disable the Q6_K path.

## Component check

On RTX 4070 the compiled entry matched the generic kernel bit for
bit with 2560 inputs and 2560 output rows. It matched all 655360
and 10485760 values for 256 and 4096 columns, respectively. At
4096 columns the generic kernel took 6.797 ms and the exact tile
took 1.425 ms by CUDA events. The comparison excludes packing.

## Warm RTX 4070 inference

Same EXP-2456 fixtures and GigaChat4 Q4_K_M profile. Both lengths
used context 36864, batch/ubatch 4096/4096, 8/16 threads, and a
4093 MiB expert cache. Scored requests reused no prompt tokens
and followed a full warm-up. The candidate explicitly enabled Q6_K.
The SM89 default-on build compiled without repeating the long score.

| Workload | Run | Prefill tok/s | Decode tok/s | Client s | Peak process VRAM MiB |
| --- | --- | ---: | ---: | ---: | ---: |
| 8192/64 | EXP-2456 Q4_K | 516.59 | 15.37 | 20.039 | 7716 |
| 8192/64 | Exact Q4_K and Q6_K | 529.23 | 15.32 | 19.682 | 7716 |
| 32768/512 | EXP-2456 Q4_K | 421.23 | 11.97 | 120.594 | 8426 |
| 32768/512 | Exact Q4_K and Q6_K | 430.51 | 11.92 | 119.081 | 8426 |

Long prefill improved by 2.20% and observed decode decreased by
0.38%. All 512 IDs, text and stop type matched the archived
Goose control. The short response matched all 64 output IDs.
Long peak board VRAM was 10111 MiB in both arms. Peak RSS rose
from 24416148 to 24416808 KiB. No additional process disk reads,
process swap or system swap-out occurred during scoring.

| Artifact | SHA-256 |
| --- | --- |
| Comparison executable | `9ccb85231650c57d8d2600b0ad44684651bcc502c3be37f2e2224765d4d57dd5` |
| Default-on SM89 executable | `3c69684f8666787c947fc628f59f4ef0cec142200483642a71a93d080125f93d` |
| Exact component cubin | `b32b7ecd46acd15974c2446a9647ec348d9c5fbd6b1fc7dff291f5bda6bd266a` |
| Frozen 32K/512 request | `864c3de5ba72e7528c9732339eb5e226b0ad2660d22b25d35e9e0bc1be956d5f` |
| Measured response | `4cd3c12d547b47b6b1c397a53f62f14eca79bba9940e52d359d3be036aa02ccc` |
