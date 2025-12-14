import pandas as pd
import sqlite3
import os
from datetime import datetime, timezone

# -----------------------------
# Config
# -----------------------------
DATA_DIR = "data"
DB_PATH = os.path.join(DATA_DIR, "franchise_leaders.db")
os.makedirs(DATA_DIR, exist_ok=True)

# Pro Football Reference (Oilers / Titans franchise = OTI)
stats = {
    "passing": {
        "url": "https://www.pro-football-reference.com/teams/oti/career-passing.htm",
        "stat_col": "Yds"
    },
    "rushing": {
        "url": "https://www.pro-football-reference.com/teams/oti/career-rushing.htm",
        "stat_col": "Yds"
    },
    "receiving": {
        "url": "https://www.pro-football-reference.com/teams/oti/career-receiving.htm",
        "stat_col": "Yds"
    },
    "sacks": {
        "url": "https://www.pro-football-reference.com/teams/oti/career-defense.htm",
        "stat_col": "Sk"
    },
    "interceptions": {
        "url": "https://www.pro-football-reference.com/teams/oti/career-defense.htm",
        "stat_col": "Int"
    }
}

conn = sqlite3.connect(DB_PATH)

# -----------------------------
# Scrape each stat category
# -----------------------------
for stat, info in stats.items():
    print(f"Scraping {stat} leaders...")

    # ✅ pandas fetches the page itself (avoids 403)
    tables = pd.read_html(info["url"])
    df = tables[0].copy()

    # Flatten MultiIndex columns if present
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[1] if c[1] else c[0] for c in df.columns]

    player_col = next(c for c in df.columns if "player" in c.lower())
    stat_col = info["stat_col"]

    out = df[[player_col, stat_col]].copy()
    out.columns = ["Player", "Value"]

    # Clean numeric values safely
    out["Value"] = pd.to_numeric(
        out["Value"].astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    )

    out = out.dropna(subset=["Value"])

    out.to_csv(f"{DATA_DIR}/{stat}_leaders.csv", index=False)
    out.to_sql(stat, conn, if_exists="replace", index=False)

    print(f"Saved {stat}_leaders.csv")

# -----------------------------
# Metadata
# -----------------------------
pd.DataFrame([{
    "source": "Pro Football Reference (OTI franchise)",
    "scraped_at": datetime.now(timezone.utc).isoformat()
}]).to_sql("metadata", conn, if_exists="replace", index=False)

conn.close()
print("✅ Scraping complete")
