# EXP-2026-11-28-2447 — Enable certified GigaChat4 DSA by default

Restore the qualified graph path from EXP-2209 after repairing indexed
MLA in EXP-2445. The path uses tiled integer Tensor Core scoring to
select candidates, bounds the score approximation, and replays
ambiguous candidates with exact arithmetic. Existing graph eligibility,
workspace limits and fallback behavior remain in effect.
Set `GOOSE_GIGA_DSA_CERTIFIED=0` to disable the path.

## Warm RTX 4070 comparison

Both arms ran the EXP-2445 executable and the frozen GigaChat4 Q4_K_M
32K/512 request, context 36864, batch/ubatch 4096/4096 and expert cache
4093 MiB. Each arm completed a full warm-up before scoring and computed
the full input again. The only runtime setting changed was certified DSA.

| Run | Prefill tok/s | Decode tok/s | Client s | Peak process VRAM MiB | Peak board VRAM MiB | Peak RSS KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Disabled | 324.37 | 11.68 | 144.850 | 8372 | 10051 | 24366556 |
| Enabled | 390.12 | 11.37 | 129.021 | 8426 | 10108 | 24299680 |

Prefill improved 20.27% and decode changed by -2.65%. The full
request took 15.829 seconds less. Peak process VRAM rose by 54 MiB
and peak RSS fell by 66876 KiB. Both arms matched the archived Goose
control on all 512 IDs, full text and stop type. Both recorded
zero incremental process disk reads, process swap and system
swap-out during scoring.

The default-on binary was built with Fried Goose `d682b183` and
GCC 13. Its diagnostic request reached the 8192-cell batch with the
flag unset and logged both certified DSA and indexed MLA. The diagnostic
was stopped at the user's request. The full warm comparison above
uses explicit enablement on the same implementation.

| Artifact | SHA-256 |
| --- | --- |
| Comparison executable | `ccbf5ad44308119d0eb4b5ee115e84e10e43623ffab1f40b1b2f6ec718749917` |
| Default-on executable | `57ef9a9c5db8d71e2ccf6674870e546cc461fd6929eae6df385ff6210eccba17` |
| Frozen request | `864c3de5ba72e7528c9732339eb5e226b0ad2660d22b25d35e9e0bc1be956d5f` |
| Enabled measured response | `10efff754fa5b8b255417f555650ba413657dd32f087febec0a5ae70402377b0` |
