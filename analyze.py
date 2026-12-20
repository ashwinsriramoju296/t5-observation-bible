import csv
import json
import urllib.request


def get(url):
    return json.load(urllib.request.urlopen(url, timeout=60))


def neows():
    d = get("https://api.nasa.gov/neo/rest/v1/feed?start_date=2026-12-18&end_date=2026-12-20&api_key=DEMO_KEY")
    objs = [o for v in d["near_earth_objects"].values() for o in v]
    objs.sort(key=lambda o: float(o["close_approach_data"][0]["miss_distance"]["kilometers"]))
    haz = [o["name"] for o in objs if o["is_potentially_hazardous_asteroid"]]
    print("NeoWs count", d["element_count"], "hazardous", haz)
    for o in objs[:3]:
        ca = o["close_approach_data"][0]
        print(o["name"], round(o["estimated_diameter"]["meters"]["estimated_diameter_max"], 1), ca["miss_distance"]["kilometers"], ca["relative_velocity"]["kilometers_per_hour"], ca["close_approach_date_full"])


def power():
    url = "https://power.larc.nasa.gov/api/temporal/daily/point?parameters=ALLSKY_SFC_SW_DWN,T2M&community=RE&longitude=47.98&latitude=29.37&start=20261201&end=20261219&format=JSON"
    p = get(url)["properties"]["parameter"]
    for k, v in p.items():
        vals = [(a, b) for a, b in v.items() if b > -900]
        print(k, "n", len(vals), "min", min(vals, key=lambda x: x[1]), "max", max(vals, key=lambda x: x[1]), "missing", [a for a, b in v.items() if b <= -900])


def heart(path="day01/heart_cleveland.data"):
    cols = "age sex cp trestbps chol fbs restecg thalach exang oldpeak slope ca thal num".split()
    rows = [dict(zip(cols, r)) for r in csv.reader(open(path)) if r]
    dis = sum(1 for r in rows if r["num"] != "0")
    chol = [float(r["chol"]) for r in rows]
    print("UCI heart n", len(rows), "disease", dis, round(100 * dis / len(rows), 1), "pct", "chol>=240", sum(c >= 240 for c in chol), "missing ca", sum(r["ca"] == "?" for r in rows), "missing thal", sum(r["thal"] == "?" for r in rows))


if __name__ == "__main__":
    neows()
    power()
    heart()
