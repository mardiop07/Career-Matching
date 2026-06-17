# reporting/project.py
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from evidently import Report
from evidently.presets import DataDriftPreset


def load_ref(ref_path: Path) -> pd.DataFrame:
    df = pd.read_csv(ref_path)

    # On ne garde que les features numériques f_*
    feature_cols = [c for c in df.columns if c.startswith("f_")]
    if not feature_cols:
        raise ValueError("Aucune colonne 'f_*' trouvée dans ref_data.csv")

    return df[feature_cols].copy()


def make_current_from_ref(
    ref: pd.DataFrame,
    current_size: int = 30,
    seed: int = 42,
    add_noise: bool = True,
    noise_std: float = 0.02,
    shift_cosine: bool = True,
    cosine_col: str = "f_768",
    cosine_shift: float = -0.10,
) -> pd.DataFrame:
    """
    Simulation de données 'production' :
    - on échantillonne une partie du ref
    - on ajoute un petit bruit (drift léger sur embeddings)
    - option : on décale un peu la feature cosine (drift plus visible)
    """
    rng = np.random.default_rng(seed)

    n = min(current_size, len(ref))
    cur = ref.sample(n=n, random_state=seed).reset_index(drop=True)

    if add_noise:
        noise = rng.normal(loc=0.0, scale=noise_std, size=cur.shape)
        cur = cur + noise

    if shift_cosine and cosine_col in cur.columns:
        cur[cosine_col] = cur[cosine_col] + cosine_shift

    return cur


def main():
    parser = argparse.ArgumentParser(description="Generate Evidently drift report (Sonia - Monitoring)")
    parser.add_argument("--ref", default="data/ref_data.csv", help="Path to reference CSV (ref_data.csv)")
    parser.add_argument("--out", default="reporting/reports/drift_report.html", help="Output HTML report path")
    parser.add_argument("--current-size", type=int, default=30, help="How many rows in simulated current dataset")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args()

    ref_path = Path(args.ref)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    ref = load_ref(ref_path)
    cur = make_current_from_ref(ref, current_size=args.current_size, seed=args.seed)

    # Drift + Data Quality
    report = Report(metrics=[
        DataDriftPreset(),
    ])

    my_eval = report.run(cur, ref)

    # Export HTML (Evidently supporte save_html sur l'objet report après run)
    my_eval.save_html(str(out_path))
    print(f"[OK] Drift report generated: {out_path.resolve()}")


if __name__ == "__main__":
    main()
