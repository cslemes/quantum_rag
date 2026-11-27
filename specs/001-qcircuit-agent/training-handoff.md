# Training handoff: QLoRA on an RTX 3070 (8 GB), for someone doing it the first time

Status 2026-10-28. **Nothing in this document has been run on a GPU.** It was written in a sandbox with no GPU and
with its command execution blocked for most of the session. What *was* run, on CPU: a throwaway LoRA (10 steps,
20 examples) and the merge to safetensors. What was **not** run: the 4-bit load, GGUF conversion, the Ollama
create call, and everything after. Each step below says what to check; where a step has never been exercised it
says so. Expect to fix one or two things on the first run, which is what the smoke run in step 3 is for.

Files: `scripts/train_qlora.py` (train), `scripts/serve_adapter.py` (merge, create over HTTP),
`specs/001-qcircuit-agent/distill-family-selection-v2.md` (which families, the registered analysis).

## What you are doing, in one paragraph

You take the 1.5B model the benchmark already measures, teach it with about 2,450 verified examples without
changing most of its weights (a LoRA adapter, trained against a 4-bit copy of the model so it fits in 8 GB), fold
the adapter back into the full model, turn that into a file Ollama can serve, and register it as a new profile.
Success is **not** "the loss went down". Success is: a served model with its own digest that the existing harness
can run, and a run record naming it. Whether it is *better* is decided later by the registered comparison.

## Before you start: what must exist

1. **The dataset file** `data/train.jsonl`, one object per line:
   `{"id", "family", "messages": [system, user], "completion"}`. The `messages` are what the harness sends the
   generator on **attempt 1**: `GENERATOR_SYSTEM_PROMPT` and `_build_prompt(...)` from
   `src/qcagent/nodes/generator.py` (requirements plus retrieved context), produced by the **student's own planner
   and retriever at the pinned server build and Qdrant index**. The `completion` is the teacher's accepted code as
   a single fenced block. **The exporter that writes this file does not exist yet.** Do not hand-build the file.
2. **Dataset identity recorded alongside it**: teacher snapshot, effort, headroom, **server build, Qdrant index
   pin**, and the quantisation of the served model (below). A dataset generated across a build or index change is a
   new dataset version.
3. **A pinned server build for creating the model.** Ollama quantises on `create`, so the build that creates the
   model is part of its identity. The profiles pin **0.40.8**; the host drifted to **0.40.12**. This document does
   not re-pin anything. Either the host is at 0.40.8 when you create and run, or re-pinning is a decision made
   and recorded by the owner. `serve_adapter.py create` refuses on a mismatch unless told otherwise.

## Step 1. Environment

Use **WSL2 (Ubuntu)** on the Windows host, or Linux. Native Windows can work, but it is the harder way.

```bash
nvidia-smi                       # must list the 3070 and show ~8192 MiB
python3 -m venv ~/qlora && source ~/qlora/bin/activate
pip install torch --index-url https://download.pytorch.org/whl/cu128   # pick the CUDA tag nvidia-smi supports
pip install transformers==5.21.0 peft==0.21.2 accelerate==1.15.0 safetensors==0.8.0 gguf==0.19.0 bitsandbytes
pip freeze > qlora-env-freeze.txt   # keep it: the training manifest records versions too
python -c "import torch; print(torch.__version__, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
python -c "import bitsandbytes as b; print(b.__version__)"
```

The pinned versions (transformers, peft, accelerate, safetensors, gguf) are the ones the CPU round-trip ran on. The
torch build and `bitsandbytes` version were **not** verified together on a 3070; record what installs.

**Check:** the last two commands print without error and `torch.cuda.is_available()` is `True`.
**Failure looks like:** `False` (driver/WSL CUDA problem, fix before anything else); a `bitsandbytes` import error
mentioning CUDA or "compiled without GPU support" (version/CUDA mismatch; reinstall bitsandbytes for the torch CUDA
tag you chose). Do not continue past this step with a CPU-only torch: training on CPU takes days.

## Step 2. Validate the data before touching the GPU

```bash
wc -l data/train.jsonl            # expect about 2,450 (7 families x 350)
python - <<'E'
import json, collections
r=[json.loads(l) for l in open('data/train.jsonl')]
print(collections.Counter(x['family'] for x in r))
print(r[0]['messages'][0]['content'][:80]); print(r[0]['messages'][1]['content'][:300]); print(r[0]['completion'][:200])
E
```

**Check:** seven families, 350 each (or whatever was approved); the system message begins "You are the
code-generation stage"; the user message has `## Task` (the statement, verbatim; since 2026-11-16, dataset `train-v3`), then
`## Requirements`, then `## Retrieved context`; the completion is a fenced python block. **Failure looks like:** a
family with the wrong count; a user message that is ONLY the raw statement (the exporter skipped the planner and
retriever: stop, that is the wrong distribution); a user message with no `## Task` (that is `train-v2`, whose
prompts do not carry the instance: ft-v1 trained on it scored 4/122 in distribution; do not train on it); no fence.

The training script also refuses a prompt that contains a test statement verbatim. That is a tripwire, not the
leakage gate.

## Step 3. Smoke run (20 steps, minutes, always do this first)

```bash
python scripts/train_qlora.py --train data/train.jsonl --out runs/smoke --smoke
```

`--smoke` trains on the **64 longest examples in the file**, not a random sample, because the logits tensor is the
largest VRAM cost and an out-of-memory on a long example is the likeliest first failure; sorted by length it lands in
the first steps instead of step two hundred. It prints example counts, token lengths (`median`, `p95`, `max`), the
longest/shortest of the smoke set, the trainable-parameter count, then one JSON line per optimizer step with `loss`,
`sec`, `tok_s`, `vram_gb`. **Because it is the longest examples, `sec` and `tok_s` from the smoke run are the WORST
case, not the typical one: use `median` tokens (not the smoke set's) in the formula below.**

**Check:**
- `trainable params` is a small fraction (about 1 to 3%) of the total.
- `loss` on step 1 is a plain number (not `nan`), and falls over 20 steps (noisy is fine, a clear downward trend).
- `vram_gb` stays under about 7. 8 GB is the card; the driver and desktop take some.
- `sec` per step is stable. From `tok_s` you can predict the real run:
  **seconds per step = 16 x (median tokens per example) / tok_s**, and the full run is that times the step count.

**Failure looks like, and what it means:**
- `torch.OutOfMemoryError` on step 1 or on one long example: the logits tensor is the big cost
  (sequence x 151,936 vocabulary x 4 bytes is about 2.5 GB at 4,096 tokens, and its gradient doubles it). Lower
  `--max-len` to 3072 and re-run. The script refuses if that drops more than 2% of examples; if it does, the
  prompts are too long for this card and that is a data decision, not a flag to force.
- `loss` is `nan`: bf16 not supported by the install, or learning rate far too high. Try `--lr 1e-4`.
- `loss` does not move at all over 20 steps: the labels are all masked (prompt longer than `--max-len` is dropped,
  not masked, so check the "dropped" line) or the optimizer holds no trainable parameters.
- `loss` collapses to near 0 within a few steps: the completion is leaking into the prompt (check one rendered
  example by eye) or you trained on a tiny set; do not proceed.
- A very slow step (the script prints `WARNING` when a step is 5x slower than the first five): VRAM has spilled to
  system memory or the GPU is throttling. Watch `nvidia-smi -l 2`.

## Step 4. The real run

```bash
python scripts/train_qlora.py --train data/train.jsonl --out runs/ft-v1
```

**Hyperparameter defaults (the stated default, and why):**

| setting | default | reason |
|---|---|---|
| LoRA rank / alpha / dropout | 16 / 32 / 0.05 | common first choice; enough capacity for 2,450 examples, small enough to avoid memorising |
| target modules | all linear (q, k, v, o, gate, up, down) | standard for QLoRA; attention-only learns less |
| learning rate | 2e-4, linear warmup 3%, cosine to 10% | standard LoRA value; lower if the loss is unstable |
| epochs | 2 | 2,450 examples is small; more risks memorising the families |
| micro-batch / accumulation | 1 / 16 (effective 16) | memory; padding-free |
| max length | 4,096 tokens | covers the longest prompt the script accepts; never silently truncated |
| validation | 5% of the file, stratified by family, seed 1 | from the training distribution; never the 120 |
| 4-bit | NF4, double quant, bf16 compute | what fits 8 GB |

Steps: about 146 per epoch (2,328 training examples / 16), so **about 292 steps** for two epochs.

**Expected wall time per step: an estimate, not a measurement.** From the card's arithmetic (about 8N FLOPs per
token with gradient checkpointing, N = 1.5e9; a 3070 realistically reaching 12 to 20 TFLOPs in 4-bit QLoRA) the
throughput is roughly 1,000 to 1,700 tokens/s, so with about 2,500 tokens per example a step is **roughly 25 to
40 seconds**, and the full run **roughly 2 to 3.5 hours**. Replace this with the number the smoke run gives you
(formula in step 3). **A stall** is: a step more than 3x slower than the first five, or no new log line for 5
minutes while `nvidia-smi` shows the GPU at 0%.

**Check while it runs:** `loss` trends down and flattens; `val_loss` (every 25 steps) falls then flattens.
**Failure looks like:** `val_loss` rising while `loss` keeps falling (overfitting: use `adapter-best`, which the
script saves at the lowest `val_loss`); `val_loss` far below the train loss from the start (the split leaked).
Validation loss here is *optimistic*: sibling variations of one family look alike, so it shows fit to the
distribution, not generalisation to families the data lacks.

**Output:** `runs/ft-v1/adapter-best`, `adapter-last`, `log.jsonl`, `split.json`, `manifest.json` (versions, train
file hash, best validation loss). Keep all of it.

## Step 5. Pick the adapter

Use `adapter-best`. Write down which one you used and its `val_loss`. Do not pick by looking at benchmark results.

## Step 6. Merge and convert

```bash
python scripts/serve_adapter.py merge --adapter runs/ft-v1/adapter-best --out runs/ft-v1/merged
git clone --depth 1 https://github.com/ggml-org/llama.cpp ~/llama.cpp && git -C ~/llama.cpp rev-parse HEAD   # record the commit
PYTHONPATH=~/llama.cpp:~/llama.cpp/gguf-py python ~/llama.cpp/convert_hf_to_gguf.py runs/ft-v1/merged \
    --outfile runs/ft-v1/model-f16.gguf --outtype f16
```

The merge is into the **unquantised** bf16 base on CPU, not the 4-bit copy. Convert to **f16** and let Ollama do the
4-bit quantisation in the next step; do not quantise twice.

**Check:** `merged/model.safetensors` is about 3 GB; `model-f16.gguf` is about 3 GB.
**Failure looks like:** `ModuleNotFoundError: conversion` when the script is run with `python -I` or from another
directory: run it as above with `PYTHONPATH` (this is the one failure seen in the sandbox, and it was the
invocation, not the model). An "unsupported architecture" or tensor-name error means the `llama.cpp` checkout is
newer or older than the model code; try the commit recorded in the manifest of a working run. The converter was **not
completed** in the sandbox, so treat the first success as new information and record the commit.

## Step 7. Create the Ollama model over HTTP

```bash
python scripts/serve_adapter.py create --gguf runs/ft-v1/model-f16.gguf \
    --name qwen2.5-coder-ft:1.5b-v1 --base-model qwen2.5-coder:1.5b \
    --manifest runs/ft-v1/serve-manifest.json --host http://localhost:11434
```

This uploads the file as a blob, copies the base model's chat **template** (so serving uses the format training
used), and creates with `quantize: q4_K_M`, the same level as the base. `serve-manifest.json` records the model
digest, the base digest, the quantisation, the GGUF hash and the server version.

**Check:** the script prints a digest that differs from the base's; `ollama list` shows the new name.
**Failure looks like:** it refuses on server version (see "Before you start"); `blob upload failed` (file too large
for a proxy or disk full on the host); `create failed` with a message about the template or quantisation (the printed
body is whole; read it); the **same digest as the base** (script exits: nothing came from the adapter).

## Step 8. Prove it is the tuned model and that the format matches

```bash
curl -s localhost:11434/api/chat -d '{"model":"qwen2.5-coder-ft:1.5b-v1","stream":false,
  "options":{"temperature":0,"num_ctx":16384},"messages":[{"role":"system","content":"S"},{"role":"user","content":"Write a 3-qubit GHZ circuit in Qiskit."}]}'
```

**Check:** the answer is a fenced Python block and the response ends normally (`"done_reason":"stop"`). Compare
`prompt_eval_count` to the token count of the same messages under the training template
(`tok.apply_chat_template(messages, add_generation_prompt=True)`); they should agree to within a few tokens.
**Failure looks like:** `done_reason` `length` with endless text (the end-of-turn token is not stopping generation:
the template or the converted tokenizer is wrong); a `prompt_eval_count` several tokens larger than the training
render (the two sides add a different system prompt: Hugging Face's Qwen template injects a default system message
when none is given, Ollama's does not; the training records carry an explicit system message precisely for this).

## Step 9. Profile and one run

Add to `generator_profiles.yaml` (the identity of the tuned model is its **digest**; the profile only names it):

```yaml
  - name: local-1.5b-ft-v1
    label: "Local - qwen2.5-coder 1.5B QLoRA ft-v1 (q4_K_M)"
    client_type: ollama
    base_url: http://localhost:11434
    base_url_env: OLLAMA_BASE_URL
    model: qwen2.5-coder-ft:1.5b-v1
    expected_server_version: "0.40.8"     # the pin; do not edit to follow the host's drift
    determinism:
      reset_strategy: per_run
      temperature: 0.0
      num_ctx: 16384
      repeat_penalty: 1.1                 # mirrors local-1.5b-rp (F-prime): the registered baseline, and the
      repeat_last_n: 64                   # final base runs carry the penalty too (confirmed by the owner)
```

Run one task through `bench.runner` with `tasks:` set to a single id and `profile: local-1.5b-ft-v1`.
**Success:** a run record naming the profile with `model_digest` equal to `serve-manifest.json`'s digest.
**Failure looks like:** the gate refusing on server version (see above); `model not found` (the name in the profile
differs from `ollama list`); a record whose digest is the base's.

## Step 10. Before the tuned run counts

- **The two 1.5B base re-runs immediately before the tuned run**, same build, same day, so base and tuned are
  compared under one server state.
- **`analysis/compare.py` cross-profile mode** (designed, never implemented) is what base-versus-tuned requires; it
  must exist before the comparison is read.
- The analysis is registered in `distill-family-selection-v2.md`: adjacency bins 0 / 1 / 2+, the ordinal depth
  attempt 1 reaches in the cascade as the primary outcome, `compila@1` secondary, `sigma_code` as the NEGATIVE
  CONTROL (it should not move), success description only. Nothing about it is chosen after the numbers.

## Things that will bite, listed once

1. **Retry prompts are off-distribution, on purpose.** The training prompts are attempt 1 (requirements and
   context). On attempts 2 to 5 the harness sends the previous errors and the previous code with an instruction to
   edit it; the tuned model never sees that shape, and **the training format must not be changed to include it:
   repair is phase 2.** That is what makes `sigma_code` (identical code across all attempts) a negative control
   rather than an outcome: it should stay flat, and if it moves with adjacency the attribution is wrong.
2. **The template must match.** Training renders with the Hugging Face chat template and an explicit system
   message; Ollama renders with its own template copied from the base. Step 8 is the check.
3. **Server build is identity.** Create, run and compare on the pinned build; the host's drift to 0.40.12 is not
   absorbed here.
4. **Quantisation is identity.** `q4_K_M`, recorded in `serve-manifest.json`, to be carried into the run
   configuration; a different level is a different model.
5. **Nothing here was run on the target hardware.** The wall-time figures and the VRAM figures are estimates until
   the smoke run replaces them.
