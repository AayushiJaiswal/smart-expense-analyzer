# src/predictor.py
# Purpose: Predict next month's expenses using Linear Regression

import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression


def _predict_one_category(values):
    """
    Fits a Linear Regression on monthly spend values
    and predicts the next month's value.

    values = [8000, 8500, 9000, 9500]  ← list of monthly spends
    returns predicted next month value
    """

    # Need at least 2 data points to fit a line
    if len(values) < 2:
        return float(values[-1]) if values else 0.0

    # X = month index [0, 1, 2, 3...]
    # Reshape to 2D array — sklearn requires this
    X = np.arange(len(values)).reshape(-1, 1)

    # y = actual spend values
    y = np.array(values)

    # Fit the model
    model = LinearRegression()
    model.fit(X, y)

    # Predict next month (index = len(values))
    next_index    = np.array([[len(values)]])
    predicted_val = model.predict(next_index)[0]

    # Never predict negative spend
    return max(0.0, round(predicted_val, 2))


def _get_trend(values):
    """
    Determines if spending trend is Rising, Falling or Stable.
    Based on slope of the regression line.
    """
    if len(values) < 2:
        return "➡️ Stable"

    # Calculate slope manually
    # slope = change per month on average
    X     = np.arange(len(values)).reshape(-1, 1)
    y     = np.array(values)
    model = LinearRegression()
    model.fit(X, y)
    slope = model.coef_[0]

    if slope > 100:
        return "📈 Rising"
    elif slope < -100:
        return "📉 Falling"
    else:
        return "➡️ Stable"


def predict_next_month(monthly_df):
    """
    For each expense category:
    - Takes the monthly spend history
    - Fits a Linear Regression
    - Predicts next month's spend
    - Labels the trend direction

    Returns a DataFrame with predictions.
    """

    print("\n🔮 Running ML predictions...")

    # Columns that are NOT categories
    skip_cols = {
        "Month", "Total",
        "Num_Transactions", "Avg_Transaction"
    }

    # Get only category columns
    category_cols = [
        c for c in monthly_df.columns
        if c not in skip_cols
    ]

    results = []

    for category in category_cols:
        # Get monthly spend values as a list
        values = monthly_df[category].tolist()

        # Skip categories with no spend at all
        if sum(values) == 0:
            continue

        # Run prediction
        predicted   = _predict_one_category(values)
        trend       = _get_trend(values)
        avg_monthly = round(np.mean(values), 2)
        last_month  = round(values[-1], 2)

        # Calculate % change vs average
        if avg_monthly > 0:
            change_vs_avg = round(
                (predicted - avg_monthly) / avg_monthly * 100, 1
            )
        else:
            change_vs_avg = 0.0

        results.append({
            "Category":              category,
            "Avg_Monthly_Spend":     avg_monthly,
            "Last_Month_Actual":     last_month,
            "Predicted_Next_Month":  predicted,
            "Trend":                 trend,
            "Change_vs_Avg":         f"{change_vs_avg:+.1f}%",
        })

    # Build results DataFrame
    pred_df = pd.DataFrame(results)

    if pred_df.empty:
        print("   ⚠️  Not enough data for predictions.")
        return pred_df

    # Sort by predicted spend — highest first
    pred_df.sort_values(
        "Predicted_Next_Month",
        ascending=False,
        inplace=True
    )
    pred_df.reset_index(drop=True, inplace=True)

    # ── Print predictions ────────────────────────────────────
    print(f"   ✅ Predictions made for {len(pred_df)} categories")
    print(f"\n🔮 Next Month Predictions:")
    print(f"   {'Category':<18} {'Last Month':>12}"
          f" {'Predicted':>12} {'Trend':<16} {'vs Avg':>8}")
    print("   " + "-"*70)

    for _, row in pred_df.iterrows():
        print(
            f"   {row['Category']:<18}"
            f" ₹{row['Last_Month_Actual']:>10,.0f}"
            f" ₹{row['Predicted_Next_Month']:>10,.0f}"
            f"  {row['Trend']:<16}"
            f" {row['Change_vs_Avg']:>8}"
        )

    # Total predicted spend
    total_predicted = pred_df["Predicted_Next_Month"].sum()
    print(f"\n   {'TOTAL PREDICTED':<18}"
          f" {'':>12}"
          f" ₹{total_predicted:>10,.0f}")

    return pred_df


def model_explanation():
    """
    Returns a plain English explanation of the model.
    Used in the Streamlit UI later.
    """
    return {
        "Model":       "Linear Regression",
        "Library":     "scikit-learn",
        "Features":    "Month index (1, 2, 3...)",
        "Target":      "Monthly spend per category",
        "Logic":       "Fits a trend line through historical monthly spend, "
                       "then extends it one step forward.",
        "Limitation":  "Assumes linear trends. Does not capture "
                       "seasonality or sudden changes.",
        "Improvement": "For better accuracy, use Facebook Prophet "
                       "or SARIMA for seasonal data.",
    }