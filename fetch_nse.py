import json
import time
from datetime import datetime, timezone, timedelta
import requests

IST = timezone(timedelta(hours=5, minutes=30))
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "en-US,en;q=0.9",
    "Referer": "https://www.nseindia.com/",
}

def create_session():
    s = requests.Session()
    s.headers.update(HEADERS)
    s.get("https://www.nseindia.com", timeout=15)
    time.sleep(1.5)
    return s

def fetch_all_indices(session):
    url = "https://www.nseindia.com/api/allIndices"
    r = session.get(url, timeout=15)
    r.raise_for_status()
    return r.json().get("data", [])

def fetch_fii_dii(session):
    url = "https://www.nseindia.com/api/fiidiiTradeReact"
    r = session.get(url, timeout=15)
    r.raise_for_status()
    return r.json()

def main():
    now_ist = datetime.now(IST).strftime("%d %b %Y, %H:%M IST")
    session = create_session()

    raw_indices = fetch_all_indices(session)
    nifty = next((x for x in raw_indices if x.get("index") == "NIFTY 50"), None)
    nifty_pct = float(nifty.get("percentChange", 0.0)) if nifty else 0.0

    indices = []
    for item in raw_indices:
        name = item.get("index", "")
        if not name:
            continue
        pct = float(item.get("percentChange", 0.0))
        adv = int(item.get("advances", 0) or 0)
        dec = int(item.get("declines", 0) or 0)
        unch = int(item.get("unchanged", 0) or 0)
        rs_vs_nifty = round(pct - nifty_pct, 2)
        indices.append({
            "name": name,
            "category": item.get("key", "BROAD MARKET"),
            "last": float(item.get("last", 0.0)),
            "change_pct": round(pct, 2),
            "rs_vs_nifty": rs_vs_nifty,
            "advances": adv,
            "declines": dec,
            "unchanged": unch,
        })

    indices.sort(key=lambda x: x["rs_vs_nifty"], reverse=True)

    fii_dii = []
    try:
        fii_dii = fetch_fii_dii(session)
    except Exception:
        pass

    payload = {
        "updated_at": now_ist,
        "nifty_50_change_pct": round(nifty_pct, 2),
        "indices": indices,
        "fii_dii": fii_dii,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)

    print(f"Saved {len(indices)} indices at {now_ist}")

if __name__ == "__main__":
    main()
