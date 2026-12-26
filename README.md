# rsi-audit

Companion results for [Would You Ship the Winning Edit?](BLOG.md). This repository contains saved scores and summaries, five figures, an offline viewer and checks for selected claims. It does not include the full training and evaluation pipelines or the individual model calls.

[Download the repository](https://github.com/pranavdulepet/rsi-audit/archive/refs/heads/main.zip), extract it and open `interactive/index.html` in a browser. The viewer works offline.

## Check the published files

Run these commands in an unmodified checkout before regenerating any files.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python verify.py
```

The verifier checks the saved data and figure hashes, tests selected numerical comparisons and rebuilds the HTML in a temporary directory. Matching hashes establish that the files match their manifests. They cannot establish how the experiments were run.

For a stricter check, `python verify.py --pixels` also renders all five charts in a temporary directory and compares PNG pixels. Rendering can vary by platform, installed fonts and library version. The reference run used Python 3.11.5, Matplotlib 3.8.2 and NumPy 1.26.4 on macOS.

To replace your local exports, run `python src/figures.py` and `python src/interactive.py`. Review any differences before updating the figure manifest.

## Reading the figures

1. [Editor comparisons](figures/fig1_godel_leave_alone.png) use approximate validation means reconstructed from [Waiting for Gödel, Figure 4](https://arxiv.org/html/2612.06167v1#S4). The authors ran the agents. The tolerance applies to both comparisons. Plot order breaks ties in starting score.
2. [Glass cutting and FinScope](figures/fig2_frontier_self_revision.png) distinguish a generated program from the one retained after validation. The finance results average five histories on the same test companies. For the separate [Astra](data/writing_astra.json) and [Qwen](data/writing_qwen.json) writing tests, observed losses exclude missing judgments.
3. [Translation retrieval](figures/fig3_bitext_reversal.png) shows updated minus interrupted teaching within each sampling method, averaged over six draws per language.
4. [Compression and digit strings](figures/fig4_compression_and_labels.png) compare ideal coding cost and exact matches in separate experiments. The two rightmost bars test the refreshed model on shifted inputs, separately from the student comparison.
5. [Maze parity and repair](figures/fig5_maze_parity_cliff.png) uses two different sets of mazes. Heights show percentages and labels count solutions. The repair comparison gives each method two calls.
