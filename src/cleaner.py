# Purpose: Load and validate the Excel file
import pandas as pd
def load_data(filepath: str) -> pd.DataFrame:
    # ── Check 1: Can we open the file? ──────────────────────
    try:
        df = pd.read_excel(filepath)
    except FileNotFoundError:
        raise FileNotFoundError(f"❌ File not found: {filepath}")
    except Exception as e:
        raise ValueError(f"❌ Could not read Excel file. Reason: {e}")

    # ── Check 2: Is the file empty? ──────────────────────────
    if df.empty:
        raise ValueError("❌ The Excel file is empty. Please add expense data.")

    # ── Check 3: Are required columns present? ───────────────
    required_columns = {"Date", "Description", "Amount"}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f"❌ Missing required columns: {missing}")

    # ── All good — show a preview ────────────────────────────
    print(f"✅ File loaded successfully!")
    print(f"   Rows       : {len(df)}")
    print(f"   Columns    : {list(df.columns)}")
    print(f"\n📋 First 3 rows preview:")
    print(df.head(3).to_string())

    return df
def clean_data(df):
    print("\n🧹 Starting data cleaning...")
    report = {}
    report["original_rows"] = len(df)
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    bad_amounts = df["Amount"].isna().sum()
    report["removed_bad_amount"] = int(bad_amounts)
    df = df.dropna(subset=["Amount"])
    df = df[df["Amount"] > 0]
    print(f"   ✅ Amount column fixed  — removed {bad_amounts} bad rows")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    bad_dates = df["Date"].isna().sum()
    report["removed_bad_date"] = int(bad_dates)
    df = df.dropna(subset=["Date"])
    print(f"   ✅ Date column fixed    — removed {bad_dates} bad rows")
    df["Description"] = (
        df["Description"]
        .astype(str)
        .str.strip()
        .str.title()
    )
    if "Category" in df.columns:
        df["Category"] = (
            df["Category"]
            .astype(str)
            .str.strip()
            .replace({"Nan": "", "None": "", "nan": ""})
        )
    else:
        df["Category"] = ""
    if "Payment Method" not in df.columns:
        df["Payment Method"] = "Unknown"
    df["Payment Method"] = df["Payment Method"].fillna("Unknown")
    if "Notes" not in df.columns:
        df["Notes"] = ""
    df["Notes"] = df["Notes"].fillna("")
    print(f"   ✅ Text columns cleaned")
    df["Month"]       = df["Date"].dt.to_period("M").astype(str)
    df["Year"]        = df["Date"].dt.year
    df["Day_of_Week"] = df["Date"].dt.day_name()
    print(f"   ✅ Helper columns added — Month, Year, Day_of_Week")
    df = df.sort_values("Date").reset_index(drop=True)
    report["final_rows"]  = len(df)
    report["total_removed"] = report["original_rows"] - report["final_rows"]
    report["date_range"]  = (
        f"{df['Date'].min().date()} → {df['Date'].max().date()}"
    )
    before_dedup = len(df)

    df = df.drop_duplicates(
        subset=["Date", "Description", "Amount"],
        keep="first"
    )

    dupes_removed = before_dedup - len(df)
    report["duplicates_removed"] = dupes_removed

    print(f"   ✅ Duplicates removed   — {dupes_removed} duplicate rows dropped")


    return df, report