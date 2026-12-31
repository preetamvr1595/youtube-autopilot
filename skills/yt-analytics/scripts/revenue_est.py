#!/usr/bin/env python3
"""12-month YouTube RPM, Shorts & sponsorship revenue forecaster (conservative/realistic/breakout).

  python revenue_est.py --monthly-views 100000 --niche tech --geo india --out forecast.json
"""
import argparse
import json
from pathlib import Path

LONG_RPM = {"finance": 14.0, "saas": 11.5, "tech": 7.0, "education": 5.5, "productivity": 6.0, "gaming": 2.8, "entertainment": 3.2}
SHORTS_RPM = 0.08
GEO_MULT = {"global": 1.0, "us_uk": 1.4, "india": 0.25, "latam": 0.40, "mixed": 0.70}


def forecast_revenue(monthly_views, niche="tech", geo="global", shorts_share=0.5, sponsor_deals_per_mo=1, growth_mo_pct=12.0):
    base_rpm = LONG_RPM.get(niche, 5.0) * GEO_MULT.get(geo, 1.0)
    s_rpm = SHORTS_RPM * GEO_MULT.get(geo, 1.0)
    scenarios = {}
    for label, mult in (("conservative", 0.6), ("realistic", 1.0), ("breakout", 2.2)):
        months = []
        v = float(monthly_views) * mult
        total_yr = 0.0
        for m in range(1, 13):
            long_v = v * (1.0 - shorts_share)
            short_v = v * shorts_share
            adsense = (long_v / 1000.0) * base_rpm + (short_v / 1000.0) * s_rpm
            sponsor = sponsor_deals_per_mo * (v / 1000.0) * (base_rpm * 2.1) if v >= 10000 else 0.0
            mo_total = round(adsense + sponsor, 2)
            total_yr += mo_total
            months.append({"month": m, "views": int(v), "adsense_usd": round(adsense, 2), "sponsor_usd": round(sponsor, 2), "total_usd": mo_total})
            v *= 1.0 + (growth_mo_pct / 100.0) * mult
        scenarios[label] = {"annual_total_usd": round(total_yr, 2), "month_12_usd": months[-1]["total_usd"], "months": months}
    return {"niche": niche, "geo": geo, "effective_long_rpm_usd": round(base_rpm, 2), "scenarios": scenarios}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--monthly-views", type=int, required=True)
    ap.add_argument("--niche", choices=list(LONG_RPM.keys()), default="tech")
    ap.add_argument("--geo", choices=list(GEO_MULT.keys()), default="global")
    ap.add_argument("--shorts-share", type=float, default=0.5)
    ap.add_argument("--sponsors-per-month", type=int, default=1)
    ap.add_argument("--growth-pct", type=float, default=12.0)
    ap.add_argument("--out")
    a = ap.parse_args()

    rep = forecast_revenue(a.monthly_views, a.niche, a.geo, a.shorts_share, a.sponsors_per_month, a.growth_pct)
    for k in ("conservative", "realistic", "breakout"):
        s = rep["scenarios"][k]
        print(f"{k:14s}: 12mo=${s['annual_total_usd']:,.2f}  (Month 12=${s['month_12_usd']:,.2f})")
    if a.out:
        Path(a.out).write_text(json.dumps(rep, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
