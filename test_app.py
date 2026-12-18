"""Run with: python test_app.py  (uses fake API replies, so no internet needed)"""
import app

def fake_get_json(url, params=None):
    if "geocoding" in url: return {"results": [{"name": "Delhi", "country": "India", "latitude": 1, "longitude": 2}]}
    if "open-meteo" in url: return {"current": {"temperature_2m": 21.5, "relative_humidity_2m": 40, "wind_speed_10m": 7}}
    if "restcountries" in url: return [{"name": {"common": "Japan"}, "capital": ["Tokyo"], "region": "Asia", "population": 125000000,
                                       "currencies": {"JPY": {"name": "Yen"}}, "languages": {"jpn": "Japanese"}}]
    if "frankfurter" in url: return {"rates": {"INR": 83.0}}
    if "w/api.php" in url: return ["x", ["Ada Lovelace"], [], []]
    return {"title": "Ada Lovelace", "extract": "English mathematician.", "content_urls": {"desktop": {"page": "https://en.wikipedia.org/wiki/Ada_Lovelace"}}}

app.get_json = fake_get_json
checks = {
    "Weather in Delhi today?": ("weather", "21.5"),
    "What is the capital of Japan?": ("country", "Tokyo"),
    "100 USD to INR": ("currency", "8,300.00"),
    "Who is Ada Lovelace": ("wikipedia", "mathematician"),
}
for q, (api, expect) in checks.items():
    assert app.route(q)[0] == api, q
    text, _ = app.answer(q)
    assert expect in text, (q, text)
    print("OK ", q)
print(app.route("is it raining in new delhi right now"))
