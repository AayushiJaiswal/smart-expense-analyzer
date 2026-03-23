# agent/claude_chat.py
# Purpose: OpenAI GPT integration for chatting with expense data

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


def build_data_context(
    df, monthly_df, category_df,
    alerts_df, insights, pred_df
):
    """
    Converts all DataFrames into compact text
    summary for GPT to read and answer from.
    """
    lines = []

    # ── Overall ──────────────────────────────────────────────
    lines.append("=== EXPENSE DATA SUMMARY ===")
    lines.append(f"Total transactions: {len(df)}")
    lines.append(f"Total spend: Rs.{df['Amount'].sum():,.2f}")
    lines.append(
        f"Period: {df['Date'].min().date()} "
        f"to {df['Date'].max().date()}"
    )
    lines.append(f"Categories found: {df['Category'].nunique()}")
    lines.append(f"Months covered: {df['Month'].nunique()}")

    # ── Monthly totals ───────────────────────────────────────
    lines.append("\n=== MONTHLY TOTALS ===")
    for _, row in monthly_df.iterrows():
        lines.append(
            f"{row['Month']}: Rs.{row['Total']:,.0f} "
            f"({int(row['Num_Transactions'])} transactions, "
            f"avg Rs.{row['Avg_Transaction']:,.0f})"
        )

    # ── Category totals ──────────────────────────────────────
    lines.append("\n=== CATEGORY WISE SPEND ===")
    for _, row in category_df.iterrows():
        lines.append(
            f"{row['Category']}: Rs.{row['Total_Spent']:,.0f} "
            f"({row['Pct_of_Total']}% of total, "
            f"{row['Num_Transactions']} transactions, "
            f"avg Rs.{row['Avg_Transaction']:,.0f})"
        )

    # ── Overspending alerts ──────────────────────────────────
    lines.append("\n=== OVERSPENDING ALERTS ===")
    if alerts_df is not None and not alerts_df.empty:
        for _, row in alerts_df.iterrows():
            lines.append(
                f"[{row['Severity']}] {row['Month']} - "
                f"{row['Category']}: "
                f"spent Rs.{row['Amount_Spent']:,.0f}, "
                f"safe limit Rs.{row['Safe_Limit']:,.0f}, "
                f"over by Rs.{row['Excess_Amount']:,.0f} "
                f"({row['Excess_Pct']}% over limit)"
            )
    else:
        lines.append("No overspending alerts detected.")

    # ── Insights ─────────────────────────────────────────────
    lines.append("\n=== AUTO GENERATED INSIGHTS ===")
    for item in insights:
        lines.append(f"[{item['Section']}] {item['Insight']}")

    # ── Predictions ──────────────────────────────────────────
    lines.append("\n=== NEXT MONTH ML PREDICTIONS ===")
    if pred_df is not None and not pred_df.empty:
        for _, row in pred_df.iterrows():
            lines.append(
                f"{row['Category']}: "
                f"predicted Rs.{row['Predicted_Next_Month']:,.0f} "
                f"| last month Rs.{row['Last_Month_Actual']:,.0f} "
                f"| trend: {row['Trend']}"
            )

    return "\n".join(lines)


def get_system_prompt(data_context):
    """System prompt sent to GPT with full data context."""
    return f"""You are a smart and friendly personal finance assistant for an Indian user.
You have been given a complete analysis of the user's personal expense data.

STRICT RULES:
- Use ONLY the data provided below to answer — never make up numbers
- Always mention specific Rs. amounts, months, and category names
- Keep answers under 150 words unless user asks for detail
- Use bullet points for lists
- Give practical, actionable advice
- Be encouraging but honest about overspending
- If answer is not in the data, say "I don't have that information in your data"
- Always write amounts as Rs. (e.g. Rs.5,000)

USER'S COMPLETE EXPENSE DATA:
{data_context}
"""


def ask_gpt(question, data_context, chat_history):
    """
    Sends question to GPT-3.5-turbo with expense data context.

    Args:
        question     : user's typed question
        data_context : text summary of all expense analysis
        chat_history : previous messages list for multi-turn chat

    Returns: GPT's answer string
    """
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        return (
            "❌ OpenAI API key not found. "
            "Please add OPENAI_API_KEY to your .env file."
        )

    client = OpenAI(api_key=api_key)

    # Build messages: system + history + new question
    messages = (
        [{"role": "system",
          "content": get_system_prompt(data_context)}]
        + chat_history
        + [{"role": "user", "content": question}]
    )

    try:
        response = client.chat.completions.create(
            model       = "gpt-3.5-turbo",
            messages    = messages,
            max_tokens  = 1024,
            temperature = 0.7,
        )
        return response.choices[0].message.content

    except Exception as e:
        return (
            f"❌ Error contacting OpenAI: {str(e)}\n"
            f"Check your API key in the .env file."
        )