"""Build one Hewn daily post (card + caption) from that day's app content.

Usage:
  python3 social/make_post.py plan  --slot am|pm --date YYYY-MM-DD
      -> prints JSON: {"type": ..., "sql": [...]} : the post type due and the SQL to run on the app DB
  python3 social/make_post.py build --slot am|pm --date YYYY-MM-DD --content content.json --out DIR
      -> writes DIR/<date>-<slot>.png and DIR/<date>-<slot>.txt (caption); prints JSON summary.
         Exits 2 (and writes nothing) if content is missing or a house-rule check fails.

content.json is a JSON object {"rows": [...]} holding the rows the plan's SQL returned (all queries' rows together).
"""
import argparse, datetime as dt, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

START = dt.date(2026, 12, 21)  # a Monday = Week 1 Mon

AM = ["rampart_walk", "haven_walk", "rampart_wife", "haven_husband", "forge_honor", "bloom_walk", "sunday",
      "rampart_children", "haven_children", "forge_serve", "bloom_honor", "prayer", "strength", "sunday"]
PM = ["table_talk", "devotion", "dyk", "table_talk", "hymn", "agree", "week_ahead",
      "table_talk", "devotion", "dyk", "table_talk", "hymn", "agree", "week_ahead"]
AGREE_FILE = os.path.join(HERE, "agree.json")  # statements Ryan approved one by one; posted Saturday evenings

PHONE = "https://raw.githubusercontent.com/mmlabs6/hewn-media/main/web/2026-12/"
PHONE_LOCAL = os.path.join(HERE, "..", "web", "2026-12")
DYK = [  # one per "dyk" slot, in order; only features shown in the app store screenshots or confirmed
    ("Hewn has a shared family calendar.", "Everyone’s plans in one place, color-coded by person.", "phone-1-calendar.webp"),
    ("Hewn has shared lists.", "Packing, groceries, anything the family keeps a list for, checked off together.", "phone-6-lists.webp"),
    ("Hewn has a morning charge for everyone.", "Rampart for dads, Haven for moms, Forge and Bloom for teens.", "phone-3-rampart.webp"),
    ("Hewn has family devotions every night.", "Read, talk, pray and sing, with every word written out.", "phone-5-worship.webp"),
    ("Hewn has tasks for the whole family.", "Assign one to anyone, with a due date, and watch it get checked off.", None),
    ("Hewn has a family prayer list.", "Requests go on the list, and answered prayers move to their own.", None),
    ("Hewn has a hymn and a memory verse each week.", "The family learns them together in family devotions.", None),
    ("Hewn has a meal planner.", "Plan the week’s dinners together.", None),
]

CTA = "It's in Hewn today, with a new one every morning and family devotions every night. Free for 14 days: hewn.family/get"
TAGS = {
    "dad": "#christiandad #fatherhood #biblicalmanhood #familydevotions #hewn",
    "mom": "#christianmom #motherhood #biblicalwomanhood #familydevotions #hewn",
    "teen": "#christianteens #honoryourparents #faith #familydevotions #hewn",
    "family": "#familydevotions #christianparenting #familyworship #christianfamily #hewn",
    "tabletalk": "#familydevotions #tabletalk #christianparenting #familydinner #hewn",
}
BANNED = [r"\bchores?\b", r"\bxmas\b", r"\bjournals?\b"]

HUBS = {"rampart": ("RAMPART", "for dads", "dad"), "haven": ("HAVEN", "for moms", "mom"),
        "forge": ("FORGE", "for teen guys", "teen"), "bloom": ("BLOOM", "for teen girls", "teen")}


def slot_type(slot, date):
    i = (date - START).days % 14
    return (AM if slot == "am" else PM)[i], i


def dyk_index(date):
    n = 0; d = START
    while d < date:
        if PM[(d - START).days % 14] == "dyk": n += 1
        d += dt.timedelta(days=1)
    return n % len(DYK)


def next_agree(date):
    """The oldest statement Ryan approved that has not been posted. None if there is none."""
    try: items = json.load(open(AGREE_FILE))
    except FileNotFoundError: return None
    for it in items:
        if it.get("approved_by") and not it.get("posted_on"): return it
    return None


def sql_for(t, date):
    ds = date.isoformat()
    cq = "select content_type, esv_verse, esv_reference, anchor_personal_walk, anchor_block2_text, anchor_block2_action, " \
         "anchor_block3_text, anchor_block3_action, anchor_prayer_text, tip_text, devotional_title, devotional_scripture_ref, " \
         "devotional_scripture_text, devotional_questions, devotional_hymn_title, devotional_hymn_note from content_queue " \
         f"where goes_live_date = '{ds}' and status in ('approved','published') and content_type = '%s'"
    if t in ("sunday", "dyk", "week_ahead", "agree"): return []
    if t == "table_talk":
        return [f"select question_text, category from table_talk_questions where goes_live_date = '{ds}'"]
    if t in ("devotion", "hymn"): return [cq % "devotional"]
    if t == "strength": return [cq % "rampart_standard"]
    if t == "prayer": return [cq % "rampart_tip"]
    hub = t.split("_")[0]
    return [cq % f"{hub}_tip"]


def first_sentences(text, maxlen):
    """Whole sentences from the start, up to maxlen chars. Never rewords."""
    parts = re.split(r"(?<=[.!?”\"])\s+", text.strip())
    out = ""
    for p in parts:
        if len(out) + len(p) + 1 > maxlen and out: break
        out = (out + " " + p).strip()
    return out


def row(rows, ctype=None):
    for r in rows:
        if ctype is None or r.get("content_type") == ctype: return r
    return None


def need(v, what):
    if not v or not str(v).strip(): raise LookupError(f"missing {what}")
    return v


def build(slot, date, rows):
    import render as R
    t, idx = slot_type(slot, date)
    tags = "family"
    if t.endswith("_walk"):
        hub = t.split("_")[0]; H, aud, tags = HUBS[hub]; r = need(row(rows, f"{hub}_tip"), f"{hub}_tip row")
        img = R.charge_walk(H, aud, need(r["esv_verse"], "verse"), need(r["esv_reference"], "ref"), need(r["anchor_personal_walk"], "walk"))
        opener = f"Today's {H.title()}, {aud}. Walk with Christ."
    elif t in ("rampart_wife", "haven_husband", "forge_honor", "bloom_honor", "rampart_children", "haven_children", "forge_serve"):
        hub = t.split("_")[0]; H, aud, tags = HUBS[hub]; r = need(row(rows, f"{hub}_tip"), f"{hub}_tip row")
        block = "3" if t.endswith(("children", "serve")) else "2"
        section = {"rampart_wife": "Love your wife", "haven_husband": "Love your husband", "forge_honor": "Honor your parents",
                   "bloom_honor": "Honor your parents", "rampart_children": "Your children", "haven_children": "Your children",
                   "forge_serve": "Serve"}[t]
        img = R.charge_action(H, section, aud, need(r[f"anchor_block{block}_text"], "block text"), need(r[f"anchor_block{block}_action"], "action"))
        opener = f"Today's {H.title()}, {aud}. {section}."
    elif t == "prayer":
        r = need(row(rows, "rampart_tip"), "rampart_tip row"); tags = "dad"
        img = R.prayer("RAMPART", "for dads", first_sentences(need(r["anchor_prayer_text"], "prayer"), 330))
        opener = "Today's Rampart morning prayer, for dads."
    elif t == "strength":
        r = need(row(rows, "rampart_standard"), "rampart_standard row"); tags = "dad"
        img = R.strength("RAMPART", "for dads", first_sentences(need(r["tip_text"], "workout"), 260))
        opener = "Today's Rampart strength session. Hewn trains the body too."
    elif t == "sunday":
        img = R.sunday(); opener = "Be encouraged. Christ reigns. Worship with your church family today."
    elif t == "table_talk":
        r = need(row(rows), "table_talk row"); tags = "tabletalk"
        who = "THE KIDS ASK MOM AND DAD" if r.get("category") == "kid_asks_parent" else "MOM OR DAD ASKS"
        img = R.table_talk(need(r["question_text"], "question"), who)
        opener = "Tonight's Table Talk. Ask it at dinner."
    elif t == "devotion":
        r = need(row(rows, "devotional"), "devotional row")
        qs = r["devotional_questions"]; qs = json.loads(qs) if isinstance(qs, str) else qs
        q = need(qs[1] if len(qs) > 1 else qs[0], "question")
        img = R.devotion(need(r["devotional_title"], "title"), need(r["devotional_scripture_ref"], "ref"),
                         first_sentences(need(r["devotional_scripture_text"], "scripture"), 190), q)
        opener = f"Tonight's family devotions: {r['devotional_title']}."
    elif t == "hymn":
        r = need(row(rows, "devotional"), "devotional row")
        note = need(r["devotional_hymn_note"], "hymn note")
        lines = [l.strip().strip('"“”') for l in note.split("\n") if l.strip() and not l.strip().startswith("—")]
        credit = next((l.strip().lstrip("— ").strip() for l in note.split("\n") if l.strip().startswith("—")), "")
        img = R.hymn(need(r["devotional_hymn_title"], "hymn title"), lines[:2], credit)
        opener = f"This week's hymn: {r['devotional_hymn_title']}. Families sing it together in Hewn every night this week."
    elif t == "agree":
        it = next_agree(date)
        if not it: raise LookupError("no approved Agree or disagree statement waiting; Ryan approves each one")
        img, d = R.base("AGREE OR DISAGREE?", right="Tell us in the comments", foot="Faith for real family life · hewn.family")
        f, l, h = R.fit(d, it["statement"], 620, [100, 96, 92, 86, 80])
        R.draw_lines(d, R.X, (R.H - len(l) * h) // 2 - 20, l, f, h, R.INK)
        caption = (f"Agree or disagree? {it['statement']}\n\nTell us in the comments.\n\n"
                   "Hewn helps Christian families keep first things first, with family devotions every night "
                   "and one calendar for everything else. Free for 14 days: hewn.family/get\n\n" + it.get("hashtags", TAGS["family"]))
        return t, img, caption
    elif t == "dyk":
        h, s, ph = DYK[dyk_index(date)]
        img = R.feature("DID YOU KNOW?", h, s, os.path.join(PHONE_LOCAL, ph) if ph else None)
        opener = f"Did you know? {h}"
    elif t == "week_ahead":
        img = R.feature("THE WEEK AHEAD", "Plan the week together in Hewn.",
                        "Church, practice, dinner at Grandma’s. One calendar the whole family can see.",
                        os.path.join(PHONE_LOCAL, "phone-1-calendar.webp"))
        opener = "A new week starts tomorrow. Plan it together in Hewn."
    else:
        raise LookupError(f"unknown type {t}")
    caption = f"{opener}\n\n{CTA}\n\n{TAGS[tags]}"
    return t, img, caption


def check(caption, rows):
    blob = caption + " " + json.dumps(rows, ensure_ascii=False)
    for pat in BANNED:
        if re.search(pat, blob, re.I): raise ValueError(f"house rule: banned word matched {pat}")
    if len(re.findall(r"#\w+", caption)) > 5: raise ValueError("house rule: more than 5 hashtags")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["plan", "build"])
    ap.add_argument("--slot", required=True, choices=["am", "pm"]); ap.add_argument("--date", required=True)
    ap.add_argument("--content"); ap.add_argument("--out", default=".")
    a = ap.parse_args(); date = dt.date.fromisoformat(a.date)
    t, idx = slot_type(a.slot, date)
    if a.cmd == "plan":
        print(json.dumps({"type": t, "rotation_day": idx, "sql": sql_for(t, date)})); return
    rows = json.load(open(a.content))["rows"] if a.content else []
    try:
        t, img, caption = build(a.slot, date, rows); check(caption, rows)
    except (LookupError, ValueError, KeyError, IndexError, TypeError) as e:
        print(json.dumps({"ok": False, "type": t, "error": str(e)})); sys.exit(2)
    os.makedirs(a.out, exist_ok=True)
    base = os.path.join(a.out, f"{a.date}-{a.slot}")
    img.save(base + ".png"); open(base + ".txt", "w").write(caption)
    print(json.dumps({"ok": True, "type": t, "png": base + ".png", "caption_file": base + ".txt", "caption": caption}))


if __name__ == "__main__":
    main()
