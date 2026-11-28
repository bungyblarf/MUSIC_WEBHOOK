import os, json, random, calendar, datetime, urllib.request

HOOK = os.environ["MUSIC_WEBHOOK_URL"]
FORCE = os.environ.get("FORCE") == "true"
STATE = "music_state.json"
KINDS = {
    "fun": {
        "file": "music_prompts.txt",
        "title": "🎵 Weekly Music Recs",
        "color": 0x1DB954,
    },
    "deep": {
        "file": "music_prompts_deep.txt",
        "title": "🌙 Weekly Music Recs: Feelings Edition",
        "color": 0x6B5B95,
    },
}

def load(path):
    if not os.path.exists(path):
        return []
    return [l.strip() for l in open(path, encoding="utf-8") if l.strip()]

prompts = {k: load(v["file"]) for k, v in KINDS.items()}
available = [k for k in KINDS if prompts[k]]
if not available:
    raise SystemExit("No prompts found")

state = json.load(open(STATE)) if os.path.exists(STATE) else {}
used = state.get("used", {})
if isinstance(used, list):  # old single-file format
    used = {"fun": used}
last_kind = state.get("last_kind") or ("fun" if state.get("week") else "deep")

today = datetime.date.today()
iso = today.isocalendar()
week = f"{iso[0]}-W{iso[1]:02d}"
post_day = random.Random(week).randrange(7)  # 0 = Monday
print("This week's post day:", calendar.day_name[post_day])

due = week != state.get("week") and today.weekday() >= post_day
if not (FORCE or due):
    print("Nothing to post today")
    raise SystemExit

kind = "deep" if last_kind == "fun" else "fun"
if kind not in available:
    kind = available[0]

pool = [p for p in prompts[kind] if p not in used.get(kind, [])] or prompts[kind]
choice = random.choice(pool)

payload = {"embeds": [{
    "title": KINDS[kind]["title"],
    "description": f"**{choice}**\n\nDrop your pick below: song + artist, and a line on why.",
    "color": KINDS[kind]["color"],
}]}
req = urllib.request.Request(
    HOOK,
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json", "User-Agent": "music-prompt-bot"},
)
urllib.request.urlopen(req, timeout=30)

if not FORCE:
    u = [p for p in used.get(kind, []) if p in prompts[kind]]
    if choice not in u:
        u.append(choice)
    if len(u) >= len(prompts[kind]):
        u = []
    used[kind] = u
    json.dump(
        {"week": week, "last_kind": kind, "used": used},
        open(STATE, "w"),
    )