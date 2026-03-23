import pandas as pd
import random
from datetime import datetime, timedelta
random.seed(42)
transactions = [
    ("Swiggy",            "Food",          350),
    ("Zomato",            "Food",          420),
    ("BigBasket",         "Food",         1200),
    ("Uber",              "Travel",        250),
    ("Ola",               "Travel",        180),
    ("Petrol Pump",       "Travel",       2000),
    ("House Rent",        "Rent",        18000),
    ("Electricity Bill",  "Bills",        1200),
    ("Jio Fiber",         "Bills",         799),
    ("Amazon",            "Shopping",     1500),
    ("Flipkart",          "Shopping",     2200),
    ("Netflix",           "Subscriptions", 649),
    ("Spotify",           "Subscriptions", 119),
    ("Apollo Pharmacy",   "Health",        450),
    ("Gym Membership",    "Health",       1500),
    ("Udemy Course",      "Education",     499),
    ("Zerodha SIP",       "Investments",  5000),
    ("PVR Cinema",        "Entertainment", 600),
    ("ATM Withdrawal",    "Miscellaneous",2000),
    ("Salon",             "Miscellaneous", 700),
]
rows = []
start_date = datetime(2024, 1, 1)
for i in range(150):
    desc, cat, base_amount = random.choice(transactions)
    amount = round(base_amount * random.uniform(0.8, 1.2), 2)
    date = start_date + timedelta(days=random.randint(0, 364))
    if i == 10:
        amount = "N/A"       # wrong format
    if i == 25:
        amount = None        # missing value
    if i == 40:
        date = None          # missing date
    rows.append({
        "Date":           date,
        "Description":    desc,
        "Amount":         amount,
        "Category":       cat if random.random() > 0.2 else "",  # 20% blank
        "Payment Method": random.choice(["UPI", "Credit Card", "Debit Card", "Cash"]),
        "Notes":          random.choice(["", "monthly", "urgent", "one-time"])
    })
df = pd.DataFrame(rows)
df.to_excel("data/sample_expenses.xlsx", index=False)

print(f"✅ Sample data created!")
print(f"   Rows     : {len(df)}")
print(f"   Columns  : {list(df.columns)}")
print(f"   File     : data/sample_expenses.xlsx")