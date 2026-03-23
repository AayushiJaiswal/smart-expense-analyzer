# src/analyzer.py
# Purpose: Perform all analysis on cleaned + categorized data

import pandas as pd


def monthly_summary(df):
    """
    Creates a month × category pivot table.
    Each row = one month.
    Each column = one category's total spend.
    Also adds Total and transaction count columns.
    """

    # Pivot: rows=Month, columns=Category, values=sum of Amount
    pivot = df.pivot_table(
        index="Month",
        columns="Category",
        values="Amount",
        aggfunc="sum",
        fill_value=0        # empty cells = 0, not NaN
    )

    # Add summary columns
    pivot["Total"]            = pivot.sum(axis=1)
    pivot["Num_Transactions"] = df.groupby("Month")["Amount"].count()
    pivot["Avg_Transaction"]  = (
        pivot["Total"] / pivot["Num_Transactions"]
    ).round(2)

    pivot.reset_index(inplace=True)
    return pivot


def category_summary(df):
    """
    Overall spend breakdown by category.
    Shows total, count, average, min, max, and % share.
    """

    summary = df.groupby("Category").agg(
        Total_Spent     = ("Amount", "sum"),
        Num_Transactions= ("Amount", "count"),
        Avg_Transaction = ("Amount", "mean"),
        Max_Transaction = ("Amount", "max"),
        Min_Transaction = ("Amount", "min"),
    ).round(2)

    # Add percentage of total spend
    total = summary["Total_Spent"].sum()
    summary["Pct_of_Total"] = (
        summary["Total_Spent"] / total * 100
    ).round(2)

    # Sort by highest spend first
    summary.sort_values("Total_Spent", ascending=False, inplace=True)
    summary.reset_index(inplace=True)

    return summary


def weekly_summary(df):
    """
    Total spend per week number (1-52).
    Useful for spotting expensive weeks.
    """

    df = df.copy()
    df["Week"] = df["Date"].dt.isocalendar().week.astype(int)

    weekly = df.groupby(["Year", "Week"]).agg(
        Total_Spent     = ("Amount", "sum"),
        Num_Transactions= ("Amount", "count"),
    ).round(2)

    weekly.reset_index(inplace=True)
    return weekly


def payment_summary(df):
    """
    Breakdown of spend by payment method.
    Shows which method (UPI/Card/Cash) is used most.
    """

    pay = df.groupby("Payment Method").agg(
        Total_Spent     = ("Amount", "sum"),
        Num_Transactions= ("Amount", "count"),
    ).round(2)

    total = pay["Total_Spent"].sum()
    pay["Pct_of_Total"] = (
        pay["Total_Spent"] / total * 100
    ).round(2)

    pay.sort_values("Total_Spent", ascending=False, inplace=True)
    pay.reset_index(inplace=True)
    return pay


def top_merchants(df, n=10):
    """
    Top N merchants by total spend.
    Helps identify where most money actually goes.
    """

    merchants = df.groupby("Description").agg(
        Total_Spent     = ("Amount", "sum"),
        Num_Transactions= ("Amount", "count"),
        Avg_Transaction = ("Amount", "mean"),
    ).round(2)

    merchants.sort_values("Total_Spent", ascending=False, inplace=True)
    merchants.reset_index(inplace=True)
    return merchants.head(n)


def print_analysis_summary(monthly_df, category_df, payment_df, merchant_df):
    """
    Prints a readable summary of all analysis results.
    """

    print("\n📅 Monthly Spend (Top 3 months):")
    top_months = monthly_df.nlargest(3, "Total")[["Month", "Total"]]
    for _, row in top_months.iterrows():
        print(f"   {row['Month']}  →  ₹{row['Total']:,.2f}")

    print("\n🏷️  Category Spend (Top 5):")
    for _, row in category_df.head(5).iterrows():
        print(f"   {row['Category']:<18} ₹{row['Total_Spent']:>10,.2f}"
              f"  ({row['Pct_of_Total']}%)")

    print("\n💳 Payment Methods:")
    for _, row in payment_df.iterrows():
        print(f"   {row['Payment Method']:<15} ₹{row['Total_Spent']:>10,.2f}"
              f"  ({row['Pct_of_Total']}%)")

    print("\n🏪 Top 5 Merchants:")
    for _, row in merchant_df.head(5).iterrows():
        print(f"   {row['Description']:<20} ₹{row['Total_Spent']:>10,.2f}"
              f"  ({row['Num_Transactions']} visits)")
    