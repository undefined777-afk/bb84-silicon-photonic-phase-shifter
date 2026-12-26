import os
import sys
import shutil
import subprocess
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt

# Directory for convergence study results
output_dir = Path("results/validation")
output_dir.mkdir(parents=True, exist_ok=True)

# Change one simulation parameter at a time
cases = [
    ("baseline_128", 128, 4.0, 4.0),
    ("resolution_256", 256, 4.0, 4.0),
    ("larger_cell_128", 128, 5.0, 5.0)
]

results = []

# Preserve the original simulation outputs
backup_dir = output_dir / "original"
backup_dir.mkdir(exist_ok=True)

files_to_preserve = [
    "results/data/optical_mode_rib.npz",
    "electro_optical/aligned_maps.npz",
    "results/data/performance.npz",
    "results/figures/mpb_rib_mode.png",
    "results/figures/grid_alignment.png"
]

original_files = []

for filename in files_to_preserve:
    source = Path(filename)

    if source.exists():
        shutil.copy2(source, backup_dir / source.name)
        original_files.append(source)

try:
    for name, resolution, width, height in cases:

        print(f"\n{'=' * 60}")
        print(f"Running validation case: {name}")
        print(f"{'=' * 60}")

        case_dir = output_dir / name
        case_dir.mkdir(exist_ok=True)

        # Pass simulation settings to MPB
        env = os.environ.copy()

        env["MPB_RESOLUTION"] = str(resolution)
        env["MPB_WIDTH"] = str(width)
        env["MPB_HEIGHT"] = str(height)

        # Recalculate optical mode
        subprocess.run(
            [sys.executable, "optical/mpb_mode.py"],
            env=env,
            check=True
        )

        # Align electrical data with the new optical grid
        subprocess.run(
            [sys.executable, "electro_optical/grid_alignment.py"],
            check=True
        )

        # Recalculate electro-optical performance
        subprocess.run(
            [sys.executable, "electro_optical/performance.py"],
            check=True
        )

        # Extract performance metrics
        with np.load(
            "results/data/optical_mode_rib.npz"
        ) as optical:

            n_eff = float(optical["n_eff"])
            n_group = float(optical["n_group"])
            boundary_ratio = float(optical["boundary_ratio"])

        with np.load(
            "results/data/performance.npz"
        ) as performance:

            delta_neff = float(
                performance["delta_neff"][-1]
            )

            VpiL = float(performance["VpiL_Vcm"])

            loss_0V = float(
                performance["loss_db_cm"][0]
            )

            loss_1V = float(
                performance["loss_db_cm"][-1]
            )

            FOM = float(performance["FOM_VdB"])

        results.append({
            "case": name,
            "resolution": resolution,
            "n_eff": n_eff,
            "n_group": n_group,
            "delta_neff": delta_neff,
            "VpiL": VpiL,
            "loss_0V": loss_0V,
            "loss_1V": loss_1V,
            "FOM": FOM,
            "boundary_ratio": boundary_ratio
        })

        # Preserve outputs for this validation case
        for filename in files_to_preserve:
            source = Path(filename)

            if source.exists():
                shutil.copy2(
                    source,
                    case_dir / source.name
                )

finally:
    # Restore original outputs even if a test fails
    for source in original_files:
        shutil.copy2(
            backup_dir / source.name,
            source
        )

# Compare each case against the baseline
baseline = results[0]

metrics = [
    "n_eff",
    "n_group",
    "delta_neff",
    "VpiL",
    "loss_0V",
    "loss_1V",
    "FOM"
]


def percent_difference(value, reference):
    return 100 * abs(value - reference) / abs(reference)


print("\n--- Convergence Summary ---")

print(
    f"{'Case':<22}"
    f"{'neff':>12}"
    f"{'Delta neff':>15}"
    f"{'VpiL':>12}"
    f"{'Loss 0V':>12}"
)

for result in results:
    print(
        f"{result['case']:<22}"
        f"{result['n_eff']:>12.6f}"
        f"{result['delta_neff']:>15.6e}"
        f"{result['VpiL']:>12.6f}"
        f"{result['loss_0V']:>12.4f}"
    )

# Proposed numerical convergence tolerances in percent
tolerances = {
    "n_eff": 0.5,
    "n_group": 1.0,
    "delta_neff": 5.0,
    "VpiL": 5.0,
    "loss_0V": 5.0,
    "loss_1V": 5.0,
    "FOM": 5.0
}

all_passed = True

for result in results[1:]:

    print(f"\n--- {result['case']} ---")

    for metric in metrics:

        error = percent_difference(
            result[metric],
            baseline[metric]
        )

        passed = error <= tolerances[metric]
        all_passed = all_passed and passed

        status = "PASS" if passed else "REVIEW"

        print(
            f"{metric:<15}: "
            f"{error:8.4f}%  {status}"
        )

    print(
        f"Boundary field ratio: "
        f"{result['boundary_ratio']:.6e}"
    )

# Export convergence results
np.savez_compressed(
    output_dir / "convergence_summary.npz",
    cases=np.array([r["case"] for r in results]),
    resolution=np.array([r["resolution"] for r in results]),
    boundary_ratio=np.array(
        [r["boundary_ratio"] for r in results]
    ),
    **{
        metric: np.array([r[metric] for r in results])
        for metric in metrics
    }
)

# Visualize percentage differences
labels = [r["case"] for r in results[1:]]

fig, axes = plt.subplots(2, 2, figsize=(12, 8))

plot_metrics = [
    ("n_eff", "Effective Index"),
    ("delta_neff", "Effective Index Change"),
    ("VpiL", "Voltage-Length Product"),
    ("loss_0V", "Zero-Bias Optical Loss")
]

for ax, (metric, title) in zip(
    axes.ravel(), plot_metrics
):

    errors = [
        percent_difference(
            r[metric],
            baseline[metric]
        )
        for r in results[1:]
    ]

    ax.bar(labels, errors)

    ax.axhline(
        tolerances[metric],
        color="red",
        linestyle="--",
        label="Proposed tolerance"
    )

    ax.set_title(title)
    ax.set_ylabel("Difference from baseline (%)")
    ax.legend()
    ax.grid(axis="y", alpha=0.3)

fig.tight_layout()

fig.savefig(
    output_dir / "convergence_summary.png",
    dpi=300
)

plt.close(fig)

print("\n--- Final Validation Status ---")

if all_passed:
    print("PASS: All tested metrics within proposed tolerances.")
else:
    print("REVIEW: Some metrics require further convergence testing.")

print("Original simulation outputs restored.")
print(f"Validation results saved to {output_dir}")