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

AI Disclosure: I used Claude (an AI assistant) to help plan the analysis,
write the first draft of this code, and explain each step to me. I ran the
code myself, checked the numbers, and can explain every section.
[Edit this so it accurately describes what YOU did.]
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