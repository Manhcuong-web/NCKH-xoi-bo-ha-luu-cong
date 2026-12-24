import importlib.util
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "Data_Scanning_test.txt"
OUTPUT_DIR = BASE_DIR / "outputs"

# --- Shared measurement parameters (edit only here) ---
CHANNEL_WIDTH_CM = 70.0
SENSOR_SPACING_CM = 35.0
K_EDGE = 6
CHRONOLOGICAL = True
SHOW_PLOTS = True
SAVE_CSV = True


def load_module(module_name, file_path):
    """Load a numeric-prefixed Python file (e.g., 01_check_data.py) without import errors."""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from: {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    src_dir = BASE_DIR / "src"
    stem = DATA_PATH.stem

    step1 = load_module("check_data", src_dir / "01_check_data.py")
    step2 = load_module("plot_2d_profiles", src_dir / "02_plot_2d_profiles.py")
    step3 = load_module("plot_3d_model", src_dir / "03_plot_3d_model.py")

    # Step 1: Load and validate raw data
    df_raw = step1.load_scan_data(DATA_PATH, chronological=CHRONOLOGICAL)
    step1.check_scan_data(df_raw, k_edge=K_EDGE)

    # Step 2: Detrend profiles, save cleaned CSV, and plot 2D cross-sections
    csv_out = OUTPUT_DIR / f"{stem}_detrended.csv" if SAVE_CSV else None
    fig_2d_out = OUTPUT_DIR / f"{stem}_profiles_2d_cm.png"
    df_profiles = step2.plot_canal_profiles(
        data_path=DATA_PATH,
        df=df_raw,
        save_path=fig_2d_out,
        csv_path=csv_out,
        k_edge=K_EDGE,
        channel_width_cm=CHANNEL_WIDTH_CM,
        sensor_spacing_cm=SENSOR_SPACING_CM,
        chronological=CHRONOLOGICAL,
        show_plot=SHOW_PLOTS,
    )

    # Step 3: Build 3D bed topography model from Step 2 output
    fig_3d_out = OUTPUT_DIR / f"{stem}_bed_3d.png"
    step3.plot_3d_bed_model(
        result_df=df_profiles,
        title_name=DATA_PATH.name,
        save_path=fig_3d_out,
        sensor_spacing_cm=SENSOR_SPACING_CM,
        show_plot=SHOW_PLOTS,
    )


if __name__ == "__main__":
    main()
