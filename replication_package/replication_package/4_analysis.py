"""STEP 4. The tables, tests and agreement scores in the paper."""
from math import sqrt

import numpy as np
import pandas as pd
from scipy.stats import chi2_contingency, fisher_exact

from common import CODES, OUT, TYPES, save

results = []                                        # every number, for the check in step 5


def keep(name, value, places):
    results.append({"result": name, "value": f"{value:.{places}f}"})


def wilson(k, n, z=1.959964):
    """95% confidence interval for a share, in percent."""
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (centre - half), 100 * (centre + half)


def hits(t):
    """Records with a benefit figure, and all records."""
    return int(t["code"].isin(TYPES).sum()), len(t)


def fisher(one, two):
    """Fisher's exact test for two shares: odds ratio and p-value."""
    (k1, n1), (k2, n2) = one, two
    return fisher_exact([[k1, n1 - k1], [k2, n2 - k2]])


def kappa(a, b):
    """Cohen's kappa: agreement beyond what guessing would give."""
    observed = np.mean(a == b)
    chance = sum(np.mean(a == c) * np.mean(b == c) for c in set(a) | set(b))
    return (observed - chance) / (1 - chance)


def kappa_range(a, b, repeats=5000):
    """95% interval for kappa, by re-drawing the records many times."""
    rng, values = np.random.default_rng(1), []
    for _ in range(repeats):
        i = rng.integers(0, len(a), len(a))
        if len(set(a[i]) | set(b[i])) > 1:
            values.append(kappa(a[i], b[i]))
    return np.percentile(values, [2.5, 97.5])


records = pd.read_csv(OUT / "records.csv", encoding="utf-8-sig", keep_default_na=False)
records = records[records["in_use"].astype(str) == "True"]
files = {name: t for name, t in records.groupby("file", sort=False)}
us25 = files["US 2025"]

# ---------- Table 4 ----------
print("TABLE 4. Records with a benefit figure")
table4 = []
for name, t in files.items():
    (k, n), (low, high) = hits(t), wilson(*hits(t))
    counts = {c: int((t["code"] == c).sum()) for c in TYPES}
    print(f"   {name}: {k} of {n:,} = {100 * k / n:.1f}% (95% CI {low:.1f} to {high:.1f})", counts)
    table4.append({"file": name, **counts, "any figure": k, "records": n,
                   "share %": round(100 * k / n, 1), "low": round(low, 1), "high": round(high, 1)})
    keep(f"{name} count", k, 0); keep(f"{name} share", 100 * k / n, 1)
    keep(f"{name} low", low, 1); keep(f"{name} high", high, 1)
save(pd.DataFrame(table4), "table4.csv")

# ---------- Table 5 ----------
print("TABLE 5. Do some kinds of system report more?")
table5 = []


def group(label, one, two):
    a, b = hits(one), hits(two)
    odds, p = fisher(a, b)
    print(f"   {label}: {a[0]} of {a[1]} or {b[0]} of {b[1]:,}; odds ratio {odds:.2f}, p = {p:.2f}")
    table5.append({"comparison": label, "group": f"{a[0]} of {a[1]}", "others": f"{b[0]} of {b[1]}",
                   "statistic": round(odds, 2), "p": round(p, 2)})
    keep(f"{label} odds", odds, 2); keep(f"{label} p", p, 2)


for name in ("US 2024", "US 2025"):
    t = files[name][files[name]["high_impact"] != ""]            # leave out unanswered
    group(f"{name} high-impact", t[t["high_impact"] == "yes"], t[t["high_impact"] == "no"])
    t = t[t["agency"] != "VA"]
    group(f"{name} high-impact without VA", t[t["high_impact"] == "yes"], t[t["high_impact"] == "no"])
genai = us25["ai_type"].isin(["Generative AI", "Agentic AI"])
group("US 2025 generative or agentic", us25[genai], us25[~genai])

kinds = ["Contracting and In House", "In-house Development", "Vendor Purchased"]
shares = [hits(us25[us25["sourcing"] == k]) for k in kinds]
chi, p, df, _ = chi2_contingency([[k for k, n in shares], [n - k for k, n in shares]])
print("   US 2025 mixed, in-house, purchased:", ", ".join(f"{100 * k / n:.1f}%" for k, n in shares),
      f"; chi-square {chi:.2f}, df {df}, p = {p:.2f}")
table5.append({"comparison": "US 2025 sourcing", "group": "; ".join(f"{k} of {n}" for k, n in shares),
               "others": "", "statistic": round(chi, 2), "p": round(p, 2)})
keep("sourcing chi-square", chi, 2); keep("sourcing p", p, 2)
save(pd.DataFrame(table5), "table5.csv")

# ---------- Largest agencies, and countries against each other ----------
print("OTHER RESULTS")
k, n = hits(us25[~us25["agency"].isin(["VA", "HHS"])])
print(f"   US 2025 without VA and HHS: {k} of {n:,} = {100 * k / n:.1f}%")
keep("US 2025 without VA and HHS", 100 * k / n, 1)
for one, two in (("Canada", "US 2024"), ("Canada", "US 2025"), ("UK", "US 2025"), ("UK", "Canada")):
    p = fisher(hits(files[one]), hits(files[two]))[1]
    print(f"   {one} against {two}: p = {p:.3g}")
    keep(f"{one} against {two} p", p, 3)
k, n = hits(files["UK"])
p = fisher((k - 1, n), hits(files["Canada"]))[1]
print(f"   UK without the accuracy case: {100 * (k - 1) / n:.1f}%, against Canada p = {p:.2f}")
keep("UK without accuracy case p", p, 2)

# ---------- Agreement ----------
print("AGREEMENT BETWEEN CODERS")


def agreement(label, a, b):
    yes_a, yes_b = np.array(a != "none"), np.array(b != "none")
    low, high = kappa_range(yes_a, yes_b)
    print(f"   {label}, figure or not: {(yes_a == yes_b).sum()} of {len(a)}, "
          f"kappa {kappa(yes_a, yes_b):.2f} (95% CI {low:.2f} to {high:.2f})")
    both = np.array(a.isin(TYPES) & b.isin(TYPES))
    x, y = np.array(a)[both], np.array(b)[both]
    print(f"   {label}, type of benefit: {(x == y).sum()} of {len(x)}, kappa {kappa(x, y):.2f}")
    keep(f"{label} agree", (yes_a == yes_b).sum(), 0); keep(f"{label} kappa", kappa(yes_a, yes_b), 2)
    keep(f"{label} kappa low", low, 2); keep(f"{label} kappa high", high, 2)
    keep(f"{label} type agree", (x == y).sum(), 0); keep(f"{label} type kappa", kappa(x, y), 2)


ai = pd.read_csv(CODES / "ai_coders.csv", keep_default_na=False)
agreement("Claude and DeepSeek", ai["claude"], ai["deepseek"])
human = pd.read_csv(CODES / "human_sample.csv", encoding="utf-8-sig", keep_default_na=False)
human = human[human["human_code"] != ""]                        # one record was left blank
agreement("Final and co-author", human["final_code"], human["human_code"])
save(pd.DataFrame(results), "results.csv")
