"""STEP 3. Search systems in use for passages that may give a benefit figure.

This makes a reading list. It does not decide anything: most passages are volumes,
dates or dataset sizes. The coders read them and applied the rules in coding/.
"""
import re

import pandas as pd

from common import OUT, TYPES, load_uk, passages, save, uk_sections

NUM = r"(?:\d[\d,.]*|half|one|two|three|four|five|six|seven|eight|nine|ten|twelve|fifteen|twenty|thirty|forty|fifty|sixty|ninety|hundreds?|thousands?|millions?|dozens?|several|a few)"
FIGURE = re.compile(
    rf"\d[\d,.]*\s*%|per ?cent|[$\u00a3]\s*\d"                                    # 30%, $5
    rf"|\b{NUM}\+?[ -]?(?:(?:to|-) ?\d+ )?(?:[a-z]+ ){{0,2}}"                      # 20 staff hours, 3 days
    r"(?:x|times|fold|hours?|hrs?|minutes?|mins?|seconds?|days?|weeks?|months?|years?|FTEs?|staff|dollars)\b"
    r"|\b\d[\d,.]*(?:x|k)\b"                                                       # 30x, 47K
    r"|\b(?:half|halv\w+|twice|doubl\w+|tripl\w+|thirds?|quarter|tenfold|fifth)\b"  # in words
    r"|\br ?(?:2|\^2|\u00b2|-?squared)\b|\br\u00b2|\br ?= ?0?\.\d"                              # model fit, R2 = 0.8
    r"|(?:hours?|days?|weeks?|months?|minutes?) (?:in)?to ", re.I)                  # from weeks to days
CHANGE = r"(?:sav\w+|reduc\w+|increas\w+|faster|accura\w+|precision|recall|auc|decreas\w+|cut\w*|outperform\w*|improv\w+|recover\w+|prevent\w+|identified|detect\w*|error rate)"
NEAR = re.compile(rf"\b{CHANGE}\b.{{0,60}}?\d|\d.{{0,60}}?\b{CHANGE}\b", re.I)      # a number near a word for change
UK_PARTS = re.compile(r"^(2 - desc|description|summary|1\. summary|2\.\d|3\.1|3\.3|detailed desc|benefit|scope|previous|alternative|rationale)", re.I)

records = pd.read_csv(OUT / "records.csv", encoding="utf-8-sig", keep_default_na=False)
records = records[records["in_use"].astype(str) == "True"].copy()
uk = load_uk().set_index("uid")["text"]                                            # UK: only the relevant sections
is_uk = records["file"] == "UK"
records.loc[is_uk, "text"] = [" || ".join(f"{h}: {t}" for h, t in uk_sections(uk[u]) if UK_PARTS.match(h))
                              for u in records.loc[is_uk, "uid"]]

records["passages"] = [passages(FIGURE, t, most=8) or passages(NEAR, t) for t in records["text"]]
found = records[records["passages"] != ""]
coded = records[records["code"].isin(TYPES)]
print("READING LIST")
for name, t in records.groupby("file", sort=False):
    n = (t["passages"] != "").sum()
    print(f"   {name}: {n} of {len(t):,} systems in use have a passage to read")
missed = coded[coded["passages"] == ""]["uid"].tolist()
print(f"   Coded benefit records found by the search: {len(coded) - len(missed)} of {len(coded)}", missed or "")
save(found[["file", "uid", "agency", "name", "passages", "code"]], "benefit_passages.csv")
