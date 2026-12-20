import csv
import glob
import json
import os
import time
from collections import defaultdict
from statistics import median

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "analysis_output")
os.makedirs(OUT, exist_ok=True)

POSITIVE_WORDS = set("""good great awesome excellent amazing love loved best fun enjoy enjoyed
recommend recommended masterpiece perfect brilliant fantastic addictive addicting beautiful
polished intuitive gameplay story stories graphics sound music satisfying rewarding
worth worthy gem hidden wow incredible outstanding superb delightful
charming relaxing exciting epic impressive solid friendly generous""".split())

NEGATIVE_WORDS = set("""bad terrible awful worst hate hated boring bug buggy bugs broken crash crashes
unplayable garbage trash scam fraud grind repetitive stupid dumb frustrating
toxic pay2win p2w dead paywall grindy unfinished refund refunded waste wasted
money time disappointed disappointing poor ugly clunky lag laggy griefers cheaters
requested uninstall uninstalled never again regret""".split())


def month_key(ts):
    t = time.gmtime(ts)
    return "%04d-%02d" % (t.tm_year, t.tm_mon)


def sentiment(text):
    words = "".join(c if c.isalpha() else " " for c in text.lower()).split()
    return sum(1 for w in words if w in POSITIVE_WORDS) - sum(
        1 for w in words if w in NEGATIVE_WORDS
    )


games = {}
monthly_global = defaultdict(int)
lang_stats = defaultdict(lambda: [0, 0])  # lang -> [n, positive]
playtime_bins = defaultdict(lambda: [0, 0])  # bin -> [n, positive]
free_stats = {"free": [0, 0], "paid": [0, 0], "other": [0, 0]}
playtime_pos = []
playtime_neg = []
sent_global = [0, 0]  # [labeled, agree]
SENT_SAMPLE = 200
MIN_SPIKE_MONTHS = 6
MIN_SPIKE_MEDIAN = 10

t0 = time.time()
files = sorted(glob.glob(os.path.join(ROOT, "review_*.json")))
for fp in files:
    appid = os.path.basename(fp)[len("review_") : -len(".json")]
    with open(fp, encoding="utf-8") as f:
        d = json.load(f)
    g = games.setdefault(
        appid,
        {
            "n": 0,
            "pos": 0,
            "summary": d.get("query_summary"),
            "monthly": defaultdict(int),
            "lang": defaultdict(lambda: [0, 0]),
            "sent_n": 0,
            "sent_agree": 0,
            "sampled": 0,
        },
    )
    for r in d.get("reviews", {}).values():
        g["n"] += 1
        up = bool(r.get("voted_up"))
        if up:
            g["pos"] += 1
        ts = r.get("timestamp_created") or 0
        if ts > 0:
            ym = month_key(ts)
            g["monthly"][ym] += 1
            monthly_global[ym] += 1
        lang = r.get("language") or "unknown"
        g["lang"][lang][0] += 1
        lang_stats[lang][0] += 1
        if up:
            g["lang"][lang][1] += 1
            lang_stats[lang][1] += 1
        pt = r.get("author", {}).get("playtime_forever", 0) or 0
        if pt < 60:
            b = "<1h"
        elif pt < 300:
            b = "1-5h"
        elif pt < 1200:
            b = "5-20h"
        elif pt < 3000:
            b = "20-50h"
        elif pt < 6000:
            b = "50-100h"
        else:
            b = "100h+"
        playtime_bins[b][0] += 1
        if up:
            playtime_bins[b][1] += 1
        if up:
            playtime_pos.append(pt)
        else:
            playtime_neg.append(pt)
        if r.get("received_for_free"):
            free_stats["free"][0] += 1
            free_stats["free"][1] += int(up)
        elif r.get("steam_purchase"):
            free_stats["paid"][0] += 1
            free_stats["paid"][1] += int(up)
        else:
            free_stats["other"][0] += 1
            free_stats["other"][1] += int(up)
        text = r.get("review") or ""
        if lang == "english" and text and g["sampled"] < SENT_SAMPLE:
            g["sampled"] += 1
            s = sentiment(text)
            if s != 0:
                agree = (s > 0) == up
                g["sent_n"] += 1
                g["sent_agree"] += int(agree)
                sent_global[0] += 1
                sent_global[1] += int(agree)

print("parsed %d files in %.1fs" % (len(files), time.time() - t0))


def avg(xs):
    return sum(xs) / len(xs) if xs else 0.0


def med(xs):
    return median(xs) if xs else 0.0


def write_csv(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# A1: lexicon sentiment vs voted_up, per sampled review
sent_rows = []
for appid, g in games.items():
    if g["sent_n"] >= 50:
        sent_rows.append(
            (
                appid,
                g["n"],
                g["sent_n"],
                round(g["sent_agree"] / g["sent_n"], 4),
                round(g["pos"] / g["n"], 4) if g["n"] else 0.0,
            )
        )
sent_rows.sort(key=lambda r: (r[3], -r[2]))
write_csv(
    "sentiment_agreement.csv",
    ["appid", "n_reviews", "n_labeled", "agreement_rate", "voted_up_ratio"],
    sent_rows,
)

# A2: monthly totals + top games series
monthly_rows = sorted(monthly_global.items())
write_csv("monthly_totals.csv", ["month", "reviews"], monthly_rows)
top_games = sorted(games.items(), key=lambda kv: -kv[1]["n"])[:30]
top_rows = []
spikes = []
for appid, g in top_games:
    months = sorted(g["monthly"].items())
    counts = sorted(c for _, c in months)
    med_month = counts[len(counts) // 2] if counts else 0
    for ym, c in months:
        top_rows.append((appid, ym, c))
        if (
            len(counts) >= MIN_SPIKE_MONTHS
            and med_month >= MIN_SPIKE_MEDIAN
            and c > 3 * med_month
        ):
            spikes.append((appid, ym, c, med_month))
write_csv("top30_games_monthly.csv", ["appid", "month", "reviews"], top_rows)
spikes.sort(key=lambda r: -r[2])
write_csv(
    "review_bomb_spikes.csv",
    ["appid", "month", "reviews", "median_month_reviews"],
    spikes,
)

# A3: languages
lang_rows = sorted(
    ((lang, n, p, round(p / n, 4)) for lang, (n, p) in lang_stats.items() if n >= 1000),
    key=lambda r: -r[1],
)
write_csv("language_positive_rates.csv", ["language", "n", "positive", "pos_ratio"], lang_rows)
dis_rows = []
for appid, g in games.items():
    for lang, (n, p) in g["lang"].items():
        if lang == "english" or n < 200:
            continue
        en = g["lang"].get("english")
        if not en or en[0] < 200:
            continue
        d = p / n - en[1] / en[0]
        dis_rows.append((appid, lang, n, round(p / n, 4), round(en[1] / en[0], 4), round(d, 4)))
dis_rows.sort(key=lambda r: -abs(r[5]))
write_csv(
    "language_disagreement.csv",
    ["appid", "language", "n_lang", "lang_pos_ratio", "english_pos_ratio", "diff"],
    dis_rows[:200],
)

# A4: playtime vs recommendation
order = ["<1h", "1-5h", "5-20h", "20-50h", "50-100h", "100h+"]
bin_rows = [
    (b, playtime_bins[b][0], playtime_bins[b][1], round(playtime_bins[b][1] / playtime_bins[b][0], 4))
    for b in order
    if playtime_bins[b][0]
]
write_csv("playtime_bins.csv", ["bin", "n", "positive", "pos_ratio"], bin_rows)

# A5: free vs paid
free_rows = [(k, v[0], v[1], round(v[1] / v[0], 4)) for k, v in free_stats.items() if v[0]]
write_csv("free_vs_paid.csv", ["category", "n", "positive", "pos_ratio"], free_rows)

# A6: hidden gems (needs steamspy)
with open(os.path.join(ROOT, "20180101_steamspy.json"), encoding="utf-8") as f:
    spy = json.load(f)
gem_rows = []
for appid, g in games.items():
    s = g["summary"]
    if not s or s.get("total_reviews", 0) < 500:
        continue
    info = spy.get(appid)
    if not info:
        continue
    score = s.get("review_score", 0)
    if score < 8:
        continue
    owners = info.get("owners", 0)
    gem_rows.append(
        (
            appid,
            info.get("name"),
            score,
            s.get("review_score_desc"),
            s.get("total_reviews"),
            owners,
            info.get("median_forever"),
        )
    )
gem_rows.sort(key=lambda r: r[5])
write_csv(
    "hidden_gems.csv",
    ["appid", "name", "review_score", "score_desc", "total_reviews", "owners", "median_playtime_min"],
    gem_rows[:100],
)

report = []
report.append("# Steam Reviews Data — Analysis Report\n")
report.append("Files analyzed: %d | total reviews: %d\n" % (len(files), sum(g["n"] for g in games.values())))
report.append(
    "## 1. Lexicon sentiment vs voted_up (lowest agreement, >=50 labeled English reviews)\n"
)
if sent_global[0]:
    report.append(
        "Overall agreement on %d labeled sampled reviews: %.4f\n"
        % (sent_global[0], sent_global[1] / sent_global[0])
    )
report.append("Reviews with no lexicon hits are excluded; up to %d English reviews sampled per game.\n" % SENT_SAMPLE)
report.append("| appid | n | labeled | agreement | voted_up |\n|---|---|---|---|---|")
for r in sent_rows[:10]:
    report.append("| %s | %d | %d | %.3f | %.3f |" % r)
report.append("\n## 2. Review spikes (>3x median month, top 30 games)\n")
report.append(
    "Games need at least %d active months and a median month of at least %d reviews.\n"
    % (MIN_SPIKE_MONTHS, MIN_SPIKE_MEDIAN)
)
report.append("| appid | month | reviews | median |\n|---|---|---|---|")
for r in spikes[:10]:
    report.append("| %s | %s | %d | %d |" % r)
report.append("\n## 3. Positive rate by language (n>=1000)\n")
report.append("| language | n | pos_ratio |\n|---|---|---|")
for l, n, p, ratio in lang_rows[:12]:
    report.append("| %s | %d | %.4f |" % (l, n, ratio))
report.append("\n## 4. Positive rate by playtime\n")
report.append("| bin | n | pos_ratio |\n|---|---|---|")
for b, n, p, ratio in bin_rows:
    report.append("| %s | %d | %.4f |" % (b, n, ratio))
report.append(
    "\nAvg playtime (min): positive=%.0f, negative=%.0f"
    % (avg(playtime_pos), avg(playtime_neg))
)
report.append(
    "Median playtime (min): positive=%.0f, negative=%.0f\n"
    % (med(playtime_pos), med(playtime_neg))
)
report.append("## 5. Free vs paid\n")
report.append("| category | n | pos_ratio |\n|---|---|---|")
for k, n, p, ratio in free_rows:
    report.append("| %s | %d | %.4f |" % (k, n, ratio))
report.append("\n## 6. Hidden gems (score>=8, >=500 reviews, fewest owners)\n")
report.append("| appid | name | score | total_reviews | owners |\n|---|---|---|---|---|")
for r in gem_rows[:15]:
    report.append("| %s | %s | %s (%s) | %s | %s |" % (r[0], r[1], r[2], r[3], r[4], r[5]))
report.append("")

with open(os.path.join(OUT, "REPORT.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(report))

print("done in %.1fs; outputs in %s" % (time.time() - t0, OUT))
print("\n".join(report))
