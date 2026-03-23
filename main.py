# main.py
# Full pipeline — Steps 3 through 10

from src.cleaner       import load_data, clean_data
from src.categorizer   import categorize
from src.analyzer      import (
    monthly_summary, category_summary,
    weekly_summary, payment_summary,
    top_merchants, print_analysis_summary
)
from src.detector      import detect_overspending, check_investment_rate
from src.insights      import generate_insights
from src.report_writer import generate_report
from src.predictor     import predict_next_month, model_explanation

print("\n" + "="*45)
print("  🧾 Smart Expense Analyzer")
print("="*45)

# ── Load ──────────────────────────────────────────────────────
print("\n[1/8] Loading data...")
df = load_data("data/sample_expenses.xlsx")

# ── Clean ─────────────────────────────────────────────────────
print("\n[2/8] Cleaning data...")
df, quality_report = clean_data(df)
print(f"   Rows after cleaning: {quality_report['final_rows']}")

# ── Categorize ────────────────────────────────────────────────
print("\n[3/8] Auto-categorizing...")
df = categorize(df)

# ── Analyze ───────────────────────────────────────────────────
print("\n[4/8] Running analysis...")
monthly_df  = monthly_summary(df)
category_df = category_summary(df)
weekly_df   = weekly_summary(df)
payment_df  = payment_summary(df)
merchant_df = top_merchants(df)
print(f"   ✅ {len(monthly_df)} months | "
      f"{len(category_df)} categories | "
      f"{len(merchant_df)} merchants")

# ── Detect Overspending ───────────────────────────────────────
print("\n[5/8] Detecting overspending...")
alerts_df = detect_overspending(monthly_df)
check_investment_rate(monthly_df)

# ── Generate Insights ─────────────────────────────────────────
print("\n[6/8] Generating insights...")
insights = generate_insights(
    df, monthly_df, category_df, alerts_df
)

# ── ML Predictions ────────────────────────────────────────────
print("\n[7/8] Running ML predictions...")
pred_df     = predict_next_month(monthly_df)
explanation = model_explanation()

# ── Write Excel Report ────────────────────────────────────────
print("\n[8/8] Writing Excel report...")
generate_report(
    output_path    = "output/expense_report.xlsx",
    df             = df,
    monthly_df     = monthly_df,
    category_df    = category_df,
    insights       = insights,
    alerts_df      = alerts_df,
    payment_df     = payment_df,
    merchant_df    = merchant_df,
    quality_report = quality_report,
    pred_df        = pred_df,
    explanation    = explanation,
)

# ── Final Summary ─────────────────────────────────────────────
print("\n" + "="*45)
print("  ✅ Pipeline Complete!")
print("="*45)
print(f"  Transactions  : {len(df)}")
print(f"  Insights      : {len(insights)}")
print(f"  Alerts        : "
      f"{len(alerts_df) if not alerts_df.empty else 0}")
print(f"  Predictions   : {len(pred_df)} categories")
print(f"  Report        : output/expense_report.xlsx")
print("="*45)