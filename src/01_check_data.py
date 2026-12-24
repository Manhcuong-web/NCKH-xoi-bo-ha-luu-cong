from pathlib import Path
import numpy as np
import pandas as pd

SENSOR_COLS = [
    "Location_1_mm",
    "Location_2_mm",
    "Location_3_mm",
    "Location_4_mm",
]


def load_scan_data(data_path, chronological=True):
    """Read a tab-separated laser scanning file and normalize column names."""
    data_path = Path(data_path)
    if not data_path.exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")

    df = pd.read_csv(
        data_path,
        sep="\t",
        comment="#",
        encoding="utf-8-sig",
    )
    df.columns = [str(c).strip() for c in df.columns]

    if chronological:
        df = df.iloc[::-1].reset_index(drop=True)

    for col in SENSOR_COLS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    return df


def check_scan_data(df, k_edge=6, sensor_cols=SENSOR_COLS):
    """Validate column structure, missing values (NaN), and k_edge bank regions."""
    n_pts = len(df)
    print(f"=== DATA QUALITY CHECK ({n_pts} rows) ===")

    meta_cols = [c for c in ("Date", "Time") if c in df.columns]
    missing_meta = [c for c in ("Date", "Time") if c not in df.columns]
    print(f"Timestamp columns found: {meta_cols or 'None'}")
    if missing_meta:
        print(f"  [Note] Missing columns: {missing_meta} (processing and plotting can still continue)")

    if n_pts < 2 * k_edge:
        raise ValueError(
            f"Not enough data points ({n_pts}) for k_edge={k_edge} (minimum required: {2 * k_edge})."
        )

    available_sensors = [c for c in sensor_cols if c in df.columns]
    missing_sensors = [c for c in sensor_cols if c not in df.columns]

    if not available_sensors:
        raise ValueError(f"No sensor columns found from {sensor_cols}.")
    if missing_sensors:
        print(f"  [Warning] Missing sensor columns: {missing_sensors}")

    summary = []
    for col in available_sensors:
        arr = df[col].to_numpy(dtype=float)
        n_nan = int(np.isnan(arr).sum())
        left_valid = int(np.sum(~np.isnan(arr[:k_edge])))
        right_valid = int(np.sum(~np.isnan(arr[-k_edge:])))
        valid = arr[~np.isnan(arr)]

        status = "OK"
        if left_valid == 0 or right_valid == 0:
            status = "EDGE ERROR (all-NaN)"
        elif n_nan > 0:
            status = "Has NaN"

        summary.append({
            "Sensor": col,
            "Valid": len(valid),
            "NaN": n_nan,
            "LeftEdgeOK": f"{left_valid}/{k_edge}",
            "RightEdgeOK": f"{right_valid}/{k_edge}",
            "Min_mm": round(float(np.min(valid)), 2) if len(valid) else np.nan,
            "Max_mm": round(float(np.max(valid)), 2) if len(valid) else np.nan,
            "Status": status,
        })

    report_df = pd.DataFrame(summary)
    print(report_df.to_string(index=False))
    return report_df


if __name__ == "__main__":
    base_dir = Path(__file__).resolve().parent.parent
    sample_file = base_dir / "data" / "Data_Scanning_test.txt"
    raw_df = load_scan_data(sample_file, chronological=True)
    check_scan_data(raw_df, k_edge=6)
