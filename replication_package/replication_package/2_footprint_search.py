"""STEP 2. Search every record for words about energy, carbon, water and computing.

The script finds the passages. A person must read them to decide whether a record
states what the AI itself uses. The paper's answer, after reading, is that none does.
"""
import re

import pandas as pd

from common import load_canada, load_uk, load_us, passages, save, tidy

WORDS = re.compile(
    r"(?:carbon footprint|energy (?:use|usage|consum\w*|efficien\w*|cost|demand)|electricit\w*|kwh"
    r"|power (?:consum|usage)\w*|compute (?:cost|efficien)\w*|computational (?:cost|resource|efficien)\w*"
    r"|environmental (?:impact|footprint|cost)\w*|data cent(?:er|re)s?|greenhouse|emission\w*|sustainab\w*)"
    r"|\b(?:carbon|co2|gpus?|footprint|kilowatt\w*|megawatt\w*|watts?|green (?:ai|it|comput\w*|cloud)"
    r"|energy[- ](?:intensive|hungry|saving\w*)|power[- ]hungry|water (?:use|usage|consum\w*)"
    r"|inference cost\w*|token cost\w*|environmentally|eco-?friendly|climate[- ](?:impact|cost)\w*)\b", re.I)
COMPUTING = re.compile(
    r"\bgpus?\b|graphics processing|compute cost"
    r"|computational(?:ly)? (?:cost|efficien|intensive|demanding|expensive)", re.I)
UNITS = re.compile(
    r"\d[\d,.]*\s*(?:kwh|mwh|gwh|twh|kw|mw|gw|watts?|joules?|mj|gj|tco2\w*"
    r"|(?:metric )?ton(?:ne)?s?(?: of)? (?:co2|carbon|ghg)\w*|kg ?co2\w*|gco2\w*|gallons|lit(?:er|re)s)\b", re.I)
FRENCH = re.compile(r"kwh|\bMWh?\b|\bkW\b|tonnes?|empreinte|consommation d.[\u00e9e]nergie"
                    r"|consommation [\u00e9e]lectrique|gaz \u00e0 effet", re.I)

y24, y25 = load_us()
canada, uk = load_canada(), load_uk()
whole = lambda t: t.agg(" | ".join, axis=1).map(tidy)          # every field joined together
french = [c for c in canada.columns if c.endswith("_fr")]
files = {
    "US 2024": ([f"2024-{i}" for i in range(len(y24))], whole(y24)),
    "US 2025": ([f"2025-{i}" for i in range(len(y25))], whole(y25)),
    "Canada": (canada["ai_register_id"], whole(canada.drop(columns=french))),
    "Canada (French)": (canada["ai_register_id"], whole(canada[french])),
    "UK": (uk["uid"], uk["text"].map(tidy)),
}

rows = []
print("RECORDS CONTAINING EACH KIND OF WORD")
for name, (uids, texts) in files.items():
    searches = {"french": FRENCH} if "French" in name else {
        "environment": WORDS, "computing": COMPUTING, "number with a unit": UNITS}
    for kind, pattern in searches.items():
        hits = [(u, t) for u, t in zip(uids, texts) if pattern.search(t)]
        print(f"   {name}, {kind}: {len(hits)}")
        rows += [{"file": name, "uid": u, "search": kind, "passages": passages(pattern, t),
                  "states_what_the_AI_uses (your answer)": ""} for u, t in hits]

topics = {"US 2024": (y24["8_topic_area"], "Energy & the Environment"), "US 2025": (y25["topic_area"], "Energy and Environment")}
print("FILED UNDER ENERGY AND ENVIRONMENT")
for name, (column, topic) in topics.items():
    print(f"   {name}: {(column == topic).sum()} of {len(column):,} ({100 * (column == topic).mean():.1f}%)")
kinds = y25["classification"].value_counts()
print(f"US 2025: {kinds['Generative AI']} generative and {kinds['Agentic AI']} agentic records")
save(pd.DataFrame(rows), "footprint_passages.csv")
