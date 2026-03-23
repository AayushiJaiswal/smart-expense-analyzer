# Purpose: Detect overspending per category per month
import pandas as pd

# ── Safe spending thresholds ─────────────────────────────────
# These are % of your total monthly spend
# Example: Food = 0.25 means food should be max 25% of monthly spend

THRESHOLDS = {
    "Food":           0.25,
    "Shopping":       0.20,
    "Entertainment":  0.10,
    "Subscriptions":  0.08,
    "Travel":         0.20,
    "Health":         0.15,
    "Bills":          0.20,
    "Rent":           0.50,
    "Education":      0.15,
    "Investments":    0.40,
    "Miscellaneous":  0.10,
}


def detect_overspending(monthly_df):
    """
    Checks each month × category combination.
    Flags any that exceed the defined threshold.

    Returns a DataFrame of alerts with:
    - Month, Category, Amount Spent
    - Threshold, Excess amount
    - Severity: High or Medium
    """

    print("\n🚨 Running overspending detection...")
    alerts = []

    for _, row in monthly_df.iterrows():
        month       = row["Month"]
        total_spend = row.get("Total", 0)

        # Skip months with no spend
        if total_spend == 0:
            continue

        for category, threshold_pct in THRESHOLDS.items():

            # Get this category's spend for this month
            cat_spend = row.get(category, 0)

            # Skip if nothing spent in this category
            if cat_spend == 0:
                continue

            # Calculate what % of monthly spend this category is
            actual_pct = cat_spend / total_spend

            # Check if it exceeds threshold
            if actual_pct > threshold_pct:
                safe_limit  = round(total_spend * threshold_pct, 2)
                excess_amt  = round(cat_spend - safe_limit, 2)
                excess_pct  = round((actual_pct - threshold_pct) * 100, 1)

                # Severity: High if exceeded by >50%, else Medium
                if actual_pct > threshold_pct * 1.5:
                    severity = "High"
                else:
                    severity = "Medium"

                alerts.append({
                    "Month":          month,
                    "Category":       category,
                    "Amount_Spent":   round(cat_spend, 2),
                    "Safe_Limit":     safe_limit,
                    "Excess_Amount":  excess_amt,
                    "Actual_Pct":     round(actual_pct * 100, 1),
                    "Threshold_Pct":  round(threshold_pct * 100, 1),
                    "Excess_Pct":     excess_pct,
                    "Severity":       severity,
                })

    alerts_df = pd.DataFrame(alerts)

    if alerts_df.empty:
        print("   ✅ No overspending detected!")
        return alerts_df

    # Sort by severity then excess amount
    severity_order = {"High": 0, "Medium": 1}
    alerts_df["_sort"] = alerts_df["Severity"].map(severity_order)
    alerts_df.sort_values(
        ["_sort", "Excess_Amount"],
        ascending=[True, False],
        inplace=True
    )
    alerts_df.drop(columns=["_sort"], inplace=True)
    alerts_df.reset_index(drop=True, inplace=True)

    # ── Print summary ────────────────────────────────────────
    high_count   = len(alerts_df[alerts_df["Severity"] == "High"])
    medium_count = len(alerts_df[alerts_df["Severity"] == "Medium"])

    print(f"   🔴 High severity alerts   : {high_count}")
    print(f"   🟡 Medium severity alerts : {medium_count}")
    print(f"   📊 Total alerts           : {len(alerts_df)}")

    print("\n⚠️  Overspending Alerts:")
    for _, row in alerts_df.iterrows():
        icon = "🔴" if row["Severity"] == "High" else "🟡"
        print(f"   {icon} [{row['Month']}] {row['Category']:<16}"
              f" Spent ₹{row['Amount_Spent']:>8,.0f}"
              f" | Limit ₹{row['Safe_Limit']:>8,.0f}"
              f" | Over by ₹{row['Excess_Amount']:>7,.0f}"
              f" ({row['Excess_Pct']}%)"
              f" [{row['Severity']}]")
        return alerts_df
def check_investment_rate(monthly_df):
    print("\n💰 Checking investment rate...")
    for _, row in monthly_df.iterrows():
        total    = row.get("Total", 0)
        invested = row.get("Investments", 0)
        if total == 0:
            continue
        rate = invested / total * 100
        if rate < 20:
            print(f"   ⚠️  [{row['Month']}] Only {rate:.1f}% invested"
                  f" (recommended: 20%)")

  