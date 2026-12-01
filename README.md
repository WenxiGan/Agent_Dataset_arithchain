# arithchain

Programmatically generated multi-step arithmetic chains for evaluating
error propagation in multi-agent LLM workflows. Companion dataset of the
paper *"Win the Whole, Not Every Individual: Efficient Compression of a
Multi-Agent System"*; its held-out `test_v2` split is the paper's
final-test benchmark.

> This dataset is also published as a **standalone repository** — the
> copy staged inside the MASQ codebase is git-ignored there and lives
> here only until the standalone repo is created.

## Generation rules (v1.1)

- Initial integer x₀ ~ Uniform{2, ..., 30}.
- L sequential steps per task, L = 8 + (i mod 7) ∈ {8, ..., 14} for task
  index i — identical chain-length profile across all splits.
- Each step samples an operation uniformly from {add, subtract, multiply}
  (no division), with operand ~ Uniform{2, ..., 19} for add/subtract and
  ~ Uniform{2, ..., 9} for multiply.
- All intermediate values are exact integers by construction.
- Ground truth is computed symbolically during generation.

An earlier v1 with L ∈ {4, ..., 7} was retired because a full-precision
system saturated it (score 0.993); v1.1's longer chains restore headroom.

## Splits

| split | tasks | generator seed | note |
|---|---:|---:|---|
| `search` | 200 | 11_000 | development; search experiments use a fixed 50-task subset |
| `test_v2` | 100 | 31_000 | held-out final test (reported in the paper) |

Splits are drawn from disjoint fixed seeds; `test_v2` is additionally
asserted prompt-disjoint from both `search` and the retired v1 test split
(not included in this release) at build time. Everything is deterministic —
the shipped files are a byte-for-byte replay of the seeds.

## Files

- `data/search.jsonl`, `data/test_v2.jsonl` — one task per line:
  `{"id", "prompt", "answer", "nature"}`.
- `generate.py` — regenerates the files exactly.

```bash
python generate.py          # rewrite data/*.jsonl from seeds
python generate.py --check  # verify byte-for-byte, no writes
sha256sum -c checksums.sha256
```

Scoring: a prediction is correct iff the extracted final number matches
the ground truth exactly (same answer extractor as GSM8K).

## Citation

If you use arithchain, please cite:

> *Win the Whole, Not Every Individual: Efficient Compression of a
> Multi-Agent System.* (bibtex TBD after publication — venue/publication
> details to be filled in)

and mention the split and version (v1.1) you used.

## License

Data and generator are released under [CC BY 4.0](LICENSE).
