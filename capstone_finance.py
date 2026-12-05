"""
ISM2411 Capstone — Small-Business Loan Portfolio Analysis
Author: Ayme Maradiaga
Date: December 7, 2026

Business Questions:
1. How does the default rate change as credit scores fall?
2. Which industries make the bank money, and which lose it?
3. Do riskier borrowers pay enough extra interest to cover the losses?
4. Is the Restaurant industry's poor performance just a credit-score
problem, or is the industry itself risky?

AI Disclosure: I used AI to help plan the analysis,
explain each step to me. I ran the
code myself, checked the numbers, and can explain every section.
"""

import os

import pandas as pd
import matplotlib.pyplot as plt

# Make sure the output folders exist so the script runs on a fresh download
os.makedirs("charts", exist_ok=True)
os.makedirs("data", exist_ok=True)

# chart colors
BLUE = "#2E6F9E"
RED = "#C0392B"
GRAY = "#7F8C8D"


def money(x):
    """Format a number as dollars with a minus sign in front for negatives."""
    return f"-${abs(x):,.0f}" if x < 0 else f"${x:,.0f}"


def mm(x):
    """Chart-label version of money in millions, e.g. -\\$4.6M.
    The backslash stops matplotlib from reading '$...$' as math formatting."""
    sign = "-" if x < 0 else ""
    return f"{sign}\\${abs(x) / 1e6:,.1f}M"

# 1. LOAD
DATA_FILE = "data/capstone_finance.csv"
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# DATA QUALITY ISSUES OBSERVED BEFORE CLEANING (M13 notes):
#   - Column names have spaces and capitals ("Loan Amount", "Loan Status")
#   - "Loan Amount" and "Profit" are text with "$" and commas; negatives look like "-$84,596.43"
#   - "Application Date" has blanks, junk ("TBD", "pending", "unknown", "00/00/0000",
#     "2025-13-01") and dates typed other ways ("03/14/2025", "March 29 2025")
#   - "Industry" has wrong capitals, extra spaces, and misspellings ("Resturants", "constrction")
#   - "Region" has 128 blanks; "Credit Score" has 91 blanks
#   - 40 exact duplicate rows
#   - "Employees" has an impossible value of 9999 (a placeholder someone typed)

# 2. CLEAN
# Document every decision with a comment explaining WHY.

# Standardize column names: lowercase and underscores are easier to type in code
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Remove duplicate rows
# Reason: a loan appearing twice would double-count its profit or loss.
# (Every loan_id should be unique, so we verify that right after.)

before = len(df)
df = df.drop_duplicates()
print(f"\nDuplicates removed: {before - len(df)}")
print("Loan IDs all unique:", df["loan_id"].is_unique)

# Fix money columns: strip "$" and "," then convert to float.
# Negatives are written "-$84,596.43"; removing "$" and "," leaves "-84596.43",
# which converts to a negative number correctly.
for col in ["loan_amount", "profit"]:
    df[col] = df[col].str.replace("$", "", regex=False)
    df[col] = df[col].str.replace(",", "", regex=False).astype(float)

# KEEP negative profits
# Reason: negative profit = money the bank lost on a defaulted loan. That is exactly
# what Questions 1-4 are about, so deleting those rows would hide the losses.
print("\nProfit range by loan status (negatives should only be Defaults):")
print(df.groupby("loan_status")["profit"].agg(["min", "max"]))

# Parse application_date: three formats are in the file, so try each one.
# Anything that matches none ("TBD", "pending", "00/00/0000", "2025-13-01"...)
# becomes NaT (missing date) instead of crashing.
raw_dates = df["application_date"]
parsed = pd.to_datetime(raw_dates, format="%Y-%m-%d", errors="coerce")
parsed = parsed.combine_first(pd.to_datetime(raw_dates, format="%m/%d/%Y", errors="coerce"))
parsed = parsed.combine_first(pd.to_datetime(raw_dates, format="%B %d %Y", errors="coerce"))
df["application_date"] = parsed
print("\nLoans with an unusable application date:", df["application_date"].isna().sum())

# Do NOT drop rows with missing dates
# Reason: none of my questions depend on the date, and each of these rows still
# has a valid status, profit and credit score. Dropping them would throw away real loans.

# Fix industry typos: case and spaces first, then the misspellings value_counts() shows
df["industry"] = df["industry"].str.strip().str.title()
print("\nIndustry values after strip/title:")
print(df["industry"].value_counts())
df["industry"] = df["industry"].replace({"Resturants": "Restaurants", "Constrction": "Construction"})
print("Industries after fixing typos:", df["industry"].nunique(), "(should be 8)")

# Missing region: label as "Unknown" instead of dropping
# Reason: region is not used in my questions, and the loans' profit still counts.
df["region"] = df["region"].fillna("Unknown")

# Missing credit_score: leave blank (do NOT fill with the median)
# Reason: credit score is the key risk variable in Questions 1, 3 and 4.
# Filling 91 loans with an "average" score would invent data and blur the risk tiers.
# Those loans stay in the industry analysis (Question 2), which does not use credit score.

# Impossible values that describe() reveals
# Reason: 9999 employees is a placeholder someone typed, not a real small business.
# I set it to missing rather than deleting the loan, since its profit is still real.
print("\nEmployees before fix (max):", df["employees"].max())
df.loc[df["employees"] == 9999, "employees"] = pd.NA
print("Employees after fix (max):", df["employees"].max())
# Note: employees == 0 is kept; a sole proprietor with no staff is realistic.

print("\nClean shape:", df.shape)

# 3. DERIVED COLUMNS
# 1 if the loan defaulted, 0 otherwise. The average of this column = default rate.
df["is_default"] = (df["loan_status"] == "Default").astype(int)

# Credit score bands (ordered from riskiest to safest)
bins = [0, 579, 619, 659, 699, 739, 900]
labels = ["Below 580", "580-619", "620-659", "660-699", "700-739", "740+"]
df["credit_band"] = pd.cut(df["credit_score"], bins=bins, labels=labels)

# Split borrowers at the median credit score for Question 4
median_score = df["credit_score"].median()
df["score_group"] = df["credit_score"].apply(
    lambda s: pd.NA if pd.isna(s) else ("Lower scores" if s < median_score else "Higher scores")
)

# 4. DESCRIPTIVE SUMMARY
print("\nDescriptive stats (clean):")
print(df.describe())

total_loans = len(df)
total_profit = df["profit"].sum()
overall_default_rate = df["is_default"].mean()
print(f"\nTotal loans: {total_loans:,}")
print(f"Total portfolio profit: {money(total_profit)}")
print(f"Overall default rate: {overall_default_rate:.1%}")
print("\nLoan status counts:")
print(df["loan_status"].value_counts())
print("\nProfit by region:")
print(df.groupby("region")["profit"].sum().sort_values(ascending=False))

# 5. BUSINESS QUESTION 1 
# Q1: How does the default rate change as credit scores fall?
# Only loans that have a credit score can be used there.
scored = df.dropna(subset=["credit_score"])
q1 = scored.groupby("credit_band", observed=True).agg(
    loans=("loan_id", "count"),
    default_rate=("is_default", "mean"),
)
print("\nQ1 - Default rate by credit band:")
print(q1)

fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.bar(q1.index.astype(str), q1["default_rate"] * 100, color=BLUE)
ax.axhline(overall_default_rate * 100, color=RED, linestyle="--", linewidth=1.5,
           label=f"Portfolio average ({overall_default_rate:.1%})")
for bar, rate in zip(bars, q1["default_rate"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
            f"{rate:.1%}", ha="center", fontsize=10)
plt.title("Default Rate Rises Sharply as Credit Scores Fall")
plt.xlabel("Borrower credit score band")
plt.ylabel("Default rate (% of loans)")
plt.legend()
plt.tight_layout()
plt.savefig("charts/q1_default_rate_by_credit.png", dpi=150, bbox_inches="tight")
plt.show()
# Finding: Borrowers below 660 default at roughly 13-27%, versus about 3% for 740+ borrowers.

# 6. BUSINESS QUESTION 2 
# Q2: Which industries make the bank money, and which lose it?

q2 = df.groupby("industry").agg(
    loans=("loan_id", "count"),
    total_profit=("profit", "sum"),
    avg_profit=("profit", "mean"),
    default_rate=("is_default", "mean"),
).sort_values("total_profit")
print("\nQ2 - Profit by industry:")
print(q2)

fig, ax = plt.subplots(figsize=(9, 5))
colors = [RED if v < 0 else BLUE for v in q2["total_profit"]]
bars = ax.barh(q2.index, q2["total_profit"] / 1e6, color=colors)
ax.axvline(0, color="black", linewidth=0.8)
for bar, v in zip(bars, q2["total_profit"]):
    offset = 0.08 if v >= 0 else -0.08
    ax.text(v / 1e6 + offset, bar.get_y() + bar.get_height() / 2,
            mm(v), va="center", ha="left" if v >= 0 else "right", fontsize=10)
worst = q2.index[0]
best = q2.index[-1]
plt.title(f"{worst} Lose {mm(-q2['total_profit'].iloc[0])} While {best} Earns {mm(q2['total_profit'].iloc[-1])}")
plt.xlabel("Total profit to date ($ millions; negative = net loss)")
plt.ylabel("Industry")
ax.set_xlim(q2["total_profit"].min() / 1e6 - 1.2, q2["total_profit"].max() / 1e6 + 1.2)
plt.tight_layout()
plt.savefig("charts/q2_profit_by_industry.png", dpi=150, bbox_inches="tight")
plt.show()
# Finding: 4 of 8 industries lose money; Restaurants lose about $4.6M

# 7. BUSINESS QUESTION 3
# Q3: Do riskier borrowers pay enough extra interest to cover the losses?
q3 = scored.groupby("credit_band", observed=True).agg(
    loans=("loan_id", "count"),
    avg_rate=("interest_rate", "mean"),
    total_profit=("profit", "sum"),
    avg_profit=("profit", "mean"),
)
print("\nQ3 - Interest rate and profit by credit band:")
print(q3)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

ax1.bar(q3.index.astype(str), q3["avg_rate"], color=BLUE)
for i, v in enumerate(q3["avg_rate"]):
    ax1.text(i, v + 0.2, f"{v:.1f}%", ha="center", fontsize=10)
ax1.margins(y=0.1)
ax1.set_title("Riskier Borrowers DO Pay Higher Rates")
ax1.set_xlabel("Credit score band")
ax1.set_ylabel("Average interest rate (%)")
ax1.tick_params(axis="x", rotation=30)

colors = [RED if v < 0 else BLUE for v in q3["total_profit"]]
ax2.bar(q3.index.astype(str), q3["total_profit"] / 1e6, color=colors)
ax2.axhline(0, color="black", linewidth=0.8)
for i, v in enumerate(q3["total_profit"]):
    ax2.text(i, v / 1e6 + (0.1 if v >= 0 else -0.25), mm(v), ha="center", fontsize=10)
ax2.margins(y=0.15)  # leave room so the value labels do not touch the edges
ax2.set_title("...But Not Enough: Scores Under 700 Lose Money")
ax2.set_xlabel("Credit score band")
ax2.set_ylabel("Total profit ($ millions; negative = net loss)")
ax2.tick_params(axis="x", rotation=30)

plt.suptitle("Q3: Does Higher Interest Cover the Extra Risk?", fontsize=14)
plt.tight_layout()
plt.savefig("charts/q3_interest_vs_profit.png", dpi=150, bbox_inches="tight")
plt.show()
# Finding: Borrowers under 620 pay 13-15% interest about double the 7% paid by 740+ borrowers,
# the bank still loses money on every band below 700.

low_risk = scored[scored["credit_score"] < 700]
high_risk_profit = low_risk["profit"].sum()
print(f"\nQ3 - All loans with score < 700: {len(low_risk):,} loans, profit {money(high_risk_profit)}")
print(f"Q3 - All loans with score >= 700: {len(scored) - len(low_risk):,} loans, "
      f"profit {money(scored['profit'].sum() - high_risk_profit)}")


# 8. BUSINESS QUESTION 4 
# Q4: Is the Restaurant industry's poor performance just a credit-score problem,
# or is the industry itself risky?
# Compare default rates by industry for lower-score vs higher-score borrowers.

q4 = scored.dropna(subset=["score_group"]).pivot_table(
    index="industry", columns="score_group", values="is_default", aggfunc="mean"
).sort_values("Higher scores", ascending=False)
print("\nQ4 - Default rate by industry and credit group "
      f"(split at median score {median_score:.0f}):")
print(q4)
print("\nAverage credit score by industry (nearly identical):")
print(scored.groupby("industry")["credit_score"].mean().round(1))

fig, ax = plt.subplots(figsize=(10, 5.5))
x = range(len(q4))
w = 0.38
ax.bar([i - w / 2 for i in x], q4["Higher scores"] * 100, width=w, color=BLUE,
       label=f"Higher scores ({median_score:.0f}+)")
ax.bar([i + w / 2 for i in x], q4["Lower scores"] * 100, width=w, color=RED,
       label=f"Lower scores (under {median_score:.0f})")
for i, (hi, lo) in enumerate(zip(q4["Higher scores"], q4["Lower scores"])):
    ax.text(i - w / 2, hi * 100 + 0.5, f"{hi:.0%}", ha="center", fontsize=9)
    ax.text(i + w / 2, lo * 100 + 0.5, f"{lo:.0%}", ha="center", fontsize=9)
ax.set_xticks(list(x))
ax.set_xticklabels(q4.index, rotation=25, ha="right")
plt.title("Restaurants Default Most, Even Among Higher-Score Borrowers")
plt.xlabel("Industry")
plt.ylabel("Default rate (% of loans)")
plt.legend()
plt.tight_layout()
plt.savefig("charts/q4_restaurants_credit_vs_industry.png", dpi=150, bbox_inches="tight")
plt.show()
# Finding: Restaurants default rate among higher-score borrowers (~12%) is higher than the
# default rate of lower-score borrowers in Healthcare, Technology and Professional Services,
# so the problem is the industry not just credit scores.


# ── 9. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")