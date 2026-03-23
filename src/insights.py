# Purpose: Generate dynamic, data-driven financial insights
# Every insight is computed from real data — nothing is hardcoded
import pandas as pd


# ── Helper functions ─────────────────────────────────────────

def _inr(amount):
    """Format a number as Indian Rupee string."""
    return f"₹{amount:,.0f}"


def _pct_change(old, new):
    """Calculate % change between two values."""
    if old == 0:
        return 0.0
    return round((new - old) / old * 100, 1)


def _direction(value):
    """Return increased/decreased based on sign."""
    return "increased" if value > 0 else "decreased"


# ── Individual insight generators ────────────────────────────

def insight_overall_summary(df):
    """Total spend, transaction count, daily average."""
    total       = df["Amount"].sum()
    count       = len(df)
    days        = (df["Date"].max() - df["Date"].min()).days + 1
    daily_avg   = total / max(days, 1)

    return [
        f"💰 Total expenses: {_inr(total)} across {count} transactions.",
        f"📅 Period covered: {df['Date'].min().date()} to {df['Date'].max().date()} ({days} days).",
        f"📊 Daily average spend: {_inr(daily_avg)}.",
    ]


def insight_best_worst_month(monthly_df):
    """Which month had highest and lowest spend."""
    highest = monthly_df.loc[monthly_df["Total"].idxmax()]
    lowest  = monthly_df.loc[monthly_df["Total"].idxmin()]

    return [
        f"📈 Highest spending month: {highest['Month']} ({_inr(highest['Total'])}"
        f" across {int(highest['Num_Transactions'])} transactions).",

        f"📉 Lowest spending month: {lowest['Month']} ({_inr(lowest['Total'])}"
        f" across {int(lowest['Num_Transactions'])} transactions).",
    ]


def insight_monthly_trend(monthly_df):
    """Compare last two months — is spending going up or down?"""
    if len(monthly_df) < 2:
        return ["📊 Not enough months to compare trend."]

    last   = monthly_df.iloc[-1]
    prev   = monthly_df.iloc[-2]
    change = _pct_change(prev["Total"], last["Total"])
    dirn   = _direction(change)

    insight = (
        f"📊 Your total spending {dirn} by {abs(change)}% "
        f"from {prev['Month']} ({_inr(prev['Total'])}) "
        f"to {last['Month']} ({_inr(last['Total'])})."
    )

    # Add extra context based on direction
    if change > 20:
        insight += " ⚠️ That's a significant jump — check what changed."
    elif change < -20:
        insight += " ✅ Great improvement in spending control!"

    return [insight]


def insight_category_changes(monthly_df):
    """
    For each category — compare last two months.
    Only generate insight if change is more than 5%.
    """
    if len(monthly_df) < 2:
        return []

    insights = []
    last = monthly_df.iloc[-1]
    prev = monthly_df.iloc[-2]

    # Get only category columns (exclude summary columns)
    skip_cols = {"Month", "Total", "Num_Transactions", "Avg_Transaction"}
    categories = [c for c in monthly_df.columns if c not in skip_cols]

    for cat in categories:
        last_val = last.get(cat, 0)
        prev_val = prev.get(cat, 0)

        if prev_val == 0 and last_val == 0:
            continue

        change = _pct_change(prev_val, last_val)

        # Only mention if change is meaningful (>5%)
        if abs(change) < 5:
            continue

        dirn = _direction(change)
        icon = "📈" if change > 0 else "📉"

        insights.append(
            f"{icon} {cat} expenses {dirn} by {abs(change)}% "
            f"({_inr(prev_val)} → {_inr(last_val)}) "
            f"comparing {prev['Month']} to {last['Month']}."
        )

    return insights


def insight_top_category(category_df):
    """Which category dominates your spending?"""
    top = category_df.iloc[0]
    second = category_df.iloc[1] if len(category_df) > 1 else None

    insights = [
        f"🏆 Your biggest expense category is {top['Category']} "
        f"({_inr(top['Total_Spent'])}, {top['Pct_of_Total']}% of total spend)."
    ]

    if second is not None:
        insights.append(
            f"🥈 Second highest is {second['Category']} "
            f"({_inr(second['Total_Spent'])}, {second['Pct_of_Total']}%)."
        )

    return insights


def insight_top_merchant(df):
    """Most visited and most expensive merchant."""
    by_visits = df.groupby("Description")["Amount"].count()
    by_spend  = df.groupby("Description")["Amount"].sum()

    top_visit   = by_visits.idxmax()
    top_spend   = by_spend.idxmax()
    visit_count = int(by_visits.max())
    spend_total = by_spend.max()

    insights = [
        f"🛒 Most visited merchant: {top_visit} "
        f"({visit_count} transactions).",
    ]

    if top_spend != top_visit:
        insights.append(
            f"💸 Most expensive merchant: {top_spend} "
            f"(total {_inr(spend_total)})."
        )

    return insights


def insight_weekend_vs_weekday(df):
    """Do you spend more on weekends or weekdays?"""
    df = df.copy()
    df["is_weekend"] = df["Day_of_Week"].isin(["Saturday", "Sunday"])

    weekend_avg = df[df["is_weekend"]]["Amount"].mean()
    weekday_avg = df[~df["is_weekend"]]["Amount"].mean()

    if pd.isna(weekend_avg) or pd.isna(weekday_avg) or weekday_avg == 0:
        return []

    ratio = round(weekend_avg / weekday_avg, 2)
    more  = "more" if ratio > 1 else "less"

    return [
        f"📆 You spend {abs(ratio)}x {more} per transaction on weekends "
        f"vs weekdays (avg {_inr(weekend_avg)} vs {_inr(weekday_avg)})."
    ]


def insight_subscription_cost(df):
    """How much are subscriptions costing per month?"""
    subs = df[df["Category"] == "Subscriptions"]["Amount"].sum()
    months = df["Month"].nunique()

    if subs == 0:
        return ["📺 No subscription expenses found."]

    monthly_subs = round(subs / max(months, 1), 2)
    return [
        f"📺 You spent {_inr(subs)} on subscriptions "
        f"(avg {_inr(monthly_subs)}/month). "
        f"Consider auditing unused services."
    ]


def insight_investment_health(df, monthly_df):
    """Are you saving enough each month?"""
    insights = []
    months_below = 0

    for _, row in monthly_df.iterrows():
        total    = row.get("Total", 0)
        invested = row.get("Investments", 0)
        if total == 0:
            continue
        rate = invested / total * 100
        if rate < 20:
            months_below += 1

    total_months = len(monthly_df)

    if months_below == 0:
        insights.append(
            "💹 Excellent! You hit the 20% investment target every month."
        )
    else:
        insights.append(
            f"💰 You missed the 20% investment target in "
            f"{months_below} out of {total_months} months. "
            f"Try setting up an automatic SIP."
        )

    return insights

def insight_most_expensive_day(df):
    """Which day of week has highest and lowest average spend?"""

    # Calculate average spend for each day of week
    day_avg = df.groupby("Day_of_Week")["Amount"].mean().round(2)

    # Find most and least expensive days
    top_day     = day_avg.idxmax()
    cheapest_day = day_avg.idxmin()
    top_amt     = day_avg.max()
    cheap_amt   = day_avg.min()

    return [
        f"📅 Your most expensive day is {top_day} "
        f"(avg spend: {_inr(top_amt)} per transaction).",

        f"💚 Your cheapest day is {cheapest_day} "
        f"(avg spend: {_inr(cheap_amt)} per transaction).",
    ]
def insight_overspending_summary(alerts_df):
    """Summarize overspending alerts."""
    if alerts_df is None or alerts_df.empty:
        return ["✅ No overspending detected — great financial discipline!"]

    high   = len(alerts_df[alerts_df["Severity"] == "High"])
    medium = len(alerts_df[alerts_df["Severity"] == "Medium"])
    worst  = alerts_df.loc[alerts_df["Excess_Amount"].idxmax()]

    return [
        f"🚨 {high} High and {medium} Medium overspending alerts found.",
        f"⛔ Worst offender: {worst['Category']} in {worst['Month']} "
        f"— overspent by {_inr(worst['Excess_Amount'])} "
        f"({worst['Excess_Pct']}% over limit).",
    ]


# ── Master function — calls all insight generators ────────────

def generate_insights(df, monthly_df, category_df, alerts_df):
    """
    Runs all insight functions and returns a structured list.
    Each item = { "section": ..., "insight": ... }
    """
    print("\n💡 Generating insights...")

    all_insights = []

    def add(section, items):
        """Helper to add insights with section label."""
        for text in items:
            all_insights.append({
                "Section": section,
                "Insight": text
            })

    # ── Run all insight generators ───────────────────────────
    add("Overall Summary",     insight_overall_summary(df))
    add("Monthly Trends",      insight_best_worst_month(monthly_df))
    add("Monthly Trends",      insight_monthly_trend(monthly_df))
    add("Category Changes",    insight_category_changes(monthly_df))
    add("Top Categories",      insight_top_category(category_df))
    add("Merchant Analysis",   insight_top_merchant(df))
    add("Spending Behavior",   insight_weekend_vs_weekday(df))
    add("Spending Behavior",   insight_most_expensive_day(df))
    add("Subscriptions",       insight_subscription_cost(df))
    add("Investment Health",   insight_investment_health(df, monthly_df))
    add("Overspending",        insight_overspending_summary(alerts_df))

    print(f"   ✅ {len(all_insights)} insights generated")

    # ── Print all insights grouped by section ────────────────
    print("\n💡 Smart Insights:")
    current_section = ""
    for item in all_insights:
        if item["Section"] != current_section:
            current_section = item["Section"]
            print(f"\n   ── {current_section} ──")
        print(f"   {item['Insight']}")

    return all_insights