# 🌍 Ask the World
Beginner-friendly Python app that answers real-world questions with 4 free APIs (no keys needed).

| Question type | Example | API |
|---|---|---|
| Weather | `weather in Mumbai` | Open-Meteo |
| Countries | `capital of France`, `population of India` | REST Countries |
| Currency | `100 usd to inr` | Frankfurter |
| General knowledge | `who is Albert Einstein` | Wikipedia |

## Run on your computer
```bash
pip install -r requirements.txt
streamlit run app.py
```
Optional offline check: `python test_app.py`

## Put it online (free)
1. Unzip, then upload the **contents** (`app.py`, `requirements.txt`, ...) to a GitHub repo — not the zip.
2. On share.streamlit.io choose **Create app**, pick the repo, main file `app.py`, Python 3.12.

## How the code works (`app.py`)
`route()` reads the question and picks an API → one small function calls that API → `answer()` returns the text → `main()` shows it.

## Add your own API (try this as an exercise!)
1. Write a function like `weather()` that calls your API and returns text.
2. Add a keyword rule for it inside `route()`.
3. Add one `if` line for it inside `answer()`.
