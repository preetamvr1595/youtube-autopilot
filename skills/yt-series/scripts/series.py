#!/usr/bin/env python3
"""Binge-loop YouTube series & playlist architect (JSON + Mermaid + end-screen handoffs).

  python series.py --title "Python Shorts" --episodes "Setup,Hooks,Audio,Captions,Upload" --out-dir series/
"""
import argparse
import json
from pathlib import Path


def build_series(title, episodes):
    eps = [e.strip() for e in episodes if e.strip()]
    if not eps:
        raise ValueError("Provide at least one episode title.")
    nodes = []
    mermaid = ["flowchart LR"]
    md = [f"# Binge-Loop Series: {title}", "", f"**Total Episodes:** {len(eps)}", "", "```mermaid", "flowchart LR"]
    for i, ep in enumerate(eps, 1):
        nxt = eps[i] if i < len(eps) else eps[0]
        nxt_num = i + 1 if i < len(eps) else 1
        bridge = (
            f"Now that you nailed {ep}, there's one missing piece ({nxt}) — click the card on screen to jump straight into Episode {nxt_num}."
            if i < len(eps)
            else f"You finished the full {title} sprint! Loop back to Episode 1 ({eps[0]}) or share your project in the comments."
        )
        nodes.append({"episode": i, "title": ep, "next_episode": nxt_num, "end_screen_bridge": bridge})
        edge = f'  E{i}["Ep {i}: {ep.replace(chr(34), chr(39))}"] --> E{nxt_num}["Ep {nxt_num}: {nxt.replace(chr(34), chr(39))}"]'
        mermaid.append(edge)
        md.append(edge)
    md += ["```", "", "## Episode End-Screen Bridges"]
    for n in nodes:
        md.append(f"### Episode {n['episode']}: {n['title']}")
        md.append(f"> {n['end_screen_bridge']}\n")
    return {"series_title": title, "episodes": nodes, "mermaid": "\n".join(mermaid)}, "\n".join(md)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--title", required=True)
    ap.add_argument("--episodes", required=True, help="comma-separated episode titles")
    ap.add_argument("--out-dir", default="series_plan")
    a = ap.parse_args()

    data, md = build_series(a.title, a.episodes.split(","))
    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    (out / "series_graph.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "SERIES_PLAN.md").write_text(md, encoding="utf-8")
    print(f"Built {len(data['episodes'])}-episode binge-loop series -> {out}/")


if __name__ == "__main__":
    main()
