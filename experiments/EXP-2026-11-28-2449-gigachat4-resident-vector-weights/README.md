# EXP-2026-11-28-2449 — Reuse resident GigaChat4 decode vector weights

Use the existing dense-weight lookup from Apex and Inkling for the
second operand of an unpacked CUDA vector operation during planned
GigaChat4 decode. The lookup requires the exact mapped address and byte
length of an already uploaded weight. Packed operands, intermediate
tensors and weight misses retain the normal staging path. This change
uses the existing device allocation. Set
`GOOSE_GIGA_RESIDENT_DECODE_VECTORS=0` to disable the reuse.

A CUDA profile on the accepted build recorded 7,236 synchronous uploads
of 10,240 bytes in the window from the first dense decode matrix-vector
kernel to the last device event. Those API calls occupied 0.96 seconds
including waits. This is an inclusive time and does not measure the
standalone cost of the copies.

## Warm RTX 4070 comparison

The 8192/64 comparison used one executable, a full warm-up per arm,
batch/ubatch 4096/4096, GigaChat4 Q4_K_M and certified DSA. The
measured control was 470.83/14.74 tok/s and the candidate 470.76/15.34.
Both repeated the same 64 output IDs. Decode improved 4.05%.

The full 32K/512 check used the fixed EXP-2447 input, context 36864,
batch/ubatch 4096/4096 and a 4093 MiB expert cache. Each scored run
processed the entire prompt with zero prefix reuse after one full
warm-up. The candidate enabled the tested path explicitly. The
default-on revision changes only the flag predicate and was compiled
without rerunning the long request.

| Run | Prefill tok/s | Decode tok/s | Client s | Process VRAM MiB | Board VRAM MiB | RSS HWM KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EXP-2447 DSA | 390.12 | 11.37 | 129.021 | 8426 | 10108 | 24299680 |
| Resident vector weights | 391.67 | 11.93 | 126.530 | 8426 | 10096 | 24300860 |

Decode improved 4.90% and observed prefill changed by +0.40%. Both
candidate responses matched all 512 IDs, text and stop type of the
archived Goose control. The scored run recorded no new disk reads,
process swap or system swap-out.

| Artifact | SHA-256 |
| --- | --- |
| Comparison executable | `3a80d08b2433edf51a4fea45843a871cfef6a5378fc5291cee6e32bcb623f290` |
| Default-on executable | `1ffc1c524ac105fea5da82367a9ad216eedd2e784c37f041f34ca14f6d3c407c` |
| Frozen 32K/512 request | `864c3de5ba72e7528c9732339eb5e226b0ad2660d22b25d35e9e0bc1be956d5f` |
| Measured response | `33a16569d2175c29f9a83ab5f50fa739eda963d30db0265ea66b605e742bfc56` |
