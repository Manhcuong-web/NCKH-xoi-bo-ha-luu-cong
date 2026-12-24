from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

SENSOR_CONFIG = [
    ("Location_1_mm", "#1976D2"),
    ("Location_2_mm", "#388E3C"),
    ("Location_3_mm", "#F57C00"),
    ("Location_4_mm", "#D32F2F"),
]


def _read_scan_file(data_path, chronological=True):
    """Fallback file reader when running 02_plot_2d_profiles.py standalone."""
    data_path = Path(data_path)
    if not data_path.exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")
    df = pd.read_csv(data_path, sep="\t", comment="#", encoding="utf-8-sig")
    df.columns = [str(c).strip() for c in df.columns]
    if chronological:
        df = df.iloc[::-1].reset_index(drop=True)
    return df


def _apply_plot_style():
    plt.rcParams["font.family"] = "serif"
    plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["axes.linewidth"] = 1.0


def detrend_profiles(
    df,
    k_edge=6,
    channel_width_cm=None,
    sensor_spacing_cm=35.0,
):
    """
    Apply two-end linear floodplain detrending (NaN-safe median) and invert elevation.
    Returns the cleaned DataFrame and sensor metadata for downstream 2D and 3D plotting.
    """
    n_pts = len(df)
    if n_pts < 2 * k_edge:
        raise ValueError(f"Not enough data points ({n_pts}) for k_edge={k_edge}.")

    s = np.linspace(0.0, 1.0, n_pts)
    if channel_width_cm is not None:
        x_vals = s * channel_width_cm
        x_label = "Lateral Position Across Canal $Y$ (cm)"
    else:
        x_vals = s
        x_label = "Normalized Lateral Position Across Canal $Y / B$ (-)"

    result_data = {}
    for meta_col in ("Date", "Time"):
        if meta_col in df.columns:
            result_data[meta_col] = df[meta_col].to_numpy()
    result_data["Y_norm"] = s
    if channel_width_cm is not None:
        result_data["Y_cm"] = x_vals

    result_df = pd.DataFrame(result_data)
    plotted_sensors = []

    for idx, (col, color) in enumerate(SENSOR_CONFIG):
        if col not in df.columns:
            continue

        h = pd.to_numeric(df[col], errors="coerce").to_numpy(dtype=float)
        left_slice = h[:k_edge]
        right_slice = h[-k_edge:]

        if np.all(np.isnan(left_slice)) or np.all(np.isnan(right_slice)):
            print(f"[Skipped] {col}: all {k_edge} points at the left or right bank are NaN.")
            continue

        h_left = np.nanmedian(left_slice)
        h_right = np.nanmedian(right_slice)
        h_baseline = h_left + s * (h_right - h_left)

        z_detrended = -(h - h_baseline)
        z_col = f"Z_{idx + 1}_mm"
        result_df[z_col] = z_detrended

        plotted_sensors.append({
            "index": idx + 1,
            "raw_col": col,
            "z_col": z_col,
            "x_pos_cm": idx * sensor_spacing_cm,
            "color": color,
        })

    if not plotted_sensors:
        raise ValueError("No valid sensor columns available to process.")

    return result_df, plotted_sensors, x_vals, x_label


def plot_canal_profiles(
    data_path,
    df=None,
    save_path=None,
    csv_path=None,
    k_edge=6,
    channel_width_cm=70.0,
    sensor_spacing_cm=35.0,
    chronological=True,
    show_plot=True,
):
    """
    Process a 4-sensor laser scanning file and plot all 2D cross-sectional bed profiles
    together (300 DPI, Times New Roman, layout='constrained' to avoid Matplotlib warnings).
    """
    data_path = Path(data_path)
    if df is None:
        df = _read_scan_file(data_path, chronological=chronological)

    _apply_plot_style()
    result_df, plotted_sensors, x_vals, x_label = detrend_profiles(
        df=df,
        k_edge=k_edge,
        channel_width_cm=channel_width_cm,
        sensor_spacing_cm=sensor_spacing_cm,
    )

    fig, ax = plt.subplots(figsize=(8.5, 5.0), layout="constrained")

    for info in plotted_sensors:
        z_detrended = result_df[info["z_col"]].to_numpy(dtype=float)
        label = f"Profile {info['index']} ($x = {info['x_pos_cm']:.0f}$ cm)"
        ax.plot(
            x_vals,
            z_detrended,
            label=label,
            color=info["color"],
            linewidth=1.8,
            alpha=0.9,
        )

    ax.axhline(
        0.0,
        color="gray",
        linestyle="--",
        linewidth=1.0,
        alpha=0.75,
        label="Floodplain Datum ($Z = 0$ mm)",
    )

    ax.set_title(
        f"Cross-Sectional Bed Profiles — {data_path.name}",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_xlabel(x_label, fontsize=11)
    ax.set_ylabel("Detrended Bed Elevation $Z$ (mm)", fontsize=11)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(frameon=True, fontsize=9.5, loc="lower left")

    if csv_path:
        csv_path = Path(csv_path)
        csv_path.parent.mkdir(parents=True, exist_ok=True)
        result_df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"Saved detrended CSV to: {csv_path}")

    if save_path:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"Saved 300 DPI 2D profile plot to: {save_path}")

    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return result_df


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    data_file = base_dir / "data" / "Data_Scanning_test.txt"
    plot_canal_profiles(
        data_path=data_file,
        save_path=base_dir / "outputs" / "Data_Scanning_test_profiles_2d_cm.png",
        csv_path=base_dir / "outputs" / "Data_Scanning_test_detrended.csv",
        k_edge=6,
        channel_width_cm=70.0,
        sensor_spacing_cm=35.0,
    )
