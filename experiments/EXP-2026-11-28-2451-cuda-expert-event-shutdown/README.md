# EXP-2026-11-28-2451 — Destroy each expert slot event once

The CUDA expert upload path assigns `expert_slots_ready` from
`expert_slots_ring`. The ring owns the event. Expert stream cleanup
destroyed the alias and then destroyed the event again while traversing
the ring. It now destroys the ring entries and clears the alias.

The failure reproduced without Nsight on the EXP-2449 executable. In
one-connection HTTP mode the request returned successfully, and the
process then received SIGSEGV in `cuEventDestroy_v2` during expert
stream cleanup. The stack and instruction address identify the ring
loop in the second destruction.

The corrected build changed only the CUDA driver object and used
the same CUDA images. On RTX 4070, GigaChat4 Q4_K_M, context 36864
and batch/ubatch 4096/4096, the same 128/4 request returned HTTP 200
with identical token IDs, text and stop type. With no profiler or
debugger attached, the process exited with status 0. No performance
or cross-model claim is made from this test.

| Artifact | SHA-256 |
| --- | --- |
| Control executable | `1ffc1c524ac105fea5da82367a9ad216eedd2e784c37f041f34ca14f6d3c407c` |
| Corrected executable | `7d314468ee5a63f8f411e1a223068f60961864591e911dc858742611f91d137b` |
