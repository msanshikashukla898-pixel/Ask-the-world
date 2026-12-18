"""
Ask the World 🌍 - a beginner-friendly app that answers real-world questions
using four FREE APIs (no API key or signup needed):

  1. Open-Meteo       -> weather
  2. REST Countries   -> country facts (capital, population, ...)
  3. Frankfurter      -> currency conversion
  4. Wikipedia        -> "who/what is ...?" questions

How it works (3 steps):
  question -> route() decides which API to use -> that function calls the API -> show the answer
"""
import re
import requests
import streamlit as st

# ---------- STEP 1: a tiny helper that calls any API and returns JSON ----------
def get_json(url, params=None):
    response = requests.get(url, params=params, timeout=10,
                            headers={"User-Agent": "ask-the-world-student-project"})
    response.raise_for_status()          # raises an error if the API says "not found" etc.
    return response.json()


# ---------- STEP 2: one function per API ----------
def weather(place):
    """Open-Meteo: first find the city's latitude/longitude, then ask for the weather."""
    geo = get_json("https://geocoding-api.open-meteo.com/v1/search", {"name": place, "count": 1})
    if not geo.get("results"):
        return f"I couldn't find a place called '{place}'. Try a bigger city name."
    city = geo["results"][0]
    data = get_json("https://api.open-meteo.com/v1/forecast", {
        "latitude": city["latitude"], "longitude": city["longitude"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m", "timezone": "auto"})
    now = data["current"]
    return (f"🌤️ **Weather in {city['name']}, {city.get('country', '')}**\n\n"
            f"- Temperature: **{now['temperature_2m']} °C**\n"
            f"- Humidity: {now['relative_humidity_2m']} %\n"
            f"- Wind speed: {now['wind_speed_10m']} km/h")


def country(name):
    """REST Countries: returns facts about a country."""
    data = get_json(f"https://restcountries.com/v3.1/name/{name}",
                    {"fields": "name,capital,population,region,currencies,languages"})
    c = data[0]
    money = ", ".join(f"{v['name']} ({k})" for k, v in c.get("currencies", {}).items())
    langs = ", ".join(c.get("languages", {}).values())
    return (f"🌍 **{c['name']['common']}**\n\n"
            f"- Capital: {', '.join(c.get('capital', ['n/a']))}\n"
            f"- Region: {c['region']}\n"
            f"- Population: {c['population']:,}\n"
            f"- Currency: {money}\n"
            f"- Languages: {langs}")


CURRENCY_NAMES = {"dollar": "USD", "dollars": "USD", "rupee": "INR", "rupees": "INR", "euro": "EUR",
                  "euros": "EUR", "pound": "GBP", "pounds": "GBP", "yen": "JPY", "yuan": "CNY"}

def currency(amount, from_cur, to_cur):
    """Frankfurter: live exchange rates published by the European Central Bank."""
    f = CURRENCY_NAMES.get(from_cur, from_cur.upper())
    t = CURRENCY_NAMES.get(to_cur, to_cur.upper())
    if len(f) != 3 or len(t) != 3:
        return "I only understand currencies like USD, INR, EUR, GBP, JPY. Try: *100 usd to inr*"
    last_error = None
    for host in ("https://api.frankfurter.dev/v1", "https://api.frankfurter.app"):   # backup host
        try:
            rate = get_json(f"{host}/latest", {"base": f, "symbols": t})["rates"][t]
            return f"💱 **{amount:,.2f} {f} = {amount * rate:,.2f} {t}**\n\n(1 {f} = {rate} {t})"
        except requests.RequestException as e:
            last_error = e
    raise last_error


def wikipedia(topic):
    """Wikipedia: search for the best matching page, then fetch its short summary."""
    search = get_json("https://en.wikipedia.org/w/api.php",
                      {"action": "opensearch", "search": topic, "limit": 1, "format": "json"})
    if not search[1]:
        return f"I couldn't find anything about '{topic}'."
    title = search[1][0]
    page = get_json("https://en.wikipedia.org/api/rest_v1/page/summary/" + title.replace(" ", "_"))
    return f"📖 **{page['title']}**\n\n{page['extract']}\n\n[Read more on Wikipedia]({page['content_urls']['desktop']['page']})"


# ---------- STEP 3: the "brain" - decide which API fits the question ----------
def route(question):
    """Returns (api_name, arguments). Simple keyword rules, easy to read and extend."""
    q = question.lower().strip().rstrip("?")

    m = re.search(r"(\d+(?:\.\d+)?)\s*([a-z]{3,10})\s+(?:to|in|into)\s+([a-z]{3,10})", q)
    if m:                                                    # e.g. "100 usd to inr"
        return "currency", (float(m.group(1)), m.group(2), m.group(3))

    if re.search(r"\b(weather|temperature|rain|raining|hot|cold|forecast)\b", q):
        place = re.search(r"\b(?:in|at|for)\s+(.+)$", q)
        place = re.sub(r"\b(today|now|right now|tonight|tomorrow)\b", "", place.group(1)).strip() if place else ""
        return "weather", place

    if re.search(r"\b(capital|population|language|languages|currency|continent|country)\b", q):
        name = re.search(r"\b(?:of|in)\s+(.+)$", q)
        return "country", name.group(1).strip() if name else ""

    topic = re.sub(r"^(who is|who was|what is|what are|what was|tell me about|explain|define)\s+", "", q)
    return "wikipedia", topic


def answer(question):
    """Runs route() and calls the right API. Returns (text, api_name)."""
    api, args = route(question)
    if not args:
        return "Please add a place or name to your question, e.g. *weather in Delhi*.", api
    try:
        if api == "currency":
            return currency(*args), "Frankfurter"
        if api == "weather":
            return weather(args), "Open-Meteo"
        if api == "country":
            return country(args), "REST Countries"
        return wikipedia(args), "Wikipedia"
    except requests.RequestException:
        return "😕 I couldn't get an answer. Check the spelling or your internet and try again.", api


# ---------- STEP 4: the web page ----------
def main():
    st.set_page_config(page_title="Ask the World", page_icon="🌍")
    st.title("🌍 Ask the World")
    st.caption("Ask a real-world question. I pick a free API, fetch live data, and answer.")

    examples = ["Weather in Delhi", "Capital of Japan", "100 USD to INR", "Who is Ada Lovelace"]
    cols = st.columns(len(examples))
    for col, ex in zip(cols, examples):
        if col.button(ex):
            st.session_state.q = ex           # clicking an example fills the box

    q = st.text_input("Your question", key="q", placeholder="e.g. population of India")
    if q:
        with st.spinner("Looking it up..."):
            text, source = answer(q)
        st.markdown(text)
        st.caption(f"Source: {source} API")

    with st.expander("ℹ️ What can I ask?"):
        st.write("**Weather** (weather in Paris) · **Countries** (capital of Brazil, population of India) · "
                 "**Money** (50 eur to usd) · **Anything else** (who is Albert Einstein, what is photosynthesis)")


if __name__ == "__main__":
    main()
