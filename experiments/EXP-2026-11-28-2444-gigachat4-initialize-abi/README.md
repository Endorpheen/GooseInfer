# EXP-2026-11-28-2444 — Initialize GigaChat4 binding and request storage

Restore the zero initialization from the earlier binding and request
implementations. The model parser fills selected fields, leaving optional
RoPE factors and the MLA arena owner absent. The request allocator fills
two of four state slots for MLA layers and two of three draft slots.
Only nonzero optional tensors enter RoPE and DSA rotation. Leave the absent
output IDs pointer and unpublished graph arena empty. Release an arena
only after the graph executor has published it.

The EXP-2443 executable loaded the model and then terminated with SIGBUS
in the tensor property read for RoPE. Initializing the model descriptor
removed that failure. Until the request state was initialized, graph
construction reached a matrix shape assertion through the optional DSA
index rotation. Both stacks were captured under GDB. Fried Goose
`d682b183` and GCC 13 rebuilt only the GigaChat4 archive. No CUDA image
or other linker input was replaced.

## Warm RTX 4070 results

Each binary used the same Q4_K_M GGUF, 32768 numeric input IDs, greedy
512-token output, context 36864, batch/ubatch 4096/4096, 8/16 threads
and zero prefix reuse. The input was rebuilt with the model tokenizer
from the saved text and was frozen for this comparison. Its request hash
differs from the earlier EXP-2189 fixture. All arms ran one full warm-up
before measurement. Current Goose used the default full graph planner.
The archived EXP-2209 control used `GOOSE_GIGA_DSA_CERTIFIED=0`. The
llama.cpp reference at `0541e50e2fd4` used layer fitting with a
1400 MiB target. Model placement and effective KV representation differ
between the two engines.

| Binary | Prefill tok/s | Decode tok/s | Client s | Process VRAM MiB | Board VRAM MiB | RSS HWM KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Current Goose with initialized storage | 194.89 | 11.80 | 211.539 | 8372 | 10046 | 24352104 |
| Archived Goose EXP-2209 control | 337.78 | 12.75 | 137.136 | 8372 | 10053 | 24323796 |
| llama.cpp reference | 1093.83 | 30.23 | 46.872 | 8936 | 10563 | 23134608 |

Each arm repeated its own 512 output token IDs in the measured request.
The current Goose response matched its warm-up in text and stop type.
Current Goose first differed from the archived Goose at output token
175. Both Goose builds first differed from llama.cpp at token 128.
Compared with the archived Goose control, the current Goose measured
42.30% lower prefill and 7.44% lower decode. All three measurement
windows recorded zero process swap, system swap-out growth and
incremental process disk reads.

This checkpoint restores successful inference on the default planner.
Performance and cross-build token parity remain open. A separate run
with the prefill-only planner reached a decode error in LIGHTNING_INDEXER.

| Artifact | SHA-256 |
| --- | --- |
| Current Goose executable | `b93db82d207e8d5fba5ffa68b5ab3a756fc06df1c09ceface4ed669c4628acbb` |
| Archived Goose executable | `5dc391afe297b28dbde9ae0bf114e23080acb9258a4b9d1a8f06fcccdb48d13c` |
| Request | `864c3de5ba72e7528c9732339eb5e226b0ad2660d22b25d35e9e0bc1be956d5f` |
| Current Goose measured response | `e840341859d7971bbdb5f987e933721c813ec8a4b4be7108ab4583f8bd21cd67` |
| Archived Goose measured response | `3e7b51f8e5af2de5ecbb571834cb1b958ced575021e5e6e81f4c8738ca7a2f1e` |
| llama.cpp measured response | `b3757b314110fd30acb1c7617bfa08d9698a7e2cd58a5e112a2c7637174e005f` |
