#!/usr/bin/env python3
"""Cron nguồn giá ZCalendar: vàng (vang.today), BTC (CoinGecko),
xăng dầu VN (bảng Petrolimex qua baohatinh), dầu thế giới (vang.today XAU? no).
Ghi prices.json tĩnh cho GitHub Pages. Không nhúng khóa API."""
import json, re, sys, urllib.request
from datetime import datetime, timezone, timedelta

VN = timezone(timedelta(hours=7))

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "ZCalendar-price-cron"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "ignore")

def main():
    out = {"updatedAt": datetime.now(VN).isoformat(timespec="seconds"),
           "gold": [], "fuelVn": [], "oilWorld": [], "btc": []}
    # Vàng VN + thế giới
    try:
        d = json.loads(get("https://www.vang.today/api/prices"))
        names = {"SJ9999": "SJC", "DOJINHTV": "DOJI", "PQHNVM": "PNJ",
                 "BTSJC": "Bảo Tín Minh Châu", "VIETTINMSJC": "VietinBank Gold"}
        for code, name in names.items():
            p = d["prices"].get(code)
            if p:
                out["gold"].append({"name": name, "buy": p["buy"], "sell": p["sell"],
                                    "change": p.get("change_sell", 0), "unit": "đồng/lượng"})
        x = d["prices"].get("XAUUSD")
        if x:
            out["oilWorld"].append({"name": "Vàng thế giới XAU/USD", "buy": x["buy"],
                                    "sell": x["sell"], "change": x.get("change_sell", 0),
                                    "unit": "USD/oz"})
    except Exception as e:
        print("gold fail", e, file=sys.stderr)
    # BTC
    try:
        d = json.loads(get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd,vnd"))
        b = d["bitcoin"]
        out["btc"].append({"name": "Bitcoin (BTC)", "buy": b["usd"], "sell": b["usd"],
                           "change": 0, "unit": "USD"})
        out["btc"].append({"name": "Bitcoin (BTC) quy VND", "buy": b["vnd"], "sell": b["vnd"],
                           "change": 0, "unit": "đồng"})
    except Exception as e:
        print("btc fail", e, file=sys.stderr)
    # Xăng dầu VN vùng 1 (Petrolimex)
    try:
        html = get("https://baohatinh.vn/tv/gia-xang-dau")
        fuels = [("Xăng E10 RON 95-III", r"E10 RON 95-III[^0-9]*([0-9]{2}\.[0-9]{3})"),
                 ("Xăng E5 RON 92-II", r"E5 RON 92[^0-9]*([0-9]{2}\.[0-9]{3})"),
                 ("Dầu diesel 0,05S-II", r"diesel 0,05S[^0-9]*([0-9]{2}\.[0-9]{3})")]
        for name, pat in fuels:
            m = re.search(pat, html, re.I)
            if m:
                price = int(m.group(1).replace(".", ""))
                out["fuelVn"].append({"name": name + " (vùng 1)", "buy": price,
                                      "sell": price, "change": 0, "unit": "đồng/lít"})
    except Exception as e:
        print("fuel fail", e, file=sys.stderr)
    with open("prices.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: len(v) for k, v in out.items() if isinstance(v, list)}))

if __name__ == "__main__":
    main()
