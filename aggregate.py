import pandas as pd

INPUT_FILE = "./data/auth_cleaned.csv"
OUTPUT_FILE = "./data/dataset_hourly.csv"


def main() -> None:
    df = pd.read_csv(INPUT_FILE)
    print(f"[Start] Loaded {len(df)} clean rows from {INPUT_FILE}")

    # 1. Ensure UTC datetime and floor timestamps to the hour
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    df["hour"] = df["timestamp"].dt.floor("h")

    # 2. Aggregate event_count per (hour, src_ip, status)
    status_counts = (
        df.groupby(["hour", "src_ip", "status"], as_index=False)
        .size()
        .rename(columns={"size": "event_count"})
    )

    # 3. Aggregate unique_users per (hour, src_ip) across all attempts in that hour
    ip_hourly_users = (
        df.groupby(["hour", "src_ip"], as_index=False)
        .agg(unique_users=("user", "nunique"))
    )

    # 4. Merge so unique_users reflects total distinct usernames attempted by that IP in that hour
    hourly = status_counts.merge(
        ip_hourly_users, on=["hour", "src_ip"], how="left"
    )

    # 5. Enforce exact column order and sort rules
    hourly = hourly[["hour", "src_ip", "status", "event_count", "unique_users"]]
    hourly = hourly.sort_values(
        by=["hour", "event_count"], ascending=[True, False]
    ).reset_index(drop=True)

    # Save to CSV
    hourly.to_csv(OUTPUT_FILE, index=False)
    print(f"[Done] Saved {len(hourly)} aggregated rows to {OUTPUT_FILE}")
    print("\nPreview of top 5 rows:")
    print(hourly.head())


if __name__ == "__main__":
    main()