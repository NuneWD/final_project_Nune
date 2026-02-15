import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# =========================
# CREATE DATABASE
# =========================

conn = sqlite3.connect("sales.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY,
    customer TEXT,
    country TEXT,
    category TEXT,
    price REAL,
    quantity INTEGER
)
""")

# Clear old data to avoid duplicates
cursor.execute("DELETE FROM sales")

# Insert sample data
data = [
    ("Alice", "USA", "Electronics", 800, 1),
    ("Bob", "USA", "Clothing", 200, 3),
    ("Marco", "Italy", "Electronics", 500, 2),
    ("Luca", "Italy", "Food", 50, 10),
    ("John", "USA", "Electronics", 1200, 1),
    ("Emma", "UK", "Clothing", 300, 2),
    ("Sophia", "USA", "Food", 100, 5),
    ("Carlos", "Spain", "Electronics", 900, 1),
    ("Anna", "Germany", "Clothing", 250, 4),
    ("David", "USA", "Electronics", 1500, 1)
]

cursor.executemany("""
INSERT INTO sales (customer, country, category, price, quantity)
VALUES (?, ?, ?, ?, ?)
""", data)

conn.commit()

# =========================
# LOAD DATA INTO PANDAS
# =========================

df = pd.read_sql("SELECT * FROM sales", conn)

# Create revenue column
df["revenue"] = df["price"] * df["quantity"]



import numpy as np

# Convert revenue column to a NumPy array
revenue_array = np.array(df["revenue"])

# Optional: calculate statistics
mean_revenue = np.mean(revenue_array)
median_revenue = np.median(revenue_array)
std_revenue = np.std(revenue_array)

print(f"Revenue Stats -> Mean: {mean_revenue}, Median: {median_revenue}, Std Dev: {std_revenue}")



# =========================
# CREATE PIE CHART
# =========================

country_revenue = df.groupby("country")["revenue"].sum()
percentage = (country_revenue / country_revenue.sum()) * 100

plt.figure(figsize=(7,7))

colors = ["#4CAF50", "#2196F3", "#FFC107", "#FF5722", "#9C27B0"]

plt.pie(
    percentage,
    labels=percentage.index,
    autopct="%1.1f%%",
    startangle=90,
    colors=colors
)

plt.title("Revenue Percentage by Country")

plt.savefig("pie_chart.png")
plt.close()


revenue_array = df["revenue"].values

plt.figure(figsize=(7,5))

# Create histogram
counts, bins, patches = plt.hist(revenue_array, bins=5, edgecolor="black")

# Colors for each bar
colors = ["#4CAF50", "#2196F3", "#FF9800", "#9C27B0", "#F44336"]

# Apply colors
for patch, color in zip(patches, colors):
    patch.set_facecolor(color)

plt.title("Revenue Distribution Histogram")
plt.xlabel("Revenue")
plt.ylabel("Frequency")

plt.savefig("revenue_histogram.png")
plt.close()


# =========================
# STYLE TABLE
# =========================

styled = (
    df.style
    .background_gradient(subset=["revenue"], cmap="viridis")
    .set_table_styles([
        {"selector": "table", "props": [
            ("border-collapse", "collapse"),
            ("font-family", "Arial")
        ]},
        {"selector": "th", "props": [
            ("background-color", "#2c3e50"),
            ("color", "white"),
            ("border", "1px solid black"),
            ("padding", "8px"),
            ("text-align", "center")
        ]},
        {"selector": "td", "props": [
            ("border", "1px solid black"),
            ("padding", "8px"),
            ("text-align", "center")
        ]},
        {"selector": "tbody tr:nth-child(even)", "props": [
            ("background-color", "#f2f2f2")
        ]}
    ])
)

# =========================
# CREATE FINAL HTML REPORT
# =========================

html_content = f"""
<html>
<head>
    <title>Sales Report</title>
</head>

<body style="font-family: Arial; background-color:#f5f7fa;">

<h1 style="text-align:center;">Sales Analysis Report</h1>

<div style="display:flex; justify-content:center; gap:50px; align-items:flex-start;">

    <div>
        <h2 style="text-align:center;">Sales Table</h2>
        {styled.to_html()}
    </div>

    <div style="text-align:center;">
        <h2>Revenue Percentage by Country</h2>
        <img src="pie_chart.png" width="450">

        <h2>Revenue Distribution Histogram</h2>
        <img src="revenue_histogram.png" width="450">

    </div>

</div>

</body>
</html>
"""

with open("report.html", "w") as f:
    f.write(html_content)

conn.close()

print("Report created successfully: report.html")
