# Purpose: Auto-assign categories based on Description keywords
CATEGORY_RULES = {
    "Food": [
        "swiggy", "zomato", "bigbasket", "blinkit", "dunzo",
        "starbucks", "cafe", "coffee", "mcdonalds", "kfc",
        "dominos", "pizza", "burger", "restaurant", "dining",
        "grocery", "supermarket", "bakery", "food", "biryani",
        "canteen", "tiffin", "lunch", "dinner", "breakfast",
    ],
    "Travel": [
        "uber", "ola", "rapido", "metro", "bus", "train",
        "railway", "irctc", "indigo", "airindia", "spicejet",
        "flight", "cab", "taxi", "petrol", "diesel", "fuel",
        "parking", "toll", "fasttag", "redbus", "makemytrip",
    ],
    "Rent": [
        "rent", "landlord", "house rent", "pg",
        "hostel", "society", "maintenance", "lease",
    ],
    "Bills": [
        "electricity", "water bill", "gas", "airtel", "jio",
        "vodafone", "bsnl", "wifi", "broadband", "internet",
        "mobile", "recharge", "dth", "cylinder", "bescom",
    ],
    "Shopping": [
        "amazon", "flipkart", "myntra", "ajio", "meesho",
        "nykaa", "decathlon", "ikea", "croma", "snapdeal",
        "shoppers stop", "lifestyle", "zara", "nike", "adidas",
    ],
    "Subscriptions": [
        "netflix", "spotify", "amazon prime", "hotstar",
        "disney", "youtube premium", "apple music", "zee5",
        "sonyliv", "notion", "zoom", "linkedin premium",
    ],
    "Health": [
        "apollo", "pharmacy", "chemist", "medplus", "1mg",
        "netmeds", "practo", "medicine", "hospital", "clinic",
        "doctor", "gym", "cult.fit", "health", "dental",
    ],
    "Education": [
        "udemy", "coursera", "skillshare", "unacademy", "byju",
        "book", "stationery", "tuition", "coaching", "exam fee",
        "college fees", "school fees", "training",
    ],
    "Investments": [
        "zerodha", "groww", "upstox", "sip", "mutual fund",
        "lic", "ppf", "nps", "fd", "fixed deposit",
        "gold", "insurance", "shares", "stock",
    ],
    "Entertainment": [
        "pvr", "inox", "movie", "cinema", "concert",
        "gaming", "steam", "playstation", "bookmyshow",
        "amusement", "bowling", "sports",
    ],
    "Miscellaneous": [
        "atm", "cash", "withdrawal", "gift", "donation",
        "salon", "spa", "haircut", "laundry", "repair",
        "bank charge", "penalty", "fine",
    ],
}
PRIORITY_ORDER = [
    "Rent",
    "Bills",
    "Subscriptions",
    "Investments",
    "Health",
    "Education",
    "Travel",
    "Food",
    "Shopping",
    "Entertainment",
    "Miscellaneous",
]
def _find_category(description: str) -> str:
    description_lower = description.lower()
    for category in PRIORITY_ORDER:
        keywords = CATEGORY_RULES[category]
        for keyword in keywords:
            if keyword in description_lower:
                return category
    return "Miscellaneous"
def categorize(df):
    print("\n🏷️  Starting auto-categorization...")
    valid_categories = set(CATEGORY_RULES.keys())
    auto_count  = 0
    kept_count  = 0
    categories   = []
    auto_flagged = []
    for _, row in df.iterrows():
        existing = str(row.get("Category", "")).strip()
        if existing and existing.title() in valid_categories:
            categories.append(existing.title())
            auto_flagged.append("No")
            kept_count += 1
        else:
            assigned = _find_category(str(row["Description"]))
            categories.append(assigned)
            auto_flagged.append("Yes")
            auto_count += 1
    df = df.copy()
    df["Category"]   = categories
    df["Auto_Tagged"] = auto_flagged

    print(f"   ✅ Already categorized : {kept_count} rows")
    print(f"   ✅ Auto-categorized    : {auto_count} rows")
    print("\n📊 Category Breakdown:")
    breakdown = df["Category"].value_counts()
    for cat, count in breakdown.items():
        bar = "█" * (count // 2)
        print(f"   {cat:<18} {count:>3} transactions  {bar}")

    return df