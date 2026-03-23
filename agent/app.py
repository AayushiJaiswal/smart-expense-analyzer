# agent/app.py
# Purpose: Main Streamlit web app — full expense agent UI

import streamlit as st
import pandas as pd
import sys
import os

# So Python can find src/ modules
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.cleaner        import load_data, clean_data
from src.categorizer    import categorize
from src.analyzer       import (
    monthly_summary, category_summary,
    weekly_summary, payment_summary, top_merchants
)
from src.detector       import detect_overspending
from src.insights       import generate_insights
from src.report_writer  import generate_report
from src.predictor      import predict_next_month, model_explanation
from agent.charts       import (
    chart_monthly_spend, chart_category_pie,
    chart_category_bar, chart_monthly_category_line,
    chart_payment_pie, chart_top_merchants,
    chart_predictions, chart_weekly_spend,
    chart_overspending
)
from agent.claude_chat  import build_data_context, ask_gpt
from agent.pdf_export   import generate_pdf


# ── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title            = "Smart Expense Analyzer",
    page_icon             = "🧾",
    layout                = "wide",
    initial_sidebar_state = "expanded",
)

# ── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem; font-weight: 700;
        color: #1F4E79; margin-bottom: 0;
    }
    .sub-title {
        font-size: 1rem; color: #666; margin-top: 0;
    }
    .insight-box {
        background: #F0F7FF; border-radius: 8px;
        padding: 0.8rem 1rem; margin: 0.3rem 0;
        border-left: 4px solid #2E75B6; font-size: 0.95rem;
    }
    .alert-high {
        background: #FFEBEB; border-radius: 8px;
        border-left: 4px solid #E53935;
        padding: 0.6rem 1rem; margin: 0.3rem 0;
        font-size: 0.9rem;
        color: #7B0000 !important;
    }
    .alert-medium {
        background: #FFFDE7; border-radius: 8px;
        border-left: 4px solid #FFC107;
        padding: 0.6rem 1rem; margin: 0.3rem 0;
        font-size: 0.9rem;
        color: #5D4000 !important;
    }
    .chat-user {
        background: #E3F2FD; border-radius: 10px;
        padding: 0.7rem 1rem; margin: 0.5rem 0;
        text-align: right; font-size: 0.95rem;
    }
    .chat-bot {
        background: #F3F4F6; border-radius: 10px;
        padding: 0.7rem 1rem; margin: 0.5rem 0;
        font-size: 0.95rem; line-height: 1.6;
    }
    .metric-label {
        font-size: 0.8rem; color: #666;
    }
</style>
""", unsafe_allow_html=True)


# ── Pipeline runner ───────────────────────────────────────────
@st.cache_data(show_spinner=False)
def run_pipeline(file_bytes, filename):
    """
    Runs full analysis pipeline on uploaded file.
    Cached — won't re-run for same file.
    """
    # Save uploaded file temporarily
    os.makedirs("data", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    temp_path = f"data/uploaded_{filename}"

    with open(temp_path, "wb") as f:
        f.write(file_bytes)

    # ── Run pipeline steps ───────────────────────────────────
    df                 = load_data(temp_path)
    df, quality_report = clean_data(df)
    df                 = categorize(df)

    monthly_df  = monthly_summary(df)
    category_df = category_summary(df)
    weekly_df   = weekly_summary(df)
    payment_df  = payment_summary(df)
    merchant_df = top_merchants(df)
    alerts_df   = detect_overspending(monthly_df)
    insights    = generate_insights(
                      df, monthly_df, category_df, alerts_df
                  )
    pred_df     = predict_next_month(monthly_df)
    explanation = model_explanation()

    # ── Generate Excel report ────────────────────────────────
    excel_path = "output/expense_report.xlsx"
    generate_report(
        output_path    = excel_path,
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

    # ── Generate PDF report ──────────────────────────────────
    pdf_path = "output/expense_report.pdf"
    generate_pdf(
        output_path    = pdf_path,
        df             = df,
        monthly_df     = monthly_df,
        category_df    = category_df,
        insights       = insights,
        alerts_df      = alerts_df,
        pred_df        = pred_df,
        quality_report = quality_report,
    )

    # ── Build GPT data context ───────────────────────────────
    data_context = build_data_context(
        df, monthly_df, category_df,
        alerts_df, insights, pred_df
    )

    return (
        df, monthly_df, category_df, weekly_df,
        payment_df, merchant_df, alerts_df,
        insights, pred_df, quality_report,
        data_context, excel_path, pdf_path
    )


# ════════════════════════════════════════════════
#  MAIN APP
# ════════════════════════════════════════════════
def main():

    # ── Header ───────────────────────────────────────────────
    st.markdown(
        '<p class="main-title">🧾 Smart Expense Analyzer</p>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<p class="sub-title">'
        'Upload Excel → Auto Analysis → '
        'Charts + Insights + Report + AI Chat'
        '</p>',
        unsafe_allow_html=True
    )
    st.divider()

    # ── Sidebar ──────────────────────────────────────────────
    with st.sidebar:
        st.header("📂 Upload Your Data")
        uploaded_file = st.file_uploader(
            "Choose Excel file (.xlsx)",
            type=["xlsx"],
            help="Needs: Date, Description, Amount columns"
        )
        st.markdown("---")
        st.markdown("**Required columns:**")
        st.markdown("- `Date` — transaction date")
        st.markdown("- `Description` — merchant name")
        st.markdown("- `Amount` — amount spent")
        st.markdown("---")
        st.markdown("**Optional columns:**")
        st.markdown("- `Category` (auto-filled if blank)")
        st.markdown("- `Payment Method`")
        st.markdown("- `Notes`")
        st.markdown("---")
        st.caption(
            "Built with Python · Streamlit · "
            "OpenAI · Plotly · scikit-learn"
        )

    # ── No file state ─────────────────────────────────────────
    if uploaded_file is None:
        st.info(
            "👈 Upload your Excel expense file "
            "from the sidebar to get started."
        )
        st.subheader("📋 Expected File Format")
        sample = pd.DataFrame({
            "Date":           ["2024-01-15", "2024-01-16", "2024-01-17"],
            "Description":    ["Swiggy",     "Uber",       "Netflix"],
            "Amount":         [350,           220,          649],
            "Category":       ["Food",        "",           ""],
            "Payment Method": ["UPI",         "Credit Card","UPI"],
            "Notes":          ["",            "office cab", "monthly"],
        })
        st.dataframe(sample, use_container_width=True)
        st.caption(
            "💡 Category column is optional — "
            "blank rows are auto-categorized using keywords!"
        )
        return

    # ── Run pipeline ─────────────────────────────────────────
    with st.spinner("⚙️ Analyzing your expenses..."):
        try:
            (
                df, monthly_df, category_df, weekly_df,
                payment_df, merchant_df, alerts_df,
                insights, pred_df, quality_report,
                data_context, excel_path, pdf_path
            ) = run_pipeline(
                uploaded_file.getvalue(),
                uploaded_file.name
            )
        except Exception as e:
            st.error(f"❌ Error processing file: {str(e)}")
            st.info(
                "Make sure file has "
                "Date, Description, Amount columns."
            )
            return

    # ── Tabs ──────────────────────────────────────────────────
    tabs = st.tabs([
        "📊 Overview",
        "📈 Charts",
        "💡 Insights",
        "⚠️ Alerts",
        "🔮 Predictions",
        "🤖 Ask GPT",
        "🔍 Raw Data",
    ])

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = tabs


    # ══════════════════════════════════════════
    #  TAB 1 — OVERVIEW
    # ══════════════════════════════════════════
    with tab1:
        st.subheader("📊 Summary Dashboard")

        # KPI row
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("💰 Total Spend",
                  f"Rs.{df['Amount'].sum():,.0f}")
        k2.metric("📋 Transactions",
                  len(df))
        k3.metric("🏷️ Categories",
                  df["Category"].nunique())
        k4.metric("⚠️ Alerts",
                  len(alerts_df) if not alerts_df.empty else 0)
        k5.metric("📅 Months",
                  df["Month"].nunique())

        st.divider()

        # Two column layout
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("🏷️ Top Categories")
            st.dataframe(
                category_df[[
                    "Category", "Total_Spent",
                    "Num_Transactions", "Pct_of_Total"
                ]].head(6),
                use_container_width=True,
                hide_index=True,
            )
        with col2:
            st.subheader("🏪 Top Merchants")
            st.dataframe(
                merchant_df[[
                    "Description", "Total_Spent",
                    "Num_Transactions"
                ]],
                use_container_width=True,
                hide_index=True,
            )

        st.divider()

        # Download buttons
        st.subheader("📥 Download Reports")
        d1, d2 = st.columns(2)

        with d1:
            with open(excel_path, "rb") as f:
                st.download_button(
                    label     = "⬇️ Download Excel Report",
                    data      = f,
                    file_name = "expense_report.xlsx",
                    mime      = "application/vnd.openxmlformats-"
                                "officedocument.spreadsheetml.sheet",
                    use_container_width = True,
                )
            st.caption("9 sheets: Cover, Data, Monthly, "
                       "Categories, Insights, Alerts, "
                       "Payments, Merchants, Predictions")

        with d2:
            with open(pdf_path, "rb") as f:
                st.download_button(
                    label     = "⬇️ Download PDF Report",
                    data      = f,
                    file_name = "expense_report.pdf",
                    mime      = "application/pdf",
                    use_container_width = True,
                )
            st.caption("7 sections: Quality, Summary, "
                       "Categories, Monthly, Insights, "
                       "Alerts, Predictions")


    # ══════════════════════════════════════════
    #  TAB 2 — CHARTS
    # ══════════════════════════════════════════
    with tab2:
        st.subheader("📈 Interactive Charts")

        # Row 1
        c1, c2 = st.columns(2)
        with c1:
            st.plotly_chart(
                chart_monthly_spend(monthly_df),
                use_container_width=True,
                key="tab2_monthly_spend"
            )
        with c2:
            st.plotly_chart(
                chart_category_pie(category_df),
                use_container_width=True,
                key="tab2_category_pie"
            )

        # Row 2
        c3, c4 = st.columns(2)
        with c3:
            st.plotly_chart(
                chart_category_bar(category_df),
                use_container_width=True,
                key="tab2_category_bar"
            )
        with c4:
            st.plotly_chart(
                chart_payment_pie(payment_df),
                use_container_width=True,
                key="tab2_payment_pie"
            )

        # Full width charts
        st.plotly_chart(
            chart_monthly_category_line(monthly_df),
            use_container_width=True,
            key="tab2_monthly_line"
        )
        st.plotly_chart(
            chart_top_merchants(merchant_df),
            use_container_width=True,
            key="tab2_top_merchants"
        )
        st.plotly_chart(
            chart_weekly_spend(weekly_df),
            use_container_width=True,
            key="tab2_weekly_spend"
        )

        # Overspending chart
        if not alerts_df.empty:
            overspend_chart = chart_overspending(alerts_df)
            if overspend_chart:
                st.plotly_chart(
                    overspend_chart,
                    use_container_width=True,
                    key="tab2_overspend"
                )


    # ══════════════════════════════════════════
    #  TAB 3 — INSIGHTS
    # ══════════════════════════════════════════
    with tab3:
        st.subheader("💡 Smart Financial Insights")
        st.caption(
            f"Auto-generated from your data — "
            f"{len(insights)} insights found"
        )

        # Group by section
        sections = {}
        for item in insights:
            sec = item["Section"]
            if sec not in sections:
                sections[sec] = []
            sections[sec].append(item["Insight"])

        for section, items in sections.items():
            with st.expander(
                f"📌 {section} ({len(items)} insights)",
                expanded=True
            ):
                for insight in items:
                    st.markdown(
                        f'<div class="insight-box">'
                        f'{insight}</div>',
                        unsafe_allow_html=True
                    )


    # ══════════════════════════════════════════
    #  TAB 4 — ALERTS
    # ══════════════════════════════════════════
    with tab4:
        st.subheader("⚠️ Overspending Alerts")

        if alerts_df.empty:
            st.success(
                "✅ No overspending detected — "
                "excellent financial discipline!"
            )
        else:
            high_df   = alerts_df[alerts_df["Severity"] == "High"]
            medium_df = alerts_df[alerts_df["Severity"] == "Medium"]

            # Alert counts
            a1, a2, a3 = st.columns(3)
            a1.metric("🔴 High Alerts",   len(high_df))
            a2.metric("🟡 Medium Alerts", len(medium_df))
            a3.metric("📊 Total",         len(alerts_df))

            st.divider()

            # High severity
            if not high_df.empty:
                st.markdown("#### 🔴 High Severity")
                for _, row in high_df.iterrows():
                    st.markdown(
                        f'<div class="alert-high">'
                        f'<b>[{row["Month"]}] '
                        f'{row["Category"]}</b> — '
                        f'Spent Rs.{row["Amount_Spent"]:,.0f} | '
                        f'Limit Rs.{row["Safe_Limit"]:,.0f} | '
                        f'Over by Rs.{row["Excess_Amount"]:,.0f} '
                        f'({row["Excess_Pct"]}% over)'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            # Medium severity
            if not medium_df.empty:
                st.markdown("#### 🟡 Medium Severity")
                for _, row in medium_df.iterrows():
                    st.markdown(
                        f'<div class="alert-medium">'
                        f'<b>[{row["Month"]}] '
                        f'{row["Category"]}</b> — '
                        f'Spent Rs.{row["Amount_Spent"]:,.0f} | '
                        f'Limit Rs.{row["Safe_Limit"]:,.0f} | '
                        f'Over by Rs.{row["Excess_Amount"]:,.0f} '
                        f'({row["Excess_Pct"]}% over)'
                        f'</div>',
                        unsafe_allow_html=True
                    )

            st.divider()
            st.subheader("📋 Full Alerts Table")
            st.dataframe(
                alerts_df,
                use_container_width=True,
                hide_index=True
            )

            # Overspending chart
           # Overspending chart
            overspend_chart = chart_overspending(alerts_df)
            if overspend_chart:
                st.plotly_chart(
                    overspend_chart,
                    use_container_width=True,
                    key="tab4_overspend"
                )


    # ══════════════════════════════════════════
    #  TAB 5 — PREDICTIONS
    # ══════════════════════════════════════════
    with tab5:
        st.subheader("🔮 Next Month Predictions")

        if pred_df.empty:
            st.warning(
                "⚠️ Need at least 2 months of data "
                "for predictions."
            )
        else:
            total_pred = pred_df["Predicted_Next_Month"].sum()
            total_last = pred_df["Last_Month_Actual"].sum()
            delta = round(
                (total_pred - total_last)
                / total_last * 100, 1
            ) if total_last > 0 else 0

            p1, p2, p3 = st.columns(3)
            p1.metric("Last Month Total",
                      f"Rs.{total_last:,.0f}")
            p2.metric("Predicted Next Month",
                      f"Rs.{total_pred:,.0f}",
                      delta=f"{delta:+.1f}%")
            p3.metric("ML Model",
                      "Linear Regression")

            st.divider()

            st.plotly_chart(
                chart_predictions(pred_df),
                use_container_width=True,
                key="tab5_predictions"
            )

            st.subheader("📋 Prediction Details")
            st.dataframe(
                pred_df,
                use_container_width=True,
                hide_index=True
            )

            st.info(
                "ℹ️ Model: Linear Regression | "
                "Predicts based on monthly spend trend. "
                "Accuracy improves with more months of data. "
                "Does not capture seasonal patterns."
            )


    # ══════════════════════════════════════════
    #  TAB 6 — ASK GPT
    # ══════════════════════════════════════════
    with tab6:
        st.subheader("🤖 Ask GPT About Your Expenses")
        st.caption(
            "GPT has read your full expense analysis. "
            "Ask anything in plain English!"
        )

        # Initialize session state
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
            st.session_state.raw_history  = []

        # Suggested questions
        st.markdown("**💬 Suggested questions:**")
        suggestions = [
            "Which month did I overspend the most?",
            "How can I reduce my food expenses?",
            "Am I saving enough for investments?",
            "What is my biggest unnecessary expense?",
            "Compare my top 3 spending categories",
            "Which category should I cut down first?",
        ]
        cols = st.columns(3)
        for i, suggestion in enumerate(suggestions):
            if cols[i % 3].button(
                suggestion,
                key=f"sugg_{i}",
                use_container_width=True
            ):
                st.session_state.pending_q = suggestion

        st.divider()

        # Display chat history
        for msg in st.session_state.chat_history:
            if msg["role"] == "user":
                st.markdown(
                    f'<div class="chat-user">'
                    f'👤 {msg["content"]}</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f'<div class="chat-bot">'
                    f'🤖 {msg["content"]}</div>',
                    unsafe_allow_html=True
                )

        # Chat input box
        user_q = st.chat_input(
            "Ask anything about your expenses..."
        )

        # Handle suggestion button click
        if hasattr(st.session_state, "pending_q"):
            user_q = st.session_state.pending_q
            del st.session_state.pending_q

        # Process question
        if user_q:
            st.session_state.chat_history.append({
                "role": "user", "content": user_q
            })

            with st.spinner("🤖 GPT is thinking..."):
                answer = ask_gpt(
                    question     = user_q,
                    data_context = data_context,
                    chat_history = st.session_state.raw_history,
                )

            st.session_state.chat_history.append({
                "role": "assistant", "content": answer
            })
            st.session_state.raw_history.append({
                "role": "user", "content": user_q
            })
            st.session_state.raw_history.append({
                "role": "assistant", "content": answer
            })

            # Clear chat button
            if st.button("🗑️ Clear Chat"):
                st.session_state.chat_history = []
                st.session_state.raw_history  = []

            st.rerun()


    # ══════════════════════════════════════════
    #  TAB 7 — RAW DATA
    # ══════════════════════════════════════════
    with tab7:
        st.subheader("🔍 Explore Raw Cleaned Data")

        # Filter by category
        all_cats = ["All"] + sorted(
            df["Category"].unique().tolist()
        )
        selected_cat = st.selectbox(
            "Filter by Category:", all_cats
        )

        filtered_df = (
            df if selected_cat == "All"
            else df[df["Category"] == selected_cat]
        )

        st.caption(
            f"Showing {len(filtered_df)} of "
            f"{len(df)} transactions"
        )

        display_cols = [
            "Date", "Description", "Amount",
            "Category", "Payment Method",
            "Month", "Day_of_Week", "Notes"
        ]
        cols_to_show = [
            c for c in display_cols
            if c in filtered_df.columns
        ]
        st.dataframe(
            filtered_df[cols_to_show],
            use_container_width=True,
            hide_index=True
        )


# ── Entry point ───────────────────────────────────────────────
if __name__ == "__main__":
    main()