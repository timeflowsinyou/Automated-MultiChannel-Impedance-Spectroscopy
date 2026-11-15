"""Extract the publication-review example from an original acquisition TSV.

The source path is deliberately supplied by the reviewer and is never modified.
"""
import argparse
import math
from pathlib import Path
import pandas as pd

SELECTED_PAIRS = [
    (2, 3),
    (2, 7),
    (2, 9),
]
SELECTED_PAIR_LABELS = {f"{master}-{slave}" for master, slave in SELECTED_PAIRS}

parser = argparse.ArgumentParser()
parser.add_argument("source", type=Path)
parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1]
                    / "examples" / "no_load_measurements.csv")
args = parser.parse_args()
source = pd.read_csv(args.source, sep="\t")
rows = source[(source["Condition"] == "noloads") &
              (source["Status"] == "OK") &
              source["Pair"].isin(SELECTED_PAIR_LABELS)].copy()
if len(rows) != 30:
    raise ValueError(f"expected 30 selected records, found {len(rows)}")
nodes = rows["Pair"].str.split("-", expand=True).astype(int)
phase = rows["Phase (rad)"].astype(float)
magnitude = rows["Impedance (Ohm)"].astype(float)
result = pd.DataFrame({
    "frequency_hz": rows["Actual Frequency (Hz)"].astype(float),
    "master_node": nodes[0],
    "slave_node": nodes[1],
    "impedance_real_ohm": magnitude * phase.map(math.cos),
    "impedance_imag_ohm": magnitude * phase.map(math.sin),
    "impedance_magnitude_ohm": magnitude,
    "phase_deg": rows["Phase (deg)"].astype(float),
})
pair_order = {pair: index for index, pair in enumerate(SELECTED_PAIRS)}
result["_pair_order"] = [pair_order[pair] for pair in
                         zip(result["master_node"], result["slave_node"])]
result = (result.sort_values(["_pair_order", "frequency_hz"])
                .drop(columns="_pair_order"))
args.output.parent.mkdir(parents=True, exist_ok=True)
result.to_csv(args.output, index=False, float_format="%.10g")
print(args.output)
