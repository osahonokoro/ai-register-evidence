"""STEP 1. Raw files -> one tidy table of all 6,318 records, with the final codes added.

The final codes were decided by reading. They are listed in data/codes/final_codes.csv.
"""
import pandas as pd

from common import CODES, load_canada, load_uk, load_us, save, tidy

y24, y25 = load_us()
canada, uk = load_canada(), load_uk()

STAGE = {"Operation and Maintenance": "in use", "Implementation and Assessment": "in use",
         "In production": "in use", "Deployed": "in use", "Pilot": "in use"}
HIGH_2024 = {"both", "rights-impacting", "safety-impacting"}

# ---------- United States ----------
a = pd.DataFrame({
    "uid": [f"2024-{i}" for i in range(len(y24))], "file": "US 2024",
    "agency": y24["3_abr"], "name": y24["2_use_case_name"],
    "in_use": y24["16_dev_stage"].map(STAGE).eq("in use"),
    "high_impact": y24["17_impact_type"].str.lower().isin(HIGH_2024).map({True: "yes", False: "no"}),
    "ai_type": "", "sourcing": y24["22_dev_method"], "topic": y24["8_topic_area"],
    "benefit_blank": y24["11_purpose_benefits"].eq(""),
    "text": y24["11_purpose_benefits"] + " || " + y24["12_outputs"]})
b = pd.DataFrame({
    "uid": [f"2025-{i}" for i in range(len(y25))], "file": "US 2025",
    "agency": y25["agency"], "name": y25["use_case_name"],
    "in_use": y25["development_stage"].map(STAGE).eq("in use"),
    "high_impact": y25["is_high_impact"].map(lambda v: "" if v == "" else "yes" if v == "High-impact" else "no"),
    "ai_type": y25["classification"], "sourcing": y25["contracting_usage"], "topic": y25["topic_area"],
    "benefit_blank": y25["benefits"].eq(""),
    "text": y25["problem_solved"] + " || " + y25["benefits"] + " || " + y25["system_outputs"]})

# ---------- Canada and the United Kingdom ----------
FIELDS = ["description_ai_system_en", "ai_system_capabilities_en", "data_sources_en", "ai_system_results_en"]
c = pd.DataFrame({
    "uid": canada["ai_register_id"], "file": "Canada", "agency": canada["government_organization"],
    "name": canada["name_ai_system_en"],
    "in_use": canada["ai_system_status_en"].str.strip().str.lower().eq("in production"),
    "benefit_blank": canada["ai_system_results_en"].str.strip().eq(""),
    "text": canada[FIELDS].agg(" || ".join, axis=1).map(tidy)})
d = uk[["uid", "agency", "name", "text"]].assign(
    file="UK", in_use=~uk["phase"].isin(["retired", "pre-deployment"]), text=uk["text"].map(tidy))

# ---------- Join, then add the final codes ----------
records = pd.concat([a, b, c, d], ignore_index=True)
codes = pd.read_csv(CODES / "final_codes.csv", encoding="utf-8-sig").set_index("uid")["final_code"]
assert codes.index.isin(records.loc[records["in_use"], "uid"]).all(), "a coded record is missing"
records["code"] = records["uid"].map(codes)
records.loc[records["in_use"] & records["code"].isna(), "code"] = "none"

print("ALL RECORDS:", f"{len(records):,}")
for name, t in records.groupby("file", sort=False):
    use = t[t["in_use"]]
    print(f"   {name}: {len(t):,} records, {len(use):,} in use, {use['agency'].nunique()} agencies")
blank = records[records["in_use"] & records["benefit_blank"].eq(True)].groupby("file").size()
print("   Benefit or results question left blank, systems in use:", blank.to_dict())
save(records, "records.csv")
