# GooseInfer

GooseInfer is a high-performance LLM inference engine written in Goose.
It supports multiple model architectures and streams expert weights for
models larger than consumer GPU memory. GooseInfer provides CUDA and
experimental Vulkan builds. See the [Goose language repository](https://github.com/aardappel/goose)
for language documentation.

![GooseInfer terminal dashboard showing GigaChat4 inference](docs/assets/gooseinfer-console.png)

## Downloads and verified models

The [v0.13.0-alpha](https://github.com/Endorpheen/GooseInfer/releases/tag/v0.13.0-alpha)
Linux x64 package runs Apex, Inkling and Bonsai on Goose/CUDA. Short
real-model generation was verified on an RTX 4070 12 GB (SM89). The bundled
HTTP binaries require glibc 2.43 or later. Model GGUF files are separate.

- [Linux x64 archive](https://github.com/Endorpheen/GooseInfer/releases/download/v0.13.0-alpha/FrankenMoE-v0.13.0-alpha-linux-x64.tar.gz)
- [Experimental Windows x64 archive](https://github.com/Endorpheen/GooseInfer/releases/download/v0.13.0-alpha/FrankenMoE-v0.13.0-alpha-windows-x64.zip)
- [SHA-256 checksums](https://github.com/Endorpheen/GooseInfer/releases/download/v0.13.0-alpha/SHA256SUMS)

| Linux checkpoint on RTX 4070, 32K/512 | Prefill, tok/s | Decode, tok/s |
| --- | ---: | ---: |
| Apex 35B V1.0 Q4_K_M HTTP | 3505.42 | 82.10 |
| Inkling 2 Mini AD-IQ4_XS HTTP | 296.24 | 22.03 |
| Ternary Bonsai 2.5 27B PQ2_0 HTTP | 648.79 | 32.70 |
| Ternary Bonsai 2.5 27B PQ2_0 greedy MTP CLI | 618.10 | 72.12 |

These are single-response results from the corresponding release checkpoints.
See the [multi-model guide](docs/MULTIMODEL-ALPHA.md) for the model profiles,
measurement conditions and limits.

The [v0.14.1 Vulkan multi-model alpha](https://github.com/Endorpheen/GooseInfer/releases/tag/v0.14.1-vulkan-multimodel-alpha)
is a separate Linux and Windows x64 distribution for Apex, Inkling,
Bonsai and the Qwen2.5 control model. Short generation was verified
on Linux RTX 4070 and under Wine. Native AMD and native Windows GPU
inference remain unverified. See the [Vulkan setup guide](docs/releases/VULKAN-ALPHA.md).

### Development benchmarks

| RTX 4070, 32K/512 | Prefill, tok/s | Decode, tok/s |
| --- | ---: | ---: |
| GigaChat4 37B A4B Q4_K_M HTTP ([EXP-2189](https://github.com/Endorpheen/GooseInfer/blob/6a46a6be0f7cc03767cbcf642e65176ac5333990/integration/goose-standalone/gigachat4/README.md#exp-2026-11-27-2189--read-selected-gigachat4-mla-keys-by-index)) | 370.35 | 13.26 |
| Inkling 2 Mini AD-IQ4_XS ([EXP-2128 diagnostic](https://github.com/Endorpheen/GooseInfer/blob/ad0694c288d4ecb55217945a85cf3757f65a886e/experiments/EXP-2026-11-26-2128-inkling2-prune-host-staging/README.md)) | 436.58 | 35.99 |

These measurements come from development branches. EXP-2189 matched all
512 output token IDs from llama.cpp. EXP-2128 is a single diagnostic run
with all 512 IDs matching EXP-2126.

The published Windows ZIP includes Apex HTTP and an experimental Bonsai
CUDA MTP CLI. Apex loaded real weights under Wine and returned HTTP 200 on
`/health`. The one-token CPU request timed out. Native Windows CUDA
inference remains untested. The published Windows ZIP does not contain
Inkling or Bonsai HTTP. Both have a separate
[Windows package candidate](docs/WINDOWS-MULTIMODEL.md).

## Confirmed optimizations

<!-- optimization-summary:start -->

| Optimization | Verified scope | Measured result | Evidence |
| --- | --- | --- | --- |
| Batch the verifier Q8 output projection | Inkling exact 16-token verifier with a Q8_0 output head | At 32K/512, decode +2.86%, observed prefill −0.11%, all 512 IDs and expert transfer bytes exact, peak process VRAM 9822 MiB. | [EXP-2443](experiments/EXP-2026-11-28-2443-inkling-verifier-batch-logits/README.md) |
| Use tiled certified DSA with exact replay for ambiguous scores | GigaChat4 indexed MLA prefill with eligible DSA graphs | At 32K/512, prefill +20.27%, decode −2.65%, all 512 IDs exact against the archived Goose control, peak process VRAM +54 MiB. | [EXP-2447](experiments/EXP-2026-11-28-2447-gigachat4-certified-dsa-default/README.md) |
| Reuse resident decode vector weights | GigaChat4 planned CUDA decode with unpacked resident weights | At 32K/512, decode +4.90%, observed prefill +0.40%, all 512 IDs match the archived Goose control, peak process VRAM 8426 MiB. | [EXP-2449](experiments/EXP-2026-11-28-2449-gigachat4-resident-vector-weights/README.md) |
| Tile dense Q4_K with the original FP32 accumulation order | GigaChat4 planned SM89 prefill, 128-by-256 dense tiles | At 32K/512, prefill +7.55%, observed decode +0.30%, all 512 IDs match archived Goose, peak process VRAM 8426 MiB. | [EXP-2456](experiments/EXP-2026-11-28-2456-gigachat4-exact-q4-mmq/README.md) |
| Tile dense Q6_K with per-group FP32 scaling | GigaChat4 planned SM89 prefill, 128-by-128 dense tiles | At 32K/512, prefill +2.20%, observed decode −0.38%, all 512 IDs match archived Goose, peak process VRAM 8426 MiB. | [EXP-2457](experiments/EXP-2026-11-28-2457-gigachat4-exact-q6-mmq/README.md) |
| Fuse the ordered weighted expert reduction | GigaChat4 single-token decode with eight routed experts | At 32K/512, decode +1.63%, observed prefill −0.47%, all 512 IDs match the archived Goose control, peak process VRAM 8426 MiB. | [EXP-2459](experiments/EXP-2026-11-28-2459-gigachat4-decode-expert-reduction/README.md) |

See the [optimization documentation](docs/optimizations/README.md) for the full registry, applicability matrix and experiment trends.

<!-- optimization-summary:end -->

## Start a model on Linux

Run one model per GPU. Newly staged packages use the `gooseinfer` launcher.
If you downloaded the published v0.13.0-alpha archive above, substitute
`./frankenmoe` in the same commands.

```bash
./gooseinfer apex /path/to/Apex-35B-V1.0-Q4_K_M.gguf
./gooseinfer inkling /path/to/Inkling-2-Mini-AD-IQ4_XS.gguf
./gooseinfer bonsai /path/to/Ternary-Bonsai-2.5-27B-PQ2_0-mtp.gguf
```

Open the loopback address printed by the server. Use raw `/completion`
for the verified Inkling and Bonsai HTTP paths. The Apex chat server
supports OpenCode through its OpenAI-compatible `/v1` endpoint. Python 3
enables the **Goose on Fire** terminal dashboard. Set
`GOOSEINFER_CONSOLE=0` for plain logs. In older archives use `FRANKENMOE_CONSOLE=0`.

On Windows, run `start.bat` for Apex or follow `bonsai/README.md` in the
ZIP for the Bonsai MTP CLI.

## Build and verification

Every GooseInfer release must provide a public Fried Goose binary bundle
matching the compiler used to build and successfully test the released
runtime. The release README must list the exact compiler version and
SHA-256 hashes of the downloadable bundle and compiler executables, link to
the published bundle, and provide the commands for building the release
from the public GooseInfer source. The bundle must include the matching
standard library and compiler support files required by those commands.
If a release uses multiple compiler binaries, publish each one and
identify its build role. Verify that the recipe works with public inputs.

- [Universal build guide](docs/BUILD.md#universal-runtime-from-source) lists the
  toolchain and the build command for each platform.
- [Release Gate](docs/RELEASE-GATE.md) records evidence per OS, backend and
  model before publication.
- [Architecture acceptance registry](docs/goose-migration/MODEL-ARCHITECTURES.md)
  tracks the reference requirements for adding a model.
- [Experiment registry](experiments/EXPERIMENTS.md) records source changes,
  benchmark conditions and correctness checks.
- [Vulkan roadmap](docs/roadmap/VULKAN-BACKEND.md) records the experimental Vulkan
  backend and its remaining validation work.

For the GigaChat4 source build, see the
[GigaChat4 GooseInfer runtime guide](integration/goose-standalone/gigachat4/README.md).
The GigaChat4 build has its own model adapter and uses the shared runtime.

Run `bash tools/check.sh fast` to compose and compile the source-tree Goose
unit without model weights.
