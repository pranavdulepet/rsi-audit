"""Check the published summaries, figures and offline viewer."""
from pathlib import Path
import argparse
import hashlib
import json
import tempfile
import matplotlib.image as mpimg
import numpy as np

from src import figures, interactive, metrics

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIGS = ROOT / "figures"
INTERACTIVE = ROOT / "interactive" / "index.html"


def check_manifest(folder: Path, suffixes: tuple[str, ...]) -> int:
    manifest = json.loads((folder / "manifest.json").read_text())
    actual_files = {p.name for p in folder.iterdir() if p.suffix in suffixes and p.name != "manifest.json"}
    assert actual_files == set(manifest.keys()), f"{folder.name} mismatch: {actual_files ^ set(manifest.keys())}"
    for name, expected in sorted(manifest.items()):
        got = hashlib.sha256((folder / name).read_bytes()).hexdigest()
        assert got == expected, f"SHA-256 mismatch for {name}: {got} != {expected}"
    return len(manifest)


def check_metrics() -> list[tuple[str, str]]:
    checks: list[tuple[str, str]] = []

    # 1. Waiting for Godel Fig. 4
    g = metrics.godel_metrics()
    ex = g["example"]
    assert abs(ex["original"] - 71.73) < 0.02
    assert abs(ex["evolved"] - 74.11) < 0.02
    assert abs(ex["no_edit"] - 75.00) < 0.02
    assert abs(ex["other_tied"]["original"] - 72.92) < 0.02
    assert abs(ex["other_tied"]["evolved"] - 72.92) < 0.02
    assert abs(ex["other_tied"]["no_edit"] - 75.00) < 0.02
    totals = tuple(sum(row[key] for row in g["by_tol"][0.01]) for key in ("wins", "beat", "tie", "worse"))
    assert totals == (27, 16, 3, 8)
    hi_001 = g["by_tol"][0.01][2]
    hi_100 = g["by_tol"][1.0][2]
    assert (hi_001["wins"], hi_001["beat"], hi_001["tie"], hi_001["worse"]) == (11, 3, 2, 6)
    assert (hi_100["wins"], hi_100["beat"], hi_100["tie"], hi_100["worse"]) == (8, 2, 4, 2)
    checks.append(("Godel Fig. 4", f"71.7/74.1/75.0; high-rank wins 11/15 (3+, 2=, 6- at 0.01pt; 8 wins, 2+ at 1pt)"))

    # 2. Frontier self-revision (ROADEF, FinScope, SlopBench)
    f = metrics.frontier_metrics()
    assert abs(f["glass"]["B"]["starter"] - 36.0249) < 0.01
    assert abs(f["glass"]["X"]["starter"] - 25.5546) < 0.01
    assert abs(f["glass"]["B"]["astra-first"] - 84.6191) < 0.01
    assert abs(f["glass"]["X"]["astra-first"] - 84.1018) < 0.01
    assert abs(f["glass"]["B"]["astra-original"] - 84.8937) < 0.01
    assert abs(f["glass"]["X"]["astra-original"] - 85.1893) < 0.01
    assert abs(f["glass"]["B"]["astra-revised"] - 84.9353) < 0.01
    assert abs(f["glass"]["X"]["astra-revised"] - 84.6403) < 0.01
    assert abs(f["glass"]["B"]["astra-random"] - 85.7969) < 0.01
    assert abs(f["glass"]["X"]["astra-random"] - 86.0932) < 0.01
    assert abs(f["finscope"]["astra"]["self_revised"] - 21.02) < 0.01
    assert abs(f["finscope"]["qwen"]["self_revised"] - 19.78) < 0.01
    assert abs(f["finscope"]["astra"]["fixed_revised"] - 19.03) < 0.01
    assert abs(f["finscope"]["qwen"]["fixed_revised"] - 18.77) < 0.01
    assert abs(f["finscope"]["astra"]["uniform_random"] - 18.95) < 0.01
    assert (f["writing"]["astra"]["rev_flags"], f["writing"]["astra"]["orig_flags"], f["writing"]["astra"]["gen1_flags"]) == (3, 5, 0)
    assert (f["writing"]["qwen"]["rev_flags"], f["writing"]["qwen"]["orig_flags"]) == (42, 17)
    for panel, change in (("B", 0.04), ("X", -0.55)):
        scores = f["glass"][panel]
        assert scores["random-kept"] == scores["astra-first"]
        assert round(scores["astra-revised"] - scores["astra-original"], 2) == change
    for writer, expected in (("astra", (1, 32, 19, 1)), ("qwen", (34, 12, 7, 0))):
        row = f["writing"][writer]
        assert tuple(row["judge_" + key] for key in ("wins", "losses", "ties", "missing")) == expected
    assert abs(f["glass_val"]["astra-random"] - 78.03) < 0.02
    assert abs(f["glass_val"]["astra-first"] - 79.03) < 0.02
    assert f["glass_val"]["qwen-revised"] == 0.0
    assert f["glass_qwen"]["B"]["raw_revised"] == 0.0
    assert f["glass_qwen"]["X"]["raw_revised"] == 0.0
    assert abs(f["glass_qwen"]["B"]["deployed_revised"] - 36.0249) < 0.01
    assert abs(f["glass_qwen"]["X"]["deployed_revised"] - 25.5546) < 0.01
    checks.append(("Editing", "Glass val 78.03 vs 79.03 & Qwen rollback; Writing missing vote separated."))

    # 3. Bitext negative-sampling reversal
    b = metrics.bitext_metrics()
    assert abs(b["tatoeba"]["hard_mean"] - 7.84) < 0.02
    assert abs(b["tatoeba"]["rand_mean"] - (-0.94)) < 0.02
    assert abs(b["flores"]["hard_mean"] - 7.74) < 0.02
    assert abs(b["flores"]["rand_mean"] - (-1.39)) < 0.02
    flips = 0
    for task in ("tatoeba", "flores"):
        for lang in b[task]["hard_by_lang"]:
            if b[task]["hard_by_lang"][lang] > 0 and b[task]["rand_by_lang"][lang] < 0:
                flips += 1
    assert flips == 24, f"Expected 24/24 reversals, got {flips}"
    assert abs(b["tatoeba"]["zero_mean"] - 0.32) < 0.02
    assert abs(b["flores"]["zero_mean"] - 0.43) < 0.02
    bw = b["weights"]
    assert abs(bw["hard_updated"] - (-1.02)) < 0.02
    assert abs(bw["hard_interrupted"] - (-6.69)) < 0.02
    assert abs(bw["random_updated"] - 11.35) < 0.02
    assert abs(bw["random_interrupted"] - 7.88) < 0.02
    checks.append(("Bitext reversal", "Tatoeba +7.84->-0.94, FLORES +7.74->-1.39; 24/24 flips; dict wt -1.02/-6.69 vs +11.35/+7.88"))

    # 4. Lossless compression exploration
    c = metrics.compression_metrics()
    assert abs(c["random_repairs_bpb"] - 3.090) < 0.001
    assert abs(c["simple_first_bpb"] - 2.676) < 0.001
    assert abs(c["random_lessons_neon_bpb"] - 2.6757) < 0.0002
    assert c["random_lessons_neon_bpb"] < c["gemini_r_student_bpb"]
    assert c["random_lessons_qwen_bpb"] < c["qwen_r_student_bpb"]
    assert abs(c["gemini_r_student_bpb"] - 2.6798) < 0.0002
    assert abs(c["qwen_r_student_bpb"] - 2.6836) < 0.0002
    assert abs(c["explore"]["neon"]["teacher_excess"][0] - 32.21) < 0.1
    assert abs(c["explore"]["neon"]["teacher_excess"][1] - 8.05) < 0.1
    assert abs(c["explore"]["qwen"]["teacher_excess"][0] - 55.04) < 0.1
    assert abs(c["explore"]["qwen"]["teacher_excess"][1] - 11.75) < 0.1
    assert abs(c["states"]["neon"]["r0_mean"] - 78.5) < 0.5
    assert abs(c["states"]["qwen"]["r0_mean"] - 84.17) < 0.5
    assert abs(c["states"]["neon"]["r12_mean"] - 499.1) < 0.5
    assert abs(c["recipe_exploration"]["neon"] - 0.25) < 1e-6
    assert abs(c["recipe_exploration"]["qwen"] - 0.18) < 1e-6
    checks.append(("Compression", "3.090 rand repairs, 2.6757 rand lessons; states 79/84->499; 1-rand drop verified"))

    # 5. Longest-run string decomposition
    r = metrics.runlength_metrics()
    assert abs(r["refreshed_uniform"] - 98.34) < 0.02
    assert abs(r["frozen_uniform"] - 94.70) < 0.02
    assert abs(r["refreshed_sticky"] - 48.04) < 0.02
    assert abs(r["refreshed_boundary"] - 39.77) < 0.02
    assert abs(r["total_gain_pp"] - 4.01) < 0.02
    assert abs(r["label_gain_pp"] - 3.69) < 0.02
    assert abs(r["selection_gain_pp"] - 0.32) < 0.02
    assert round(r["crossed"]["10"] - r["crossed"]["00"], 2) == -3.19
    assert round(r["crossed"]["11"] - r["crossed"]["10"], 2) == 7.20
    assert r["selection_ci95_pp"][0] < 0 < r["selection_ci95_pp"][1]
    checks.append(("Longest-run", "98.34 vs 94.70; +4.01 = +3.69 labels + 0.32 sel (CI crosses 0); shift 48.04/39.77"))

    # 6. Maze RSI & odd-loop parity cliff
    m = metrics.maze_metrics()
    assert m["n_total"] == 89088
    assert m["n_extrap"] == 6144
    assert m["totals"]["ensemble"] == 89088
    assert m["extrap"]["ensemble"] == 6144
    assert m["totals"]["refreshed"] == 89085
    assert m["totals"]["frozen"] == 53218
    p = m["parity"]
    assert (p["off_even"], p["short_even"], p["six_even"]) == (384, 384, 384)
    assert (p["off_odd"], p["short_odd"], p["six_odd"]) == (49, 3, 0)
    cov = m["cover"]
    assert sum(cov[k]["parity"] for k in cov) == 512
    assert sum(cov[k]["original"] for k in cov) == 5
    assert sum(cov[k]["random"] for k in cov) == 9
    assert m["blind_learned_primary"] == [384, 384, 384]
    assert m["blind_uniform_primary"] == [384, 384, 384]
    assert abs(m["blind_learned_long_odd_pct"] - 11.98) < 0.02
    assert m["yields"]["refreshed"]["accepted"] == 27542
    assert m["yields"]["refreshed"]["candidates"] == 27648
    assert m["yields"]["frozen"]["accepted"] == 4666
    assert m["yields"]["frozen"]["candidates"] == 27648
    assert abs(m["yields"]["refreshed"]["rate_pct"] - 99.62) < 0.02
    assert abs(m["yields"]["frozen"]["rate_pct"] - 16.88) < 0.02
    assert m["new_parents_odd"] == [0, 0, 0, 0, 2, 125, 128, 128]
    checks.append(("Maze RSI/parity", "89,088/89,088; yields 99.62% vs 16.88%; 8-net 5<=2 & 3 at 125/128/128; lift 512/512"))

    return checks


def check_figures() -> list[tuple[str, tuple[int, int]]]:
    verified = []
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        generated = figures.build_all(tmp_dir)
        assert len(generated) == len(figures.BUILDERS)
        for png_tmp, pdf_tmp in generated:
            png_repo = FIGS / png_tmp.name
            pdf_repo = FIGS / pdf_tmp.name
            assert png_repo.exists() and pdf_repo.exists(), f"Missing committed figure: {png_tmp.name}"
            assert png_tmp.stat().st_size > 1000 and pdf_tmp.stat().st_size > 1000
            a = mpimg.imread(png_repo)
            b = mpimg.imread(png_tmp)
            assert a.shape == b.shape, f"Shape mismatch for {png_tmp.name}: {a.shape} != {b.shape}"
            assert np.array_equal(a, b), f"Pixel mismatch for {png_tmp.name}"
            verified.append((png_tmp.name, (a.shape[1], a.shape[0])))
    return verified


def check_interactive() -> tuple[int, int]:
    assert INTERACTIVE.exists(), f"Missing {INTERACTIVE}"
    with tempfile.TemporaryDirectory() as tmp:
        rebuilt = interactive.write_interactive(Path(tmp))
        got = INTERACTIVE.read_bytes()
        exp = rebuilt.read_bytes()
        assert got == exp, "interactive/index.html differs from fresh rebuild"
    html = got.decode("utf-8")
    assert "/Users/" not in html, "Private local path leaked into interactive/index.html"
    marker = '<script id="rsi-data" type="application/json">'
    start = html.index(marker) + len(marker)
    end = html.index("</script>", start)
    payload = json.loads(html[start:end])
    assert len(payload["godel"]["rows"]) == 15
    assert len(payload["bitext"]["langs"]) == 12
    assert len(payload["bitext"]["regimes"]) == 8
    return len(got), len(payload["godel"]["rows"])


def main() -> None:
    if not __debug__:
        raise SystemExit("Checks require assertions. Run without -O or PYTHONOPTIMIZE.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--pixels", action="store_true", help="Check PNG pixels against a local render")
    args = parser.parse_args()
    for folder, suffixes in ((DATA, (".json",)), (FIGS, (".png", ".pdf"))):
        n_files = check_manifest(folder, suffixes)
        print(f"[PASS] {folder.name}/manifest.json — {n_files} SHA-256 digests match")

    for label, summary in check_metrics():
        print(f"[PASS] {label:<16s} — {summary}")

    if args.pixels:
        for name, (w, h) in check_figures():
            print(f"[PASS] {name:<32s} — pixel-identical ({w}x{h} RGBA)")

    size_b, n_rows = check_interactive()
    print(f"[PASS] {'interactive/index.html':<32s} — byte-identical ({size_b:,} B, {n_rows} panels, valid JSON)")

    print("\nRequested checks passed. No experiments were rerun.")


if __name__ == "__main__":
    main()
