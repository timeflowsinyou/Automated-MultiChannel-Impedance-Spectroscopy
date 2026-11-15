"""Reproduce the example spectrum without smoothing or interpolation."""
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "examples" / "no_load_measurements.csv"
OUTPUT = ROOT / "media" / "no_load_impedance_spectrum.png"

df = pd.read_csv(DATA)
required = {"frequency_hz", "master_node", "slave_node",
            "impedance_magnitude_ohm", "phase_deg"}
missing = required - set(df.columns)
if missing:
    raise ValueError(f"missing columns: {sorted(missing)}")

plt.style.use("seaborn-v0_8-whitegrid")
fig, axes = plt.subplots(
    2,
    1,
    figsize=(7.0, 6.0),
    sharex=True,
    constrained_layout=True,
)
for (master, slave), group in df.groupby(["master_node", "slave_node"], sort=False):
    group = group.sort_values("frequency_hz")
    label = f"Nodes ({master}, {slave})"
    axes[0].plot(group.frequency_hz, group.impedance_magnitude_ohm / 1000,
                 marker="o", ms=4.5, linewidth=1.6, label=label)
    axes[1].plot(group.frequency_hz, group.phase_deg, marker="o", ms=4.5,
                 linewidth=1.6, label=label)
for ax in axes:
    ax.set_xscale("log")
    ax.grid(True, which="both", linewidth=0.6, alpha=0.55)
axes[1].set_xlabel("Frequency (Hz)")
axes[0].set_ylabel(r"$|Z|$ (kΩ)")
axes[1].set_ylabel("Phase (°)")
axes[0].set_title("(a) Impedance magnitude", loc="left", fontsize=11)
axes[1].set_title("(b) Impedance phase", loc="left", fontsize=11)
axes[0].legend(frameon=True, fontsize=8, ncols=3, loc="upper right")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
fig.savefig(OUTPUT, dpi=300, facecolor="white")
plt.close(fig)
print(OUTPUT)
