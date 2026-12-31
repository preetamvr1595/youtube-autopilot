#!/usr/bin/env python3
"""Sponsor CPM valuation, outreach pitch, HTML Media Kit & retention-safe 30s ad-read builder.

  python sponsor.py --channel "Tech Tips" --avg-views 20000 --niche tech --geo global --out-dir media_kit/
"""
import argparse
import html
import json
from pathlib import Path

BASE_CPM = {
    "finance": 45, "saas": 42, "tech": 32, "education": 24,
    "productivity": 26, "fitness": 20, "gaming": 12, "entertainment": 14,
}
GEO_MULT = {"global": 1.0, "us_uk": 1.35, "india": 0.32, "latam": 0.45, "mixed": 0.72}


def build_media_kit(channel, avg_views, niche="tech", geo="global", brand="Your Brand"):
    cpm = BASE_CPM.get(niche, 22) * GEO_MULT.get(geo, 1.0)
    dedicated_mid = round((avg_views / 1000.0) * cpm, -1)
    integrated_mid = round(dedicated_mid * 0.65, -1)
    short_mid = round(dedicated_mid * 0.25, -1)

    rates = {
        "effective_cpm_usd": round(cpm, 2),
        "integrated_60s_usd": [max(50, int(integrated_mid * 0.8)), max(80, int(integrated_mid * 1.25))],
        "dedicated_video_usd": [max(100, int(dedicated_mid * 0.8)), max(150, int(dedicated_mid * 1.3))],
        "short_mention_usd": [max(25, int(short_mid * 0.8)), max(50, int(short_mid * 1.25))],
        "three_video_bundle_usd": int(integrated_mid * 2.6),
    }
    ad_read = (
        f"[BRIDGE - 0:00–0:04] Speaking of saving hours — this exact workflow is why I partnered with {brand}.\n"
        f"[PAIN - 0:04–0:12] Before using {brand}, I wasted time switching between five messy tools every single week.\n"
        f"[DEMO - 0:12–0:24] Here on screen, {brand} handles that in two clicks with zero fluff.\n"
        f"[CTA - 0:24–0:30] Grab the free link in the description or pinned comment — now let's jump back to step three!"
    )
    pitch = (
        f"Subject: Collaboration idea for {brand} × {channel}\n\n"
        f"Hi {brand} team,\n\nI run {channel} ({niche}, ~{avg_views:,} avg views/video, {geo} audience). "
        f"I'm planning an upcoming video on a topic your buyers actively search for and have 1 integrated 60s slot open.\n\n"
        f"Estimated package: ${rates['integrated_60s_usd'][0]:,}–${rates['integrated_60s_usd'][1]:,} USD (or 3-video bundle at ${rates['three_video_bundle_usd']:,}).\n\n"
        f"Happy to share audience retention stats and hook angle if useful.\nBest,\n{channel}"
    )
    data = {"channel": channel, "avg_views": avg_views, "niche": niche, "geo": geo, "rates": rates, "ad_read_30s": ad_read, "pitch_email": pitch}
    md = (
        f"# Media Kit — {channel}\n\n"
        f"- **Niche:** `{niche}` | **Geo:** `{geo}` | **Avg Views/Video:** `{avg_views:,}`\n"
        f"- **Effective CPM:** `${rates['effective_cpm_usd']}`\n\n"
        f"## Suggested Rate Card (USD)\n"
        f"| Placement | Range |\n|---|---|\n"
        f"| 60s Integrated Read | `${rates['integrated_60s_usd'][0]:,} – ${rates['integrated_60s_usd'][1]:,}` |\n"
        f"| Dedicated Video | `${rates['dedicated_video_usd'][0]:,} – ${rates['dedicated_video_usd'][1]:,}` |\n"
        f"| Short Mention | `${rates['short_mention_usd'][0]:,} – ${rates['short_mention_usd'][1]:,}` |\n"
        f"| 3-Video Bundle | `${rates['three_video_bundle_usd']:,}` |\n\n"
        f"## Retention-Safe 30s Ad-Read Script\n```text\n{ad_read}\n```\n\n"
        f"## Sponsor Outreach Email\n```text\n{pitch}\n```\n"
    )
    page = (
        f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(channel)} Media Kit</title>"
        "<style>body{background:#0b0d12;color:#f3f5f9;font-family:sans-serif;padding:32px;max-width:860px;margin:auto}"
        ".card{background:#131722;border:1px solid #283147;border-radius:14px;padding:22px;margin:16px 0}"
        "pre{background:#07090d;padding:14px;border-radius:10px;white-space:pre-wrap}</style></head><body>"
        f"<h1>{html.escape(channel)} — Creator Media Kit</h1>"
        f"<div class='card'><strong>Niche:</strong> {html.escape(niche)} &nbsp;•&nbsp; <strong>Geo:</strong> {html.escape(geo)} &nbsp;•&nbsp; <strong>Avg Views:</strong> {avg_views:,}</div>"
        f"<div class='card'><h2>Rates (USD)</h2><p>Integrated 60s: <strong>${rates['integrated_60s_usd'][0]:,}–${rates['integrated_60s_usd'][1]:,}</strong><br>"
        f"Dedicated: <strong>${rates['dedicated_video_usd'][0]:,}–${rates['dedicated_video_usd'][1]:,}</strong><br>"
        f"Shorts Mention: <strong>${rates['short_mention_usd'][0]:,}–${rates['short_mention_usd'][1]:,}</strong></p></div>"
        f"<div class='card'><h2>30s Retention-Safe Ad Read</h2><pre>{html.escape(ad_read)}</pre></div>"
        f"<div class='card'><h2>Outreach Email</h2><pre>{html.escape(pitch)}</pre></div></body></html>"
    )
    return data, md, page


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--channel", required=True)
    ap.add_argument("--avg-views", type=int, required=True)
    ap.add_argument("--niche", choices=list(BASE_CPM.keys()), default="tech")
    ap.add_argument("--geo", choices=list(GEO_MULT.keys()), default="global")
    ap.add_argument("--brand", default="Your Brand")
    ap.add_argument("--out-dir", default="media_kit")
    a = ap.parse_args()

    data, md, page = build_media_kit(a.channel, a.avg_views, a.niche, a.geo, a.brand)
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "media_kit.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    (out / "media_kit.md").write_text(md, encoding="utf-8")
    (out / "media_kit.html").write_text(page, encoding="utf-8")
    print(f"Saved media kit -> {out}/ (integrated 60s: ${data['rates']['integrated_60s_usd'][0]:,}–${data['rates']['integrated_60s_usd'][1]:,})")


if __name__ == "__main__":
    main()
