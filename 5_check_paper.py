"""STEP 5. Compare the results of step 4 with the numbers printed in the paper.

If you change a code or a number in the paper, change it in PAPER too.
"""
import pandas as pd

from common import OUT

PAPER = {
    "US 2024 count": "21",
    "US 2024 share": "1.8",
    "US 2024 low": "1.2",
    "US 2024 high": "2.7",
    "US 2025 count": "37",
    "US 2025 share": "2.5",
    "US 2025 low": "1.8",
    "US 2025 high": "3.4",
    "Canada count": "7",
    "Canada share": "4.4",
    "Canada low": "2.1",
    "Canada high": "8.8",
    "UK count": "15",
    "UK share": "10.3",
    "UK low": "6.4",
    "UK high": "16.4",
    "US 2024 high-impact odds": "2.11",
    "US 2024 high-impact p": "0.11",
    "US 2024 high-impact without VA odds": "0.41",
    "US 2024 high-impact without VA p": "0.71",
    "US 2025 high-impact odds": "1.81",
    "US 2025 high-impact p": "0.12",
    "US 2025 high-impact without VA odds": "1.00",
    "US 2025 high-impact without VA p": "1.00",
    "US 2025 generative or agentic odds": "1.61",
    "US 2025 generative or agentic p": "0.20",
    "sourcing chi-square": "2.51",
    "sourcing p": "0.28",
    "US 2025 without VA and HHS": "1.1",
    "Canada against US 2024 p": "0.07",
    "Canada against US 2025 p": "0.19",
    "UK against US 2025 p": "0.000",
    "UK against Canada p": "0.049",
    "UK without accuracy case p": "0.07",
    "Claude and DeepSeek agree": "311",
    "Claude and DeepSeek kappa": "0.97",
    "Claude and DeepSeek kappa low": "0.94",
    "Claude and DeepSeek kappa high": "1.00",
    "Claude and DeepSeek type agree": "71",
    "Claude and DeepSeek type kappa": "0.83",
    "Final and co-author agree": "32",
    "Final and co-author kappa": "0.62",
    "Final and co-author kappa low": "0.33",
    "Final and co-author kappa high": "0.85",
    "Final and co-author type agree": "9",
    "Final and co-author type kappa": "0.84",
}

mine = pd.read_csv(OUT / "results.csv", dtype=str, encoding="utf-8-sig").set_index("result")["value"]
wrong = 0
for name, paper in PAPER.items():
    places = len(paper.partition(".")[2])
    ok = name in mine and f"{float(mine[name]):.{places}f}" == paper
    if not ok:
        wrong += 1
        print(f"   DIFFERENT  {name}: paper {paper}, script {mine.get(name, 'missing')}")
print(f"{len(PAPER) - wrong} of {len(PAPER)} numbers match the paper.")
