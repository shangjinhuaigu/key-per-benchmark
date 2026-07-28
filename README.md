# key-per Benchmark (P-001)

Synthetic benchmark for the **key-per** lightweight, metadata-driven access
control model, supporting the paper *"A Metadata-Driven Lightweight Access
Control Model: key-per"* submitted to **Information and Software Technology**.

## Contents
- `bench_keyper.py` — benchmark driver (Python standard library only, no third-party dependencies)
- `results.json` — raw experiment results (E1–E4)
- `chartgen.py` — optional helper that regenerates the figures from `results.json`

## Run

```bash
python3 bench_keyper.py
```

Produces `results.json` with:
- **E1** micro-latency scaling vs. effective set size K (proves O(1))
- **E2** macro benchmark up to 10k permissions (build cost & throughput)
- **E3** fair comparison vs. RBAC (equal-work and equal-capability scenarios)
- **E4** cache ablation / speedup (cold vs. hot decision latency)

Requirements: Python 3.12+. Deterministic via `random.seed(20260727)`.

To regenerate the figures: `python3 chartgen.py` (reads `results.json`).

## Data & reproducibility
All datasets are **synthetic**; no real or proprietary data are used. The
model semantics are re-implemented in the Python standard library, fully
isolated from any production system, and reproducible on any machine.

## Authors
- **Peng Liu** — ORCID: [https://orcid.org/0009-0008-6583-5435](https://orcid.org/0009-0008-6583-5435)
  Corresponding author of the associated paper (*Information and Software Technology*, under review).

## License
MIT — see [LICENSE](LICENSE).

## Cite
If you use this benchmark, please cite the associated paper (DOI pending).
