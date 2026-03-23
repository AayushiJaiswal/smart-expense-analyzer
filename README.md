# 🧾 Smart Expense Analyzer with AI Insights

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=for-the-badge&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=for-the-badge&logo=streamlit)
![OpenAI](https://img.shields.io/badge/OpenAI-GPT--3.5-green?style=for-the-badge&logo=openai)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

> A production-ready intelligent expense analysis system built with
> Python + Streamlit that automatically cleans, categorizes, analyzes
> your expenses and lets you chat with your own financial data using AI.

---

## 🌐 Live Demo
🔗 [smart-expense-analyzer.streamlit.app](https://smart-expense-analyzer-odbtry2jnvxlig5vtxbkhc.streamlit.app/)

---

## 📸 Screenshots

| Dashboard | Charts | AI Chat |
|-----------|--------|---------|
| ![App](assets/Screenshot 2026-03-23 103549.png) | ![Charts](assets/Screenshot 2026-03-23 103603.png) | ![overview](assets/Screenshot 2026-03-23 103702.png) | ![overview](assets/Screenshot 2026-03-23 103715.png) |
![overview](assets/Screenshot 2026-03-23 103725.png) | ![overview](assets/Screenshot 2026-03-23 103733.png) | 
![overview](assets/Screenshot 2026-03-23 103742.png) | ![Alerts](assets/Screenshot 2026-03-23 104248.png) | 
![Prediction](assets/Screenshot 2026-03-23 104304.png) |  ![Chats](assets/Screenshot 2026-03-23 104554.png)

---

## ✨ Features

- 📂 **Excel Upload** — Upload any `.xlsx` expense file
- 🧹 **Auto Data Cleaning** — Handles missing values, wrong formats, duplicates
- 🏷️ **Smart Categorization** — 55+ keywords across 11 categories
- 📊 **Deep Analysis** — Monthly, category, merchant, payment breakdowns
- 💡 **Dynamic Insights** — 20+ auto-generated financial insights
- ⚠️ **Overspending Detection** — High/Medium severity alerts
- 🔮 **ML Predictions** — Linear Regression forecasts next month spend
- 🤖 **AI Chat** — Ask GPT anything about your expenses
- 📥 **Excel Report** — Download 9-sheet formatted report
- 📄 **PDF Report** — Download clean 7-section PDF summary
- 📈 **8 Interactive Charts** — Bar, pie, line charts via Plotly

---

## 🗂️ Project Structuresmart_expense_analyzer/
│
├── agent/
│   ├── app.py               # Streamlit UI — main entry point
│   ├── charts.py            # 8 Plotly interactive charts
│   ├── claude_chat.py       # OpenAI GPT chat integration
│   └── pdf_export.py        # ReportLab PDF generator
│
├── src/
│   ├── init.py
│   ├── cleaner.py           # Data loading and cleaning
│   ├── categorizer.py       # Rule-based auto-categorization
│   ├── analyzer.py          # Monthly + category analysis
│   ├── detector.py          # Overspending detection
│   ├── insights.py          # Dynamic insight engine
│   ├── report_writer.py     # Excel report generator
│   └── predictor.py         # ML prediction (Linear Regression)
│
├── data/
│   └── my_expenses_2024.xlsx  # Sample input file
│
├── output/                    # Generated reports (git ignored)
├── main.py                    # CLI pipeline runner
├── create_dummy_data.py       # Generate test data
├── requirements.txt
├── .env                       # API keys (git ignored)
├── .gitignore
└── README.md

---

## ⚙️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Language | Python 3.10+ |
| Web UI | Streamlit |
| Data Processing | Pandas, NumPy |
| Charts | Plotly |
| Excel Output | OpenPyXL |
| PDF Output | ReportLab |
| ML Model | scikit-learn (Linear Regression) |
| AI Chat | OpenAI GPT-3.5-turbo |
| Environment | python-dotenv |

---

## 🚀 Local Setup

### 1. Clone the repository
```bashgit clone https://github.com/YOUR_USERNAME/smart-expense-analyzer.git
cd smart-expense-analyzer

### 2. Create virtual environment
```bashpython -m venv venvActivate:
Mac/Linux:
source venv/bin/activate
Windows:
venv\Scripts\activate

### 3. Install dependencies
```bashpip install -r requirements.txt

### 4. Add your API key
Create a `.env` file in root folder:OPENAI_API_KEY=sk-your-key-here
Get free API key at: https://platform.openai.com

### 5. Generate sample data (optional)
```bashpython create_dummy_data.py

### 6. Run the app
```bashstreamlit run agent/app.py

Open browser at: `http://localhost:8501`

---

## 📋 Input File Format

Your Excel file must have these columns:

| Column | Required | Example |
|--------|----------|---------|
| Date | ✅ | 2024-03-15 |
| Description | ✅ | Swiggy |
| Amount | ✅ | 350.00 |
| Category | ❌ | Food (auto-filled) |
| Payment Method | ❌ | UPI |
| Notes | ❌ | monthly |

---

## 🏷️ Supported Categories

| Category | Keywords Used |
|----------|--------------|
| 🍕 Food | Swiggy, Zomato, BigBasket, Blinkit... |
| 🚗 Travel | Uber, Ola, IRCTC, IndiGo, Petrol... |
| 🏠 Rent | House Rent, PG, Society, Lease... |
| 💡 Bills | Electricity, Jio, Airtel, Gas... |
| 🛒 Shopping | Amazon, Flipkart, Myntra, Nykaa... |
| 📺 Subscriptions | Netflix, Spotify, Hotstar... |
| 💊 Health | Apollo, Gym, Practo, 1mg... |
| 📚 Education | Udemy, Coursera, Books... |
| 💹 Investments | Zerodha, Groww, LIC, PPF... |
| 🎬 Entertainment | PVR, BookMyShow, Gaming... |
| 📦 Miscellaneous | ATM, Salon, Gift, Donation... |

---

## 📊 Output Report Sheets

| Sheet | Contents |
|-------|----------|
| 📋 Cover | Data quality stats, totals |
| 🧹 Cleaned Data | All transactions after cleaning |
| 📊 Monthly Summary | Month × Category pivot |
| 🏷️ Categories | Spend per category with % |
| 💡 Insights | 20+ dynamic insights |
| ⚠️ Alerts | Overspending by severity |
| 💳 Payments | Payment method breakdown |
| 🏪 Merchants | Top 10 merchants |
| 🔮 Predictions | ML next month forecast |

---

## 🔮 ML Model Details

- **Algorithm:** Linear Regression (scikit-learn)
- **Features:** Month index (1, 2, 3...)
- **Target:** Monthly spend per category
- **Logic:** Fits trend line, extrapolates to next month
- **Limitation:** Linear only, no seasonality
- **Future:** Can upgrade to SARIMA or Facebook Prophet

---

## 🛡️ Error Handling

| Scenario | Behavior |
|----------|----------|
| File not found | Clear error message |
| Empty file | Validation error shown |
| Missing columns | Lists missing columns |
| Wrong amount format | Coerced to NaN, row removed |
| Missing dates | Row removed, count shown |
| Duplicate rows | Auto-removed |
| Unknown merchant | Assigned Miscellaneous |
| PDF error | Graceful fallback message |

---

## 🚀 Deployment

Deployed on **Streamlit Community Cloud** (free).

See deployment steps in [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 💼 Resume Bullet Points

- Built a production-ready Smart Expense Analyzer using Python + Streamlit
  that processes 250+ transactions, auto-categorizes using 55+ keyword rules,
  and generates 20+ dynamic financial insights with zero manual intervention.

- Engineered a 7-stage modular pipeline (load → clean → categorize → analyze
  → detect → insight → predict) with full error handling, achieving 100%
  automation of personal finance analysis.

- Integrated OpenAI GPT-3.5 API to enable natural language querying of
  personal expense data, allowing users to ask questions like
  "Where did I overspend?" and receive data-grounded answers.

- Implemented scikit-learn Linear Regression model for next-month expense
  forecasting per category, with trend classification (Rising/Stable/Falling)
  and overspending alerts with High/Medium severity detection.

---

## 📝 License

MIT License — feel free to use and modify.

---

## 🙋 Author

**Your Name**
- GitHub: [AayushiJaiswal](https://github.com/AayushiJaiswal)
- LinkedIn: [linkedin.com/in/yourprofile](https://www.linkedin.com/in/aayushi-jaiswal-14480825b/)