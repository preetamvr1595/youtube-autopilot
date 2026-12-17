#!/usr/bin/env python3
"""Generate an offline YouTube SEO pack (seo.md + tags.json) from script, title, research, and chapters.

  python seo_pack.py --title "3 AI Habits" --script script.txt --out-dir ready_to_upload/
  python seo_pack.py --title "Study Tips" --script script.txt --research research.json --format long
"""
import argparse
import json
import re
from pathlib import Path

STOPWORDS = {
    "that", "this", "with", "from", "your", "have", "will", "just", "they", "what",
    "when", "about", "there", "their", "them", "these", "would", "could", "should",
    "into", "more", "most", "here", "make", "like", "then", "than", "also", "very",
    "some", "only", "much", "over", "each", "many", "first", "next", "video", "youtube",
}


def extract_keywords(text, limit=12):
    words = re.findall(r"[A-Za-z0-9\u0900-\u097f]{3,}", text.lower())
    freq = {}
    for w in words:
        if w not in STOPWORDS and not w.isdigit():
            freq[w] = freq.get(w, 0) + 1
    ranked = sorted(freq.items(), key=lambda kv: (-kv[1], kv[0]))
    return [k for k, _ in ranked[:limit]]


def clamp_title(s, limit=55):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) <= limit:
        return s
    cut = s[: limit - 1].rsplit(" ", 1)[0]
    return (cut or s[: limit - 1]).rstrip(",;:-") + "…"


def generate_seo(title, script_text="", research_data=None, chapters_text="", fmt="shorts", lang="en"):
    kws = extract_keywords(f"{title} {script_text}")
    suggestions = []
    if isinstance(research_data, dict):
        for item in research_data.get("suggestions", [])[:5]:
            if isinstance(item, dict) and item.get("query"):
                suggestions.append(item["query"])
            elif isinstance(item, str):
                suggestions.append(item)

    core = title.strip() or (kws[0].title() if kws else "Creator Guide")
    suffix = " #shorts" if fmt == "shorts" else ""
    titles = [
        clamp_title(f"{core}{suffix}", 55),
        clamp_title(f"How {core} Works (Fast Guide){suffix}", 55),
        clamp_title(f"Stop Doing This Wrong: {core}{suffix}", 55),
        clamp_title(f"{core} Explained in {('30s' if fmt == 'shorts' else '5 Minutes')}", 55),
        clamp_title(suggestions[0].title() if suggestions else f"Why {core} Matters Now", 55),
    ]

    tags = []
    for t in [core.lower(), *suggestions, *kws, "youtube shorts" if fmt == "shorts" else "tutorial", lang]:
        clean = re.sub(r"[^a-zA-Z0-9\u0900-\u097f \-]", "", str(t)).strip().lower()
        if clean and clean not in tags:
            tags.append(clean)
    tags = tags[:15]

    hashtags = [f"#{re.sub(r'[^a-zA-Z0-9]', '', k)}" for k in (kws[:4] or ["youtube", "tips"])]
    if fmt == "shorts" and "#shorts" not in [h.lower() for h in hashtags]:
        hashtags.insert(0, "#shorts")

    first_sentence = next((line.strip() for line in script_text.splitlines() if line.strip()), core)
    desc_lines = [
        first_sentence,
        f"\nQuick breakdown on {core}.",
    ]
    if chapters_text.strip():
        desc_lines.append(f"\nChapters:\n{chapters_text.strip()}")
    desc_lines.append("\n" + " ".join(hashtags[:5]))
    description = "\n".join(desc_lines).strip()[:5000]

    pinned = f"Which step in \"{clamp_title(core, 40)}\" will you try first? Comment below!"
    md = [
        f"# SEO Pack: {core}\n",
        "## Title Options (<= 55 chars)",
        *[f"{i}. {t}" for i, t in enumerate(titles, 1)],
        f"\n**Recommended:** Option 1 (`{titles[0]}`)",
        "\n## Description\n```text\n" + description + "\n```",
        "\n## Tags\n" + ", ".join(tags),
        "\n## Hashtags\n" + " ".join(hashtags[:5]),
        "\n## Pinned Comment\n> " + pinned + "\n",
    ]
    return "\n".join(md), {"recommended_title": titles[0], "titles": titles, "tags": tags, "hashtags": hashtags[:5], "pinned_comment": pinned}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--title", required=True)
    ap.add_argument("--script", help="path to script.txt")
    ap.add_argument("--research", help="optional research.json from yt-research")
    ap.add_argument("--chapters-text", help="optional formatted chapters file")
    ap.add_argument("--format", choices=["shorts", "long"], default="shorts")
    ap.add_argument("--lang", default="en")
    ap.add_argument("--out-dir", default=".")
    a = ap.parse_args()

    script_text = Path(a.script).read_text(encoding="utf-8") if a.script and Path(a.script).exists() else ""
    research_data = json.loads(Path(a.research).read_text(encoding="utf-8")) if a.research and Path(a.research).exists() else None
    chapters_text = Path(a.chapters_text).read_text(encoding="utf-8") if a.chapters_text and Path(a.chapters_text).exists() else ""

    md, meta = generate_seo(a.title, script_text, research_data, chapters_text, a.format, a.lang)
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "seo.md").write_text(md, encoding="utf-8")
    (out / "tags.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {out / 'seo.md'} + {out / 'tags.json'}")


if __name__ == "__main__":
    main()
