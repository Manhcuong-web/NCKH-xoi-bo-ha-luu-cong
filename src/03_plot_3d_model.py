from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap


def _apply_plot_style():
    plt.rcParams["font.family"] = "serif"
    plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]
    plt.rcParams["mathtext.fontset"] = "stix"
    plt.rcParams["axes.linewidth"] = 0.9


def _fill_row_nans(vals, axis_coords):
    """Linearly interpolate isolated NaN values within a single cross-section."""
    valid = ~np.isnan(vals)
    if np.all(valid):
        return vals
    if not np.any(valid):
        raise ValueError(
            "A cross-section contains only NaN values and cannot be plotted in 3D."
        )
    return np.interp(axis_coords, axis_coords[valid], vals[valid])


def _get_report_colormap():
    """Custom colormap: dark purple-blue (low/scour) -> yellow -> dark red (high)."""
    colors = [
        "#2b1a5a",  # lowest (dark purple-blue)
        "#4c68c9",  # blue
        "#7ab8e8",  # light blue
        "#f7f4dc",  # pale neutral
        "#f9d648",  # yellow
        "#e86a2c",  # orange-red
        "#8f1f1f",  # highest (dark red-brown)
    ]
    return LinearSegmentedColormap.from_list("bed_report_cmap", colors, N=256)


def plot_3d_bed_model(
    result_df,
    title_name="a) Before Run",
    save_path=None,
    sensor_spacing_cm=35.0,
    nx_grid=120,
    elev=44,
    azim=-118,
    show_plot=True,
):
    """
    Build a 3D channel bed surface with a horizontal colorbar below the plot
    and black measured cross-section lines overlaid on the surface.
    """
    z_cols = sorted(
        [c for c in result_df.columns if c.startswith("Z_") and c.endswith("_mm")],
        key=lambda c: int(c.split("_")[1]),
    )
    if len(z_cols) < 2:
        raise ValueError(
            f"At least 2 cross-sections (Z_*_mm) are required for a 3D surface; found: {z_cols}"
        )

    if "Y_cm" in result_df.columns:
        y_vals = result_df["Y_cm"].to_numpy(dtype=float)
        y_label = "Lateral Position $Y$ (cm)"
    elif "Y_norm" in result_df.columns:
        y_vals = result_df["Y_norm"].to_numpy(dtype=float)
        y_label = "Normalized Position $Y / B$ (-)"
    else:
        raise KeyError("result_df must contain either a 'Y_cm' or 'Y_norm' column.")

    sensor_indices = [int(c.split("_")[1]) - 1 for c in z_cols]
    x_raw = np.array([idx * sensor_spacing_cm for idx in sensor_indices], dtype=float)

    # Measured elevation matrix: shape (n_profiles, n_lateral_points)
    z_raw = np.vstack([
        _fill_row_nans(result_df[c].to_numpy(dtype=float), y_vals)
        for c in z_cols
    ])

    # Interpolate longitudinally along X for a smooth 3D surface
    x_grid = np.linspace(x_raw[0], x_raw[-1], nx_grid)
    z_grid = np.empty((nx_grid, len(y_vals)), dtype=float)
    for j in range(len(y_vals)):
        z_grid[:, j] = np.interp(x_grid, x_raw, z_raw[:, j])

    X_mesh, Y_mesh = np.meshgrid(x_grid, y_vals, indexing="ij")

    _apply_plot_style()
    fig = plt.figure(figsize=(8.0, 6.8), dpi=120)
    ax = fig.add_subplot(111, projection="3d")

    cmap = _get_report_colormap()

    # Plot smooth 3D surface
    surf = ax.plot_surface(
        X_mesh,
        Y_mesh,
        z_grid,
        cmap=cmap,
        edgecolor="none",
        alpha=1.0,
        antialiased=True,
        rcount=120,
        ccount=120,
        shade=True,
    )

    # Lift black profile lines slightly so they stay visible above the surface
    z_span = float(np.max(z_grid) - np.min(z_grid))
    z_lift = 0.005 * max(z_span, 1.0)
    for x_pos, z_profile in zip(x_raw, z_raw):
        ax.plot(
            np.full_like(y_vals, x_pos),
            y_vals,
            z_profile + z_lift,
            color="#111111",
            linewidth=1.2,
            zorder=10,
        )

    # Hide background panes and grid lines for a clean report-style figure
    ax.xaxis.pane.fill = False
    ax.yaxis.pane.fill = False
    ax.zaxis.pane.fill = False
    ax.xaxis.pane.set_edgecolor("none")
    ax.yaxis.pane.set_edgecolor("none")
    ax.zaxis.pane.set_edgecolor("none")
    ax.grid(False)

    # Axes ticks, labels, and aspect ratio
    ax.set_xticks(x_raw)
    ax.set_xlabel("Distance from Structure $X$ (cm)", fontsize=10, labelpad=10)
    ax.set_ylabel(y_label, fontsize=10, labelpad=8)
    ax.set_zlabel("Elevation $Z$ (mm)", fontsize=10, labelpad=6)
    ax.set_box_aspect((1.55, 1.0, 0.42))
    ax.view_init(elev=elev, azim=azim)

    # Left-aligned bold title
    ax.set_title(title_name, fontsize=12, fontweight="bold", loc="left", pad=8)

    # Horizontal colorbar below the plot
    cbar = fig.colorbar(
        surf,
        ax=ax,
        orientation="horizontal",
        shrink=0.72,
        aspect=32,
        pad=0.06,
    )
    cbar.set_label("Bed Elevation Relative to Reference (mm)", fontsize=10, labelpad=6)
    cbar.ax.tick_params(labelsize=9)

    if save_path:
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(save_path, dpi=300, bbox_inches="tight")
        print(f"Saved 300 DPI 3D model to: {save_path}")

    if show_plot:
        plt.show()
    else:
        plt.close(fig)

    return fig, ax


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    csv_file = base_dir / "outputs" / "Data_Scanning_test_detrended.csv"
    if not csv_file.exists():
        raise FileNotFoundError(
            f"Missing {csv_file}. Run main.py or 02_plot_2d_profiles.py first."
        )
    df_clean = pd.read_csv(csv_file)
    plot_3d_bed_model(
        result_df=df_clean,
        title_name="a) Before Run",
        save_path=base_dir / "outputs" / "Data_Scanning_test_bed_3d.png",
        sensor_spacing_cm=35.0,
    )