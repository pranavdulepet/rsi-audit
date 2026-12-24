# rsi-audit

Data, figure-generation code, and verification scripts for *Would You Ship the Winning Edit?*, an empirical audit of recursive self-improvement claims across five settings: a re-analysis of Figure 4 in *Waiting for Gödel* (`arXiv:2612.06167v1`), frontier instruction self-revision on ROADEF glass cutting, SlopBench, and FinScope, a 12-language negative-sampling reversal in translation retrieval, an exploration-versus-exploitation compression study on Canterbury and Calgary, a label-versus-selection decomposition on longest-run string extrapolation, and an odd-cycle parity cliff on the ICML 2025 30-node tree-maze benchmark.

## Run

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 src/figures.py
python3 verify.py
```

`src/figures.py` writes `.png` (300 DPI) and vector `.pdf` files to `figures/` directly from the checksummed JSONs in `data/`. `verify.py` validates `data/manifest.json`, asserts every reported number from raw JSON fields, and re-renders all five figures into a temporary directory to confirm pixel-for-pixel equality.
