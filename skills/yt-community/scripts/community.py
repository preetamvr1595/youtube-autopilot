#!/usr/bin/env python3
"""Generate YouTube Community polls, teaser posts, pinned comments & viewer reply templates.

  python community.py --title "3 AI Habits" --script script.txt --out-dir ready_to_upload/
"""
import argparse
import json
import re
from pathlib import Path


def _extract_points(text, limit=3):
    sents = [re.sub(r"\s+", " ", s).strip() for s in re.split(r"[.!?\n।]+", text) if len(s.strip()) > 12]
    return sents[:limit]


def generate_community_pack(title, script_text="", link="", lang="en"):
    clean_title = title.strip() or "New Video"
    points = _extract_points(script_text)
    hook = points[0] if points else f"Just broke down {clean_title}."

    if lang == "hi":
        poll_q = f"{clean_title} — आप सबसे पहले कौन सा पॉइंट ट्राई करेंगे?"
        poll_opts = ["पॉइंट #1", "पॉइंट #2", "पॉइंट #3", "सब एक साथ!"]
        teaser = f"नया वीडियो आ गया: **{clean_title}** 🚀\n\n{hook}\n\n{link}".strip()
        pinned = [
            f"इनमें से कौन सी टिप आपको सबसे बेस्ट लगी? नीचे कमेंट में बताएं 👇",
            f"अगर आप इसका पार्ट 2 चाहते हैं तो 'PART 2' कमेंट करें!",
            f"English + Hindi — next video किस भाषा में बनाएं? Vote below!",
        ]
        replies = {
            "question": "अच्छा सवाल! इसे हम अगले शॉर्ट में स्टेप-बाय-स्टेप कवर करेंगे।",
            "praise": "बहुत शुक्रिया! सपोर्ट के लिए लाइक और सब्सक्राइब ज़रूर करें 🙏",
            "part2": "नोट कर लिया! पार्ट 2 जल्द आ रहा है।",
            "disagree": "सही पॉइंट है — आपका अनुभव कमेंट में ज़रूर शेयर करें!",
        }
    else:
        poll_q = f"On {clean_title} — which approach works best for you?"
        poll_opts = [
            "Start small today",
            "Already doing this",
            "Need a deeper tutorial",
            "Drop a Hindi / regional version!",
        ]
        teaser = (
            f"New drop: **{clean_title}**\n\n"
            f"{hook}\n\n"
            f"Watch & tell me which tip surprised you most. {link}".strip()
        )
        pinned = [
            f"Which tip from \"{clean_title}\" will you try first? Reply with 1, 2, or 3!",
            f"Want the full template / breakdown behind this? Comment \"GUIDE\" and I'll reply with the link.",
            f"What's the #1 mistake you see people make on this topic?",
        ]
        replies = {
            "question": "Great question — I'll pin a quick follow-up or cover this directly in the next Short!",
            "praise": "Appreciate you watching! Let me know what topic you want broken down next.",
            "guide": "Here's the breakdown — feel free to reply if you get stuck on any step.",
            "disagree": "Fair point! Different setups respond differently — curious what worked better for you.",
        }

    data = {
        "title": clean_title,
        "lang": lang,
        "poll": {"question": poll_q, "options": poll_opts},
        "teaser_post": teaser,
        "pinned_comments": pinned,
        "reply_templates": replies,
    }
    md = [
        f"# Community & Engagement Pack — {clean_title}",
        "",
        "## Community Tab Poll",
        f"**Q:** {poll_q}",
        *[f"- [ ] {opt}" for opt in poll_opts],
        "",
        "## Teaser Post",
        teaser,
        "",
        "## Pinned Comment Options",
        *[f"{i}. {c}" for i, c in enumerate(pinned, 1)],
        "",
        "## Viewer Reply Templates",
        *[f"- **{k.title()}:** {v}" for k, v in replies.items()],
        "",
    ]
    return "\n".join(md), data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--title", required=True)
    ap.add_argument("--script", help="path to script.txt")
    ap.add_argument("--link", default="")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--out-dir", default=".")
    a = ap.parse_args()

    txt = Path(a.script).read_text(encoding="utf-8") if a.script and Path(a.script).exists() else ""
    md, data = generate_community_pack(a.title, txt, a.link, a.lang)
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "community_pack.md").write_text(md, encoding="utf-8")
    (out / "community_pack.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {out / 'community_pack.md'} + {out / 'community_pack.json'}")


if __name__ == "__main__":
    main()
