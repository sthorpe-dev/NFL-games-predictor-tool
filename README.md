# 🏈 GridironQuant AI — Pre-Game NFL Matchup & Edge Prediction Engine

[![GitHub Actions NFL Pipeline](https://img.shields.io/badge/Automated%20Pipeline-GitHub%20Actions-2088FF?logo=github-actions&logoColor=white)](#4-automated-est-execution--kickoff-lock-schedule)
[![Python 3.11](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](#2-mathematical-framework--ensemble-methodology)
[![Pre-Game Lock](https://img.shields.io/badge/Integrity-Strict%20Pre--Kickoff%20Lock-10B981)](#5-immutable-audit-ledger--grading-integrity)

**GridironQuant AI** is a serverless, strictly pre-game NFL quantitative prediction engine and live analytical splash page hosted on GitHub Pages. It synthesizes **Vig-Free Sportsbook Consensus Odds**, **Play-by-Play Expected Points Added (EPA/Play)**, **Record-Adjusted Dynamic Elo**, **Hourly Stadium Meteorology**, and **Real-Time Injury/Roster Wire Sentiment** to estimate true win probabilities and identify positive expected value (`+EV`) market edges for every NFL matchup.

Once a game kicks off, its pre-game projection, betting lines, and weather snapshot are **permanently frozen**—zero in-play volatility or retroactive data overwrites—and automatically graded into an immutable public audit ledger (`data/ledger.json`).

---

## 1. System Architecture

GridironQuant operates without backend servers, databases, or exposed client-side API keys:

| Component | Path | Responsibility |
| :--- | :--- | :--- |
| **Quantitative Engine** | `scripts/update_engine.py` | Pulls live schedules, vig-free sportsbook consensus lines, hourly stadium weather, and breaking NFL news; computes ensemble probabilities; grades completed matchups. |
| **EST Cron Scheduler** | `.github/workflows/nfl_pipeline.yml` | Executes the Python engine on an Eastern Time (`America/New_York`) schedule and commits updated JSON artifacts back to the repository. |
| **Live State & Audit Store** | `data/current_week.json`<br>`data/ledger.json` | Stores the active week's matchup cards and the permanent, append-only record of every locked pre-game prediction since launch. |
| **Analytical Frontend** | `index.html` | Zero-build mobile-first UI featuring official NFL team hex palettes, vector logos, `+EV` edge filtering, expandable quant drawers, and a full Historical Audit Ledger tab. |

---

## 2. Mathematical Framework & Ensemble Methodology

Rather than relying on a single heuristic, GridironQuant computes three distinct probability distributions—**Market Wisdom**, **Play-Level Efficiency (EPA)**, and **Macro Team Strength (Elo)**—before applying bounded situational modifiers for meteorology and breaking roster news.

### 2.1 Vig-Free Sportsbook Consensus Probability ($P_{\text{mkt}}$)
Raw sportsbook moneylines include bookmaker vigorish ("overround"), causing implied probabilities to sum to greater than $1.00$. Furthermore, averaging raw positive and negative American odds directly introduces mathematical distortion around pick'em (`±100`) lines.

For every sampled US sportsbook $b \in \{1, \dots, B\}$ via **The Odds API v4**, each American moneyline $O_b$ is first converted into raw implied probability $q_b$:

$$q_b = \begin{cases} \dfrac{-O_b}{-O_b + 100} & \text{if } O_b < 0 \\[10pt] \dfrac{100}{O_b + 100} & \text{if } O_b > 0 \end{cases}$$

We compute the mean raw probabilities across all sampled books ($\bar{q}_{\text{home}}, \bar{q}_{\text{away}}$) and normalize out the vigorish using multiplicative proportional stripping to isolate the true market-implied home win probability:

$$P_{\text{mkt}} = \frac{\bar{q}_{\text{home}}}{\bar{q}_{\text{home}} + \bar{q}_{\text{away}}}$$

*(Fallback: If pre-game moneyline data is unavailable for a slate slot, market probability is derived from the consensus point spread $S_{\text{home}}$ via logistic calibration: $P_{\text{mkt}} = [1 + \exp(0.145 \cdot S_{\text{home}})]^{-1}$.)*

---

### 2.2 Net Expected Points Added Efficiency ($P_{\text{epa}}$)
Expected Points Added per play ($\text{EPA/play}$) measures unit efficiency after accounting for down, distance, and field position. Note that for defensive EPA, negative values represent points prevented (superior defense).

For both the home and away franchises, net per-play efficiency is calculated as:

$$\text{NetEPA}_{i} = \text{OffEPA}_{i} - \text{DefEPA}_{i}$$

$$\Delta\text{EPA} = \text{NetEPA}_{\text{home}} - \text{NetEPA}_{\text{away}}$$

The net efficiency differential $\Delta\text{EPA}$ is mapped onto $[0, 1]$ via a logistic link function calibrated to historical NFL per-play variance ($\beta_{\text{epa}} = 5.2$):

$$P_{\text{epa}} = \frac{1}{1 + e^{-5.2 \cdot \Delta\text{EPA}}}$$

---

### 2.3 Dynamic Power Elo Rating ($P_{\text{elo}}$)
Each franchise carries a baseline structural Elo prior ($R_{\text{base}}$) dynamically adjusted by its current-season win percentage ($W\%$) and an empirical modern NFL Home-Field Advantage constant ($\text{HFA} = +42\text{ Elo} \approx 1.68\text{ points}$):

$$R_{\text{home}} = R_{\text{base, home}} + 160(W\%_{\text{home}} - 0.50) + 42$$

$$R_{\text{away}} = R_{\text{base, away}} + 160(W\%_{\text{away}} - 0.50)$$

Win probability follows the standard base-10 Bradley-Terry / Elo logistic curve:

$$P_{\text{elo}} = \frac{1}{1 + 10^{(R_{\text{away}} - R_{\text{home}}) / 400}}$$

---

### 2.4 Stadium Meteorology & Roster News Modifiers ($\delta_{\text{wx}}, \delta_{\text{news}}$)

1. **Meteorological Drag ($\delta_{\text{wx}}$):** Every NFL stadium is mapped by exact GPS latitude/longitude and roof classification (`Open`, `Retractable`, `Dome`). Climate-controlled venues receive $\delta_{\text{wx}} = 0$. For open-air stadiums, hourly kickoff forecasts from **Open-Meteo** apply additive penalties when severe thresholds are breached:
   * **Crosswinds $\ge 15\text{ mph}$:** Depresses deep passing average depth of target (aDOT) and field-goal make percentage by $-\min(0.06, 0.004 \times (\text{Wind} - 14))$.
   * **Precipitation Probability $\ge 50\%$:** Applies a $-0.025$ wet-ball turnover/footing drag.
   * **Ambient Temperature $\le 28^\circ\text{F}$:** Applies a $-0.015$ sub-freezing handling drag.
   * The resulting meteorological score shifts win probability by $\pm 40\%$ of the penalty toward the superior defensive unit ($\text{DefEPA}_{\text{home}} < \text{DefEPA}_{\text{away}}$).

2. **Injury & Roster Wire Sentiment ($\delta_{\text{news}}$):** Real-time team news headlines and descriptions from ESPN's wire are scanned for high-leverage absence indicators (`out`, `injured reserve`, `concussion`, `doubtful`, `surgery`, `suspended` $\rightarrow -0.008$ per hit) and return indicators (`activated`, `cleared`, `full participant`, `healthy` $\rightarrow +0.006$ per hit), clamped within $[-0.045, +0.035]$ per team:

   $$\Delta_{\text{news}} = \delta_{\text{news, home}} - \delta_{\text{news, away}}$$

---

### 2.5 Master Ensemble Synthesis, Margin & Market Edge
The final pre-game home win probability blends the three core models (weighted by empirical out-of-sample log-loss performance) with the situational shifts, clipped to $[0.05, 0.95]$ to prevent tail overconfidence:

$$P_{\text{home}} = \text{clip}_{[0.05,\, 0.95]}\Big(0.42\,P_{\text{mkt}} + 0.33\,P_{\text{epa}} + 0.25\,P_{\text{elo}} + \Delta_{\text{news}} + \Delta_{\text{wx}}\Big)$$

$$P_{\text{away}} = 1 - P_{\text{home}}$$

From $P_{\text{home}}$, the engine derives two key handicapping outputs:
* **Projected Point Margin:** $\text{Margin}_{\text{home}} = 28.5 \times (P_{\text{home}} - 0.50)$
* **Market Value Edge (`+EV` Signal):** $\text{Edge}\% = (P_{\text{home}} - P_{\text{mkt}}) \times 100$. Games where $|\text{Edge}\%| \ge 3.0\%$ are flagged in the UI under the **`+EV Edge`** filter.

---

## 3. Data Sources

* **Sportsbook Betting Markets:** [The Odds API v4](https://the-odds-api.com/) (`americanfootball_nfl` — US Consensus `h2h`, `spreads`, `totals`). Executed server-side via GitHub Actions so free-tier monthly quota consumption stays under ~25 calls/month regardless of web traffic.
* **Schedules, Scores, Logos & News Wire:** ESPN Public NFL Site API (`/scoreboard` & `/news`).
* **Kickoff Meteorology:** [Open-Meteo Forecast API](https://open-meteo.com/) (hourly `temperature_2m`, `wind_speed_10m`, and `precipitation_probability`).

---

## 4. Automated EST Execution & Kickoff Lock Schedule

All updates are orchestrated in **Eastern Time (`America/New_York`)** via `.github/workflows/nfl_pipeline.yml`:

| Day & Time (EST) | Pipeline Action |
| :--- | :--- |
| **Tuesday • 8:30 AM** | Grades Monday Night Football into `ledger.json` and rolls `current_week.json` over to the upcoming NFL week slate. |
| **Friday • 10:00 AM** | Grades Thursday Night Football and incorporates Friday injury reports & line movement for Sunday/Monday games. |
| **Saturday • 8:00 PM** | Captures 48-hour roster elevations, sharp weekend moneyline movement, and updated Sunday weather fronts. |
| **Sunday • 9:30 AM** | Final pre-kickoff gameday sync incorporating active/inactive wire updates and kickoff wind/precipitation forecasts. |
| **Monday • 8:30 AM** | Grades all completed Sunday matchups, updates lifetime accuracy KPIs, and runs a final pre-game pass for Monday Night Football. |

---

## 5. Immutable Audit Ledger & Grading Integrity

To guarantee zero hindsight bias:
1. **Hard Timestamp Cutoff:** Prior to every model calculation, `update_engine.py` compares real-world `America/New_York` time (`NOW_EST`) against each game's UTC kickoff timestamp. Once `NOW_EST >= kickoff_time`, the game is skipped by the prediction/odds pipeline—preserving its exact pre-kickoff snapshot forever.
2. **Append-Only Grading:** Pre-game picks are written to `data/ledger.json` with an exact `locked_at_est` timestamp. After ESPN marks a game `completed`, the grading routine compares `predicted_winner` against the actual final score, records `✓ HIT` or `✕ MISS` (excluding rare ties from the denominator), and updates the lifetime **Verified Pre-Game Record** and **Audit Ledger** tab.

---

## 6. Deployment & Setup Guide

1. **Fork or Clone Repository:** Ensure the repository visibility is **Public** (for unlimited free GitHub Actions minutes and GitHub Pages hosting).
2. **Add Sportsbook API Secret:**
   * Register for a free API key at [the-odds-api.com](https://the-odds-api.com/).
   * In GitHub, navigate to **Settings → Secrets and variables → Actions → New repository secret**.
   * Name the secret `ODDS_API_KEY` and paste your key.
3. **Enable Workflow Write Permissions:**
   * Navigate to **Settings → Actions → General → Workflow permissions**.
   * Select **Read and write permissions** and click **Save**.
4. **Trigger Initial Slate Run:**
   * Open the **Actions** tab → select **NFL Quant Analytics & Schedule Engine** → click **Run workflow**.
5. **Enable GitHub Pages:**
   * Navigate to **Settings → Pages**, set **Source** to **Deploy from a branch**, select **`main`** and **`/ (root)`**, and click **Save**.

---

*Disclaimer: GridironQuant AI is an educational sports data science and quantitative modeling project. Probabilities and market edge signals are provided strictly for analytical and informational purposes.*
