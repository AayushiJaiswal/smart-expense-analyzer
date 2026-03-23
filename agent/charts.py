# agent/charts.py
# Purpose: All interactive Plotly charts for Streamlit UI

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


# ── Color palette ─────────────────────────────────────────────
COLORS = [
    "#1F4E79", "#2E75B6", "#4BACC6", "#70AD47",
    "#FFC000", "#FF7043", "#AB47BC", "#26A69A",
    "#EC407A", "#7E57C2", "#26C6DA", "#D4E6F1",
]


def chart_monthly_spend(monthly_df):
    """Bar chart — total spend per month."""
    fig = px.bar(
        monthly_df,
        x     = "Month",
        y     = "Total",
        title = "📅 Monthly Total Spend",
        labels = {"Total": "Amount (Rs.)", "Month": "Month"},
        color = "Total",
        color_continuous_scale = ["#D4E6F1", "#1F4E79"],
        text  = "Total",
    )
    fig.update_traces(
        texttemplate = "Rs.%{text:,.0f}",
        textposition = "outside"
    )
    fig.update_layout(
        showlegend           = False,
        plot_bgcolor         = "white",
        coloraxis_showscale  = False,
        height               = 420,
        xaxis_tickangle      = -30,
    )
    return fig


def chart_category_pie(category_df):
    """Donut pie chart — spend share per category."""
    fig = px.pie(
        category_df,
        names  = "Category",
        values = "Total_Spent",
        title  = "🏷️ Spend by Category",
        color_discrete_sequence = COLORS,
        hole   = 0.4,
    )
    fig.update_traces(
        textposition = "inside",
        textinfo     = "percent+label",
    )
    fig.update_layout(height=420)
    return fig


def chart_category_bar(category_df):
    """Horizontal bar — category totals ranked."""
    fig = px.bar(
        category_df.sort_values("Total_Spent"),
        x           = "Total_Spent",
        y           = "Category",
        orientation = "h",
        title       = "🏷️ Category Spend Ranking",
        labels      = {
            "Total_Spent": "Total Spend (Rs.)",
            "Category": ""
        },
        color       = "Total_Spent",
        color_continuous_scale = ["#D4E6F1", "#1F4E79"],
        text        = "Total_Spent",
    )
    fig.update_traces(
        texttemplate = "Rs.%{text:,.0f}",
        textposition = "outside"
    )
    fig.update_layout(
        showlegend          = False,
        coloraxis_showscale = False,
        plot_bgcolor        = "white",
        height              = 420,
    )
    return fig


def chart_monthly_category_line(monthly_df):
    """Line chart — each category trend over months."""
    skip_cols = {
        "Month", "Total",
        "Num_Transactions", "Avg_Transaction"
    }
    cat_cols = [
        c for c in monthly_df.columns
        if c not in skip_cols
    ]

    # Melt to long format for plotly
    melted = monthly_df.melt(
        id_vars    = "Month",
        value_vars = cat_cols,
        var_name   = "Category",
        value_name = "Amount",
    )

    fig = px.line(
        melted,
        x       = "Month",
        y       = "Amount",
        color   = "Category",
        title   = "📈 Category Spend Trend Over Months",
        labels  = {
            "Amount": "Spend (Rs.)",
            "Month": "Month"
        },
        markers = True,
        color_discrete_sequence = COLORS,
    )
    fig.update_layout(
        plot_bgcolor = "white",
        height       = 450,
        xaxis_tickangle = -30,
        legend = dict(
            orientation = "h",
            yanchor     = "bottom",
            y           = -0.5,
            xanchor     = "center",
            x           = 0.5,
        )
    )
    return fig


def chart_payment_pie(payment_df):
    """Donut pie — payment method breakdown."""
    fig = px.pie(
        payment_df,
        names  = "Payment Method",
        values = "Total_Spent",
        title  = "💳 Payment Method Split",
        color_discrete_sequence = COLORS,
        hole   = 0.4,
    )
    fig.update_traces(
        textposition = "inside",
        textinfo     = "percent+label",
    )
    fig.update_layout(height=380)
    return fig


def chart_top_merchants(merchant_df):
    """Horizontal bar — top merchants by spend."""
    fig = px.bar(
        merchant_df.sort_values("Total_Spent"),
        x           = "Total_Spent",
        y           = "Description",
        orientation = "h",
        title       = "🏪 Top Merchants by Spend",
        labels      = {
            "Total_Spent": "Total Spend (Rs.)",
            "Description": ""
        },
        color       = "Total_Spent",
        color_continuous_scale = ["#D4E6F1", "#1F4E79"],
        text        = "Total_Spent",
    )
    fig.update_traces(
        texttemplate = "Rs.%{text:,.0f}",
        textposition = "outside"
    )
    fig.update_layout(
        showlegend          = False,
        coloraxis_showscale = False,
        plot_bgcolor        = "white",
        height              = 420,
    )
    return fig


def chart_predictions(pred_df):
    """Grouped bar — last month actual vs predicted."""
    fig = go.Figure()

    fig.add_trace(go.Bar(
        name         = "Last Month Actual",
        x            = pred_df["Category"],
        y            = pred_df["Last_Month_Actual"],
        marker_color = "#2E75B6",
        text         = pred_df["Last_Month_Actual"],
        texttemplate = "Rs.%{text:,.0f}",
        textposition = "outside",
    ))

    fig.add_trace(go.Bar(
        name         = "Predicted Next Month",
        x            = pred_df["Category"],
        y            = pred_df["Predicted_Next_Month"],
        marker_color = "#FFC000",
        text         = pred_df["Predicted_Next_Month"],
        texttemplate = "Rs.%{text:,.0f}",
        textposition = "outside",
    ))

    fig.update_layout(
        title        = "🔮 Last Month vs Predicted Next Month",
        barmode      = "group",
        plot_bgcolor = "white",
        height       = 450,
        xaxis_tickangle = -30,
        legend = dict(
            orientation = "h",
            yanchor     = "bottom",
            y           = -0.4,
            xanchor     = "center",
            x           = 0.5,
        )
    )
    return fig


def chart_weekly_spend(weekly_df):
    """Line chart — week by week spend pattern."""
    weekly_df = weekly_df.copy()
    weekly_df["Week_Label"] = (
        "W" + weekly_df["Week"].astype(str)
        + " " + weekly_df["Year"].astype(str)
    )

    fig = px.line(
        weekly_df,
        x       = "Week_Label",
        y       = "Total_Spent",
        title   = "📆 Weekly Spend Pattern",
        labels  = {
            "Total_Spent": "Spend (Rs.)",
            "Week_Label": "Week"
        },
        markers = True,
        line_shape = "spline",
    )
    fig.update_traces(
        line_color = "#1F4E79",
        marker_color = "#FFC000",
    )
    fig.update_layout(
        plot_bgcolor    = "white",
        height          = 380,
        xaxis_tickangle = -45,
    )
    return fig


def chart_overspending(alerts_df):
    """Bar chart — overspending excess amount by category."""
    if alerts_df is None or alerts_df.empty:
        return None

    # Group by category — sum excess amounts
    grouped = (
        alerts_df.groupby("Category")["Excess_Amount"]
        .sum()
        .reset_index()
        .sort_values("Excess_Amount", ascending=False)
    )

    fig = px.bar(
        grouped,
        x     = "Category",
        y     = "Excess_Amount",
        title = "⚠️ Total Overspend Amount by Category",
        labels = {
            "Excess_Amount": "Total Excess (Rs.)",
            "Category": "Category"
        },
        color = "Excess_Amount",
        color_continuous_scale = ["#FFF2CC", "#E53935"],
        text  = "Excess_Amount",
    )
    fig.update_traces(
        texttemplate = "Rs.%{text:,.0f}",
        textposition = "outside"
    )
    fig.update_layout(
        showlegend          = False,
        coloraxis_showscale = False,
        plot_bgcolor        = "white",
        height              = 380,
    )
    return fig