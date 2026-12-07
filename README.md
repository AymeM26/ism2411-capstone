# ISM2411 Capstone — Small-Business Loan Portfolio Analysis

[![Capstone video](https://img.youtube.com/vi/4xeK8mNaR8c/0.jpg)](https://www.youtube.com/watch?v=4xeK8mNaR8c)

## How to run it
1. Install Python 3 and the required packages: `pip install pandas matplotlib`
2. Keep the folder layout as-is (the raw data is in `data/capstone_finance.csv`).
3. From this project folder, run: `python3 capstone_AymeMaradiaga.py`
4. Close each chart window as it pops up; the script then continues to the next chart.
5. Output: 4 charts saved in `charts/`, a cleaned dataset in `data/clean_data.csv`, and printed results in the terminal.

## What's inside
- `capstone_AymeMaradiaga.py` — loads, cleans, analyzes, and charts the data (every cleaning step is commented)
- `charts/` — one PNG per business question
- `data/` — raw `capstone_finance.csv` and the output `clean_data.csv`

## Business questions
1. How does the default rate change as credit scores fall?
2. Which industries make the bank money, and which lose it?
3. Do riskier borrowers pay enough extra interest to cover the losses?
4. Is the Restaurant industry's poor performance just a credit-score problem, or is the industry itself risky?
