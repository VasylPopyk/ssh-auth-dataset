from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "data" / "auth_export.csv"
CLEAN_OUTPUT_FILE = BASE_DIR / "data" / "auth_cleaned.csv"
REJECTED_OUTPUT_FILE = BASE_DIR / "data" / "rejected_auth_rows.csv"

ALLOWED_STATUS = {"failed", "accepted"}


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (cleaned, rejected). Rejected rows carry a 'reason' column."""
    df = raw.copy()
    df["status"] = df["status"].astype("string").str.strip().str.lower()
    # Assumption: slash dates are day-first and naive times are UTC. Verify both.
    df["timestamp"] = pd.to_datetime(
        df["timestamp"], format="mixed", dayfirst=True, utc=True, errors="coerce"
    )
    df = df.drop_duplicates()

    reasons = pd.Series("", index=df.index)
    reasons[df["timestamp"].isna()] += "bad_timestamp;"
    reasons[df["src_ip"].isna()] += "missing_ip;"
    reasons[~df["status"].isin(ALLOWED_STATUS)] += "bad_status;"

    bad = reasons != ""
    return df[~bad].copy(), df[bad].assign(reason=reasons[bad]).copy()


def main() -> None:
    raw = pd.read_csv(INPUT_FILE, dtype={"src_ip": "string", "user": "string", "status": "string"})
    print(f"Raw rows:      {len(raw)}")
    cleaned, rejected = clean(raw)
    print(f"Cleaned rows:  {len(cleaned)}")
    print(f"Rejected rows: {len(rejected)}")
    print(rejected["reason"].value_counts().to_string() if not rejected.empty else "No rejects.")
    cleaned.to_csv(CLEAN_OUTPUT_FILE, index=False)
    rejected.to_csv(REJECTED_OUTPUT_FILE, index=False)


if __name__ == "__main__":
    main()