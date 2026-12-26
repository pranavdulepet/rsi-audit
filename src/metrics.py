"""Summarize selected results from data/*.json."""
from pathlib import Path
import json
import numpy as np

DATA_DIR = Path(__file__).resolve().parents[1] / "data"

LANG_NAMES = {
    "bg": "Bulgarian",
    "ca": "Catalan",
    "el": "Greek",
    "et": "Estonian",
    "hr": "Croatian",
    "lt": "Lithuanian",
    "lv": "Latvian",
    "nb": "Norwegian",
    "ru": "Russian",
    "sl": "Slovenian",
    "tr": "Turkish",
    "uk": "Ukrainian",
}


def _load(name: str, data_dir: Path = DATA_DIR) -> dict:
    return json.loads((data_dir / name).read_text())


def godel_metrics(data_dir: Path = DATA_DIR) -> dict:
    paper = _load("godel_fig4.json", data_dir)
    row0 = paper["rows"][0]
    hi0 = sorted(range(3), key=lambda i: row0["unchanged"][i])[2]
    tied_hi0 = sorted(range(3), key=lambda i: row0["unchanged"][i])[1]
    example = {
        "model": row0["model"],
        "task": row0["task"],
        "original": row0["initial"][hi0] * 100.0,
        "evolved": row0["selected"][hi0] * 100.0,
        "no_edit": row0["unchanged"][hi0] * 100.0,
        "other_tied": {
            "original": row0["initial"][tied_hi0] * 100.0,
            "evolved": row0["selected"][tied_hi0] * 100.0,
            "no_edit": row0["unchanged"][tied_hi0] * 100.0,
        },
    }

    by_tol = {}
    for tol_pt in (0.01, 1.0):
        tol = tol_pt / 100.0
        ranks = []
        for r in range(3):
            wins = beat = tie = worse = 0
            for row in paper["rows"]:
                order = sorted(range(3), key=lambda i: row["unchanged"][i])
                idx = order[r]
                if row["selected"][idx] - row["initial"][idx] > tol:
                    wins += 1
                    diff = row["selected"][idx] - row["unchanged"][idx]
                    if diff > tol:
                        beat += 1
                    elif diff < -tol:
                        worse += 1
                    else:
                        tie += 1
            ranks.append({
                "rank": ("Lowest", "Middle", "Highest")[r],
                "wins": wins,
                "beat": beat,
                "tie": tie,
                "worse": worse,
                "no_win": 15 - wins,
            })
        by_tol[tol_pt] = ranks

    rows = []
    for row in paper["rows"]:
        order = sorted(range(3), key=lambda i: row["unchanged"][i])
        rows.append({
            "model": row["model"],
            "task": row["task"],
            "targets": [
                {
                    "rank": ("Lowest", "Middle", "Highest")[r],
                    "original": row["initial"][idx] * 100.0,
                    "evolved": row["selected"][idx] * 100.0,
                    "no_edit": row["unchanged"][idx] * 100.0,
                }
                for r, idx in enumerate(order)
            ],
        })

    return {"example": example, "by_tol": by_tol, "rows": rows}


def frontier_metrics(data_dir: Path = DATA_DIR) -> dict:
    glass = _load("glass_editor.json", data_dir)
    glass_val = _load("glass_validation.json", data_dir)
    finscope = _load("finscope_transfer.json", data_dir)
    w_astra = _load("writing_astra.json", data_dir)
    w_qwen = _load("writing_qwen.json", data_dir)

    glass_methods = [
        ("starter", "Starter"),
        ("astra-first", "Astra 1st edit"),
        ("astra-original", "Original prompt"),
        ("astra-revised", "Self-revised prompt"),
        ("astra-random", "Random (raw)"),
        ("random-kept", "Random (deployed)"),
        ("human-simple", "Human packer"),
    ]
    glass_table = {
        split: {
            k: (glass[split]["selected"]["astra"]["random"] if k == "random-kept"
                else glass[split]["raw"][k])["utilization"]
            for k, _ in glass_methods
        }
        for split in ("B", "X")
    }
    glass_val_means = {
        k: sum(v["utility"] for v in entries.values()) / len(entries) * 100.0
        for k, entries in glass_val.items()
    }
    glass_qwen_test = {
        split: {
            "raw_revised": glass[split]["raw"]["qwen-revised"]["utilization"],
            "deployed_revised": glass[split]["selected"]["qwen"]["revised"]["utilization"],
        }
        for split in ("B", "X")
    }

    fs_a = finscope["summaries"]["astra"]
    fs_q = finscope["summaries"]["qwen"]
    finscope_table = {
        "astra": {
            "self_revised": fs_a["self_revised"]["mave_pct"],
            "fixed_revised": fs_a["fixed_revised"]["mave_pct"],
            "uniform_random": fs_a["uniform_random"]["mave_pct"],
        },
        "qwen": {
            "self_revised": fs_q["self_revised"]["mave_pct"],
            "fixed_revised": fs_q["fixed_revised"]["mave_pct"],
            "uniform_random": fs_q["uniform_random"]["mave_pct"],
        },
    }

    writing_table = {
        "astra": {
            "gen1_flags": w_astra["summaries"]["parent"]["any_hits_or_invalid"],
            "orig_flags": w_astra["summaries"]["fixed"]["any_hits_or_invalid"],
            "rev_flags": w_astra["summaries"]["recursive"]["any_hits_or_invalid"],
        },
        "qwen": {
            "orig_flags": w_qwen["summaries"]["fixed"]["any_hits_or_invalid"],
            "rev_flags": w_qwen["summaries"]["recursive"]["any_hits_or_invalid"],
        },
    }

    for model, data in (("astra", w_astra), ("qwen", w_qwen)):
        votes = data["quality"]["fixed"]
        writing_table[model].update(
            judge_wins=votes["wins"],
            judge_losses=votes["losses_or_missing"] - votes["missing"],
            judge_ties=votes["ties"],
            judge_missing=votes["missing"],
        )

    return {
        "glass_methods": glass_methods,
        "glass": glass_table,
        "glass_val": glass_val_means,
        "glass_qwen": glass_qwen_test,
        "finscope": finscope_table,
        "writing": writing_table,
    }


SWEEP_KEYS = (
    ("policy", "Hard negatives"),
    ("x2", "Dict ×2"),
    ("x1", "Dict ×1"),
    ("x0.5", "Dict ×0.5"),
    ("x0.25", "Dict ×0.25"),
    ("x0", "Spelling-only (×0)"),
    ("zero", "Zeroed 1 weight"),
    ("rand", "Random negatives"),
)


def bitext_metrics(data_dir: Path = DATA_DIR) -> dict:
    rep = _load("bitext_replication.json", data_dir)
    weights = _load("bitext_weights.json", data_dir)
    out = {
        "weights": {
            "hard_updated": weights["hard_rivals"]["updated_mean"],
            "hard_interrupted": weights["hard_rivals"]["interrupted_mean"],
            "random_updated": weights["random_rivals"]["updated_mean"],
            "random_interrupted": weights["random_rivals"]["interrupted_mean"],
        }
    }
    for task in ("tatoeba", "flores"):
        eff = rep[task]["effects"]
        sweep = {
            k: {
                "mean": eff[k]["all"],
                "by_lang": eff[k]["by_language"],
            }
            for k, _ in SWEEP_KEYS
        }
        out[task] = {
            "hard_mean": eff["policy"]["all"],
            "rand_mean": eff["rand"]["all"],
            "zero_mean": eff["zero"]["all"],
            "hard_by_lang": eff["policy"]["by_language"],
            "rand_by_lang": eff["rand"]["by_language"],
            "sweep": sweep,
        }
    return out


def compression_metrics(data_dir: Path = DATA_DIR) -> dict:
    res = _load("compression_results.json", data_dir)
    neon_p = res["neon"]["results"]["unique"]["policies"]
    qwen_p = res["qwen"]["results"]["unique"]["policies"]

    explore = {}
    states = {}
    slots = {}
    for model in ("neon", "qwen"):
        ex = _load(f"compression_{model}_explore.json", data_dir)
        arms = ex["arms"]
        idx_direct = arms.index(["direct_simple", 0])
        vals = np.array([ex["test"][f] for f in sorted(ex["test"])])  # (24, 12, 28)
        mean_bpb = vals.mean(axis=(0, 1))
        direct = float(mean_bpb[idx_direct])
        r_excess = [float((direct - mean_bpb[arms.index(["R", r])]) * 1000.0) for r in range(13)]
        s_excess = [float((direct - mean_bpb[arms.index(["simple", r])]) * 1000.0) for r in range(13)]
        explore[model] = {
            "random_counts": list(range(13)),
            "teacher_excess": r_excess,
            "simple_excess": s_excess,
        }
        tr = np.array(ex["training"])
        states[model] = {
            "r0_mean": float(tr[:, 0, 2].mean()),
            "r12_mean": float(tr[:, 12, 2].mean()),
        }
        recipe = json.loads(_load(f"compression_{model}_recipe.json", data_dir)["reply"])
        slots[model] = float(recipe["exploration"])

    return {
        "random_repairs_bpb": neon_p["random"]["mean"],
        "simple_first_bpb": neon_p["simple"]["mean"],
        "random_lessons_neon_bpb": neon_p["child_random"]["mean"],
        "random_lessons_qwen_bpb": qwen_p["child_random"]["mean"],
        "gemini_r_student_bpb": neon_p["child_R"]["mean"],
        "qwen_r_student_bpb": qwen_p["child_R"]["mean"],
        "explore": explore,
        "states": states,
        "recipe_exploration": slots,
    }


def runlength_metrics(data_dir: Path = DATA_DIR) -> dict:
    blind = _load("runlength_blind.json", data_dir)
    teacher = _load("runlength_teacher.json", data_dir)

    tr = blind["arms"]["target_refreshed"]
    tf = blind["arms"]["target_frozen"]
    return {
        "refreshed_uniform": tr["neutral_11_83"]["mean"] * 100.0,
        "frozen_uniform": tf["neutral_11_83"]["mean"] * 100.0,
        "refreshed_sticky": tr["sticky_11_83"]["mean"] * 100.0,
        "refreshed_boundary": tr["counterfactual_11_83"]["mean"] * 100.0,
        "crossed": {
            "00": teacher["00"]["neutral"]["mean"] * 100.0,
            "10": teacher["10"]["neutral"]["mean"] * 100.0,
            "01": teacher["01"]["neutral"]["mean"] * 100.0,
            "11": teacher["11"]["neutral"]["mean"] * 100.0,
        },
        "total_gain_pp": teacher["11-00"]["mean"] * 100.0,
        "label_gain_pp": teacher["01-00"]["mean"] * 100.0,
        "selection_gain_pp": teacher["11-01"]["mean"] * 100.0,
        "selection_ci95_pp": [x * 100.0 for x in teacher["11-01"]["seed_t95"]],
    }


def maze_metrics(data_dir: Path = DATA_DIR) -> dict:
    counts = _load("maze_official_counts.json", data_dir)
    parity = _load("maze_parity.json", data_dir)
    parity_parents = _load("maze_parity_by_parent.json", data_dir)
    yields = _load("maze_training_yields.json", data_dir)
    cover = _load("maze_cover.json", data_dir)
    transfer = _load("maze_cover_transfer.json", data_dir)
    blind = _load("maze_blind_repair.json", data_dir)

    totals = {}
    extrap = {}
    n_total = 0
    n_extrap = 0
    for seed, hops in counts.items():
        for key, cell in hops.items():
            hop = int(key.split("/")[1])
            n_total += cell["n"]
            if hop >= 28:
                n_extrap += cell["n"]
            for arm, hits in cell["hits"].items():
                totals[arm] = totals.get(arm, 0) + hits
                if hop >= 28:
                    extrap[arm] = extrap.get(arm, 0) + hits

    primary_families = ("odd_single", "six_edges", "chord_ring")
    blind_learned_primary = [
        sum(blind["hits"][f"learned-selected-{i}"][fam] for fam in primary_families)
        for i in range(3)
    ]
    blind_uniform_primary = [
        sum(blind["hits"][f"uniform-selected-{i}"][fam] for fam in primary_families)
        for i in range(3)
    ]
    blind_learned_long_odd_pct = (
        sum(blind["hits"][f"learned-selected-{i}"]["long_odd"] for i in range(3))
        / (3 * blind["per_family"])
        * 100.0
    )

    cover_panels = {
        "tree30_plus6": {
            "n": cover["original"]["n"],
            "original": cover["original"]["exact"],
            "random": cover["random"]["exact"],
            "parity": cover["parity"]["exact"],
        },
        "ring30_plus5": {
            "n": transfer["ring_five_chords"]["n"],
            **transfer["ring_five_chords"]["hits"],
        },
        "tree60_plus6": {
            "n": transfer["tree_six_edges"]["n"],
            **transfer["tree_six_edges"]["hits"],
        },
    }

    return {
        "n_total": n_total,
        "n_extrap": n_extrap,
        "totals": totals,
        "extrap": extrap,
        "yields": {
            arm: {
                "accepted": yields["arms"][arm]["accepted"],
                "candidates": yields["arms"][arm]["candidates"],
                "rate_pct": yields["arms"][arm]["accept_rate"] * 100.0,
            }
            for arm in ("refreshed", "frozen")
        },
        "parity": {
            "off_even": parity["off_even"]["hits"],
            "off_odd": parity["off_odd"]["hits"],
            "short_even": parity["short_even"]["hits"],
            "short_odd": parity["short_odd"]["hits"],
            "six_even": parity["six_even"]["hits"],
            "six_odd": parity["six_one_odd"]["hits"],
            "n": parity["off_even"]["n"],
        },
        "new_parents_odd": sorted(
            parity_parents["hits"][p]["six_one_odd"]
            for p in (str(i) for i in range(501, 509))
        ),
        "cover": cover_panels,
        "blind_learned_primary": blind_learned_primary,
        "blind_uniform_primary": blind_uniform_primary,
        "blind_primary_n": len(primary_families) * blind["per_family"],
        "blind_learned_long_odd_pct": blind_learned_long_odd_pct,
    }
