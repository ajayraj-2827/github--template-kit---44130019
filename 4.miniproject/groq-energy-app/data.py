"""All calculations are done here with pandas (not by the AI)."""
from pathlib import Path

import pandas as pd

COLUMNS = ["date", "house_id", "kwh_used", "ac_hours", "occupants", "avg_temp_c"]
NUMERIC = ["kwh_used", "ac_hours", "occupants", "avg_temp_c"]
DEFAULT_CSV = Path(__file__).resolve().parent / "energy_usage.csv"


def load_data(source=DEFAULT_CSV) -> pd.DataFrame:
    df = pd.read_csv(source)
    missing = [c for c in COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")
    if df.empty:
        raise ValueError("The CSV has no data rows.")
    if df[COLUMNS].isna().any().any():
        raise ValueError("The CSV has empty values.")
    df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="raise")
    for column in NUMERIC:
        df[column] = pd.to_numeric(df[column], errors="raise")
    if (df[["kwh_used", "ac_hours", "occupants"]] < 0).any().any():
        raise ValueError("kwh_used, ac_hours and occupants cannot be negative.")
    if df.duplicated(["date", "house_id"]).any():
        raise ValueError("Duplicate (date, house_id) rows found.")
    return df


def household_report(df: pd.DataFrame) -> pd.DataFrame:
    report = df.groupby("house_id").agg(
        total_kwh=("kwh_used", "sum"),
        avg_daily_kwh=("kwh_used", "mean"),
        avg_ac_hours=("ac_hours", "mean"),
        avg_occupants=("occupants", "mean"),
        person_days=("occupants", "sum"),
    )
    report["kwh_per_person"] = report["total_kwh"] / report["person_days"]
    return report.drop(columns="person_days").sort_values("total_kwh", ascending=False).round(2)


def correlations(df: pd.DataFrame) -> dict:
    result = df[NUMERIC].corr()["kwh_used"].drop("kwh_used").round(2)
    # A constant column has no correlation (NaN), so report it as None.
    return {k: (None if pd.isna(v) else float(v)) for k, v in result.items()}


def summary(df: pd.DataFrame) -> dict:
    peak = df.loc[df["kwh_used"].idxmax()]
    weekend = df["date"].dt.dayofweek >= 5

    def mean_or_none(values):
        return None if values.empty else round(float(values.mean()), 2)

    return {
        "rows": len(df),
        "households": int(df["house_id"].nunique()),
        "start_date": df["date"].min().date().isoformat(),
        "end_date": df["date"].max().date().isoformat(),
        "total_kwh": round(float(df["kwh_used"].sum()), 2),
        "peak_day": {
            "date": peak["date"].date().isoformat(),
            "house_id": str(peak["house_id"]),
            "kwh_used": float(peak["kwh_used"]),
        },
        "weekday_avg_kwh": mean_or_none(df.loc[~weekend, "kwh_used"]),
        "weekend_avg_kwh": mean_or_none(df.loc[weekend, "kwh_used"]),
        "correlation_with_kwh": correlations(df),
    }
