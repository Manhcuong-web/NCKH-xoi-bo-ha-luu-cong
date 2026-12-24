import importlib.util
from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"

# --- Shared measurement parameters (edit only here) ---
CHANNEL_WIDTH_CM = 70.0
SENSOR_SPACING_CM = 35.0
K_EDGE = 6
CHRONOLOGICAL = True
SHOW_PLOTS = True     # Set False if running many new files at once
SAVE_CSV = True
SKIP_EXISTING = True  # True: only process new files; False: re-run all files

# Map alternative sensor column names -> standard names expected by src/
CHANNEL_RENAME_MAP = {
    "Ch0_mm": "Location_1_mm",
    "Ch1_mm": "Location_2_mm",
    "Ch2_mm": "Location_3_mm",
    "Ch3_mm": "Location_4_mm",
}


def load_module(module_name, file_path):
    """Load a numeric-prefixed Python file (e.g., 01_check_data.py) without import errors."""
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not load module from: {file_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_raw_data(step1, data_path, chronological=True):
    """Load .txt via step1, and auto-detect delimiter + column mapping for .csv files."""
    if data_path.suffix.lower() == ".csv":
        df = pd.read_csv(data_path, sep=None, engine="python", encoding="utf-8-sig")
        df.columns = [str(c).strip() for c in df.columns]
        df = df.dropna(how="all")
        if chronological:
            df = df.iloc[::-1].reset_index(drop=True)
    else:
        df = step1.load_scan_data(data_path, chronological=chronological)
        df.columns = [str(c).strip() for c in df.columns]

    rename_needed = {
        old: new
        for old, new in CHANNEL_RENAME_MAP.items()
        if old in df.columns and new not in df.columns
    }
    if rename_needed:
        print(f"  [INFO] Mapped columns: {rename_needed}")
        df = df.rename(columns=rename_needed)

    for col in CHANNEL_RENAME_MAP.values():
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def main():
    src_dir = BASE_DIR / "src"

    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Data directory not found: {DATA_DIR}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    data_files = sorted(
        p for p in DATA_DIR.iterdir()
        if p.is_file() and p.suffix.lower() in {".txt", ".csv"}
    )

    if not data_files:
        raise FileNotFoundError(f"No .txt or .csv data files found in: {DATA_DIR}")

    step1 = load_module("check_data", src_dir / "01_check_data.py")
    step2 = load_module("plot_2d_profiles", src_dir / "02_plot_2d_profiles.py")
    step3 = load_module("plot_3d_model", src_dir / "03_plot_3d_model.py")

    processed_count = 0
    skipped_count = 0
    failed_files = []

    for data_path in data_files:
        stem = data_path.stem
        csv_out = OUTPUT_DIR / f"{stem}_detrended.csv" if SAVE_CSV else None
        fig_2d_out = OUTPUT_DIR / f"{stem}_profiles_2d_cm.png"
        fig_3d_out = OUTPUT_DIR / f"{stem}_bed_3d.png"

        all_exist = (
            fig_2d_out.exists()
            and fig_3d_out.exists()
            and (csv_out is None or csv_out.exists())
        )
        if SKIP_EXISTING and all_exist:
            print(f"[SKIP] Already processed: {data_path.name}")
            skipped_count += 1
            continue

        print(f"\n=== Processing: {data_path.name} ===")
        try:
            # Step 1: Load and validate raw data
            df_raw = load_raw_data(step1, data_path, chronological=CHRONOLOGICAL)
            step1.check_scan_data(df_raw, k_edge=K_EDGE)

            # Step 2: Detrend profiles, save cleaned CSV, and plot 2D cross-sections
            df_profiles = step2.plot_canal_profiles(
                data_path=data_path,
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
            step3.plot_3d_bed_model(
                result_df=df_profiles,
                title_name=data_path.name,
                save_path=fig_3d_out,
                sensor_spacing_cm=SENSOR_SPACING_CM,
                show_plot=SHOW_PLOTS,
            )
            processed_count += 1
        except Exception as exc:
            print(f"[ERROR] Failed to process {data_path.name}: {exc}")
            failed_files.append(data_path.name)

    print(
        f"\nDone! Processed: {processed_count} | "
        f"Skipped: {skipped_count} | Failed: {len(failed_files)}"
    )
    if failed_files:
        print("Failed files:", ", ".join(failed_files))


if __name__ == "__main__":
    main()