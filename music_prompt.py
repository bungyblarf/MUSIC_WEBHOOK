import os, json, random, calendar, datetime, urllib.request

HOOK = os.environ["MUSIC_WEBHOOK_URL"]
FORCE = os.environ.get("FORCE") == "true"
PROMPTS_FILE = "music_prompts.txt"
STATE = "music_state.json"

prompts = [l.strip() for l in open(PROMPTS_FILE, encoding="utf-8") if l.strip()]
state = json.load(open(STATE)) if os.path.exists(STATE) else {"week": "", "used": []}

today = datetime.date.today()
iso = today.isocalendar()
week = f"{iso[0]}-W{iso[1]:02d}"
post_day = random.Random(week).randrange(7)  # 0 = Monday
print("This week's post day:", calendar.day_name[post_day])

due = week != state["week"] and today.weekday() >= post_day
if not (FORCE or due):
    print("Nothing to post today")
    raise SystemExit

pool = [p for p in prompts if p not in state["used"]] or prompts
choice = random.choice(pool)

payload = {"embeds": [{
    "title": "🎵 Weekly Music Recs",
    "description": f"**{choice}**\n\nDrop your pick below: song + artist, and a line on why.",
    "color": 0x1DB954,
}]}
req = urllib.request.Request(
    HOOK,
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json", "User-Agent": "music-prompt-bot"},
)
urllib.request.urlopen(req, timeout=30)

if not FORCE:
    used = [p for p in state["used"] if p in prompts]
    if choice not in used:
        used.append(choice)
    if len(used) >= len(prompts):
        used = []
    json.dump({"week": week, "used": used}, open(STATE, "w"))