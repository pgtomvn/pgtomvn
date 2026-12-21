#!/usr/bin/env python3
"""Boss Raid mini-game for the profile README - standard library only.

A visitor opens an issue titled  boss|attack|<move>  (the README links pre-fill it).
The boss-battle workflow runs this script, which resolves the turn, rewrites the
README section between the BOSS-BATTLE markers and writes battle_result.md, which the
workflow posts as a comment before closing the issue.

    python tools/boss_battle.py --render   # only re-render the README section
Environment for a turn: ISSUE_TITLE, ISSUE_USER, ISSUE_NUMBER (set by the workflow).
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "game" / "boss.json"
README = ROOT / "README.md"
PROFILE = ROOT / "profile.json"
RESULT = ROOT / "battle_result.md"
START, END = "<!-- BOSS-BATTLE:START -->", "<!-- BOSS-BATTLE:END -->"

MOVES = {
    "slash":    {"name": "SLASH",    "emoji": "⚔️", "min": 40, "max": 90,  "crit": 0.15, "color": "d9482b"},
    "fireball": {"name": "FIREBALL", "emoji": "🔥", "min": 0,  "max": 160, "crit": 0.10, "color": "d97b1c"},
    "debug":    {"name": "DEBUG",    "emoji": "🐞", "min": 65, "max": 65,  "crit": 0.00, "color": "2f6fbd"},
}
BOSSES = ["LEGACY BUG LORD", "NULL POINTER HYDRA", "MERGE CONFLICT GOLEM",
          "SPAGHETTI CODE KRAKEN", "CSS CENTERING DEMON", "FRIDAY DEPLOY DRAGON"]
LOG_SIZE = 6


def max_hp(level: int) -> int:
    return 500 + 250 * level


def new_state() -> dict:
    return {"level": 1, "boss": BOSSES[0], "hp": max_hp(1), "max_hp": max_hp(1),
            "slain": [], "damage": {}, "log": []}


def load_state() -> dict:
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else new_state()


def hp_bar(hp: int, mx: int, width: int = 20) -> str:
    filled = round(hp / mx * width) if mx else 0
    if hp > 0:
        filled = max(1, filled)
    return "█" * filled + "░" * (width - filled)


def play_turn(state: dict, title: str, user: str, number: int) -> str:
    """Apply one attack. Returns the markdown reply for the issue."""
    parts = [x.strip().lower() for x in title.split("|")]
    move_key = parts[2] if len(parts) >= 3 else ""
    if parts[:2] != ["boss", "attack"] or move_key not in MOVES:
        return ("🤔 The boss tilts its head. That move does not exist.\n\n"
                "Use one of the buttons in the README: " + ", ".join(f"`boss|attack|{k}`" for k in MOVES))

    mv = MOVES[move_key]
    rng = random.Random(f"{number}-{user}")
    dmg = rng.randint(mv["min"], mv["max"])
    crit = rng.random() < mv["crit"]
    if crit:
        dmg *= 2
    missed = dmg < 15
    if missed:
        dmg = 0

    boss, level = state["boss"], state["level"]
    state["hp"] = max(0, state["hp"] - dmg)
    state["damage"][user] = state["damage"].get(user, 0) + dmg
    result = "MISSED!" if missed else f"{dmg} DMG" + (" — CRITICAL!" if crit else "")
    entry = {"n": number, "user": user, "move": move_key, "result": result}

    reply = [f"### {mv['emoji']} {user} used **{mv['name']}** on LV.{level} {boss}!", "",
             f"**{result}**" if not missed else "💨 **MISSED!** The bug dodged into production.", ""]

    if state["hp"] == 0:
        entry["result"] += " — 💀 SLAIN"
        state["slain"].append({"boss": boss, "level": level, "by": user, "issue": number})
        state["level"] = level + 1
        state["boss"] = BOSSES[(state["level"] - 1) % len(BOSSES)]
        state["max_hp"] = state["hp"] = max_hp(state["level"])
        reply += [f"💀 **{boss} has been defeated!** You landed the final blow. Your name is in the Hall of Fame.",
                  "", f"⚠️ A new challenger appears: **LV.{state['level']} {state['boss']}** "
                      f"({state['max_hp']} HP)."]
    else:
        reply += [f"`HP [{hp_bar(state['hp'], state['max_hp'])}] {state['hp']} / {state['max_hp']}`"]

    state["log"] = ([entry] + state["log"])[:LOG_SIZE]
    reply += ["", "_The README has been updated. Thanks for playing! This issue closes automatically._"]
    return "\n".join(reply)


def attack_url(repo: str, move_key: str) -> str:
    q = urllib.parse.urlencode({
        "title": f"boss|attack|{move_key}",
        "body": "Press **Submit new issue** to attack! ⚔️\n\nA GitHub Action resolves your turn, "
                "updates the README and closes this issue within a minute.",
    })
    return f"https://github.com/{repo}/issues/new?{q}"


def render(state: dict, repo: str) -> str:
    buttons = []
    for key, mv in MOVES.items():
        dmg = f"{mv['min']}" if mv["min"] == mv["max"] else f"{mv['min']}~{mv['max']}"
        badge = (f"https://img.shields.io/badge/{mv['name']}-{urllib.parse.quote(dmg)}_DMG-{mv['color']}"
                 f"?style=for-the-badge&labelColor=3a2414")
        buttons.append(f'<a href="{attack_url(repo, key)}"><img src="{badge}" alt="{mv["name"]} {dmg} damage"></a>')

    rows = ["| Turn | Hero | Move | Result |", "|:-:|:--|:--|:--|"]
    for e in state["log"]:
        mv = MOVES[e["move"]]
        rows.append(f"| #{e['n']} | [{e['user']}](https://github.com/{e['user']}) | {mv['emoji']} {mv['name']} | {e['result']} |")
    if not state["log"]:
        rows.append("| — | *No hero yet. Be the first!* | — | — |")

    top = sorted(state["damage"].items(), key=lambda kv: -kv[1])[:5]
    medals = ["🥇", "🥈", "🥉", "4️⃣", "5️⃣"]
    top_line = " · ".join(f"{medals[i]} [{u}](https://github.com/{u}) {d}" for i, (u, d) in enumerate(top)) or "—"
    slain_line = (" · ".join(f"💀 LV.{s['level']} {s['boss']} by [{s['by']}](https://github.com/{s['by']})"
                             for s in state["slain"][-3:][::-1]) or "No boss slain yet.")

    return "\n".join([
        START,
        '<div align="center">',
        "",
        '<img src="assets/boss.svg" width="280" alt="Pixel art bug boss">',
        "",
        f"### 👾 LV.{state['level']} {state['boss']}",
        "",
        f"`HP [{hp_bar(state['hp'], state['max_hp'])}] {state['hp']} / {state['max_hp']}`",
        "",
        "**Choose your move** — it opens a pre-filled issue, just press *Submit new issue*:",
        "",
        "\n".join(buttons),
        "",
        "\n".join(rows),
        "",
        f"**🏆 Top raiders:** {top_line}",
        "",
        f"**⚰️ Hall of Fame:** {slain_line}",
        "",
        "</div>",
        END,
    ])


def write_readme(state: dict, repo: str) -> None:
    text = README.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if not pattern.search(text):
        raise SystemExit(f"README.md has no {START} ... {END} block")
    text = pattern.sub(lambda _: render(state, repo), text)
    README.write_text(text, encoding="utf-8", newline="\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--render", action="store_true", help="only re-render the README section")
    args = ap.parse_args()

    user_login = json.loads(PROFILE.read_text(encoding="utf-8"))["username"]
    repo = os.environ.get("GITHUB_REPOSITORY") or f"{user_login}/{user_login}"
    state = load_state()

    if not args.render:
        title = os.environ.get("ISSUE_TITLE", "")
        user = re.sub(r"[^A-Za-z0-9-]", "", os.environ.get("ISSUE_USER", "anonymous"))[:39] or "anonymous"
        number = int(os.environ.get("ISSUE_NUMBER", "0"))
        RESULT.write_text(play_turn(state, title, user, number), encoding="utf-8")

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    write_readme(state, repo)


if __name__ == "__main__":
    main()
