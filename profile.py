import pandas as pd

# Load the dataset
data = pd.read_csv('./data/auth_export.csv')

print(data.duplicated().sum())
print(data["status"].value_counts(dropna=False))

data["status_clean"] = data["status"].astype(str).str.strip().str.lower()

status_map = {
    "falied": "failed",
    "fail": "failed",
    "failure": "failed",
    "err": "failed",
    "ok": "success",
    "succeeded": "success",
    "nan": "unknown",
    "none": "unknown",
}

data["status_clean"] = data["status_clean"].replace(status_map)

allowed = {"success", "failed","locked", "unknown"}
data["status_clean"] = data["status_clean"].where(data["status_clean"].isin(allowed), "other")

parsed_ts = pd.to_datetime(data["timestamp"], errors='coerce')

failed_count = parsed_ts.isna().sum()
print(f"Number of failed timestamps: {failed_count} out of {len(parsed_ts)} total records.")

bad_timestamps = data.loc[parsed_ts.isna(), "timestamp"].value_counts(dropna=False)
print(bad_timestamps)