import os
import json
import math
import datetime
import pytz
import requests

EST = pytz.timezone("America/New_York")
NOW_EST = datetime.datetime.now(EST)

DATA_DIR = "data"
CURRENT_WEEK_FILE = os.path.join(DATA_DIR, "current_week.json")
LEDGER_FILE = os.path.join(DATA_DIR, "ledger.json")
ODDS_API_KEY = os.environ.get("ODDS_API_KEY", "").strip()

NFL_TEAMS = {
    "ARI": {"name": "Arizona Cardinals", "primary": "#97233F", "secondary": "#000000", "lat": 33.5276, "lon": -112.2626, "roof": "Retractable", "base_elo": 1475, "off_epa": -0.01, "def_epa": 0.03},
    "ATL": {"name": "Atlanta Falcons", "primary": "#A71930", "secondary": "#000000", "lat": 33.7554, "lon": -84.4010, "roof": "Retractable", "base_elo": 1490, "off_epa": 0.02, "def_epa": 0.01},
    "BAL": {"name": "Baltimore Ravens", "primary": "#241773", "secondary": "#9E7C0C", "lat": 39.2780, "lon": -76.6227, "roof": "Open", "base_elo": 1625, "off_epa": 0.14, "def_epa": -0.07},
    "BUF": {"name": "Buffalo Bills", "primary": "#00338D", "secondary": "#C60C30", "lat": 42.7738, "lon": -78.7870, "roof": "Open", "base_elo": 1640, "off_epa": 0.16, "def_epa": -0.05},
    "CAR": {"name": "Carolina Panthers", "primary": "#0085CA", "secondary": "#101820", "lat": 35.2258, "lon": -80.8528, "roof": "Open", "base_elo": 1415, "off_epa": -0.07, "def_epa": 0.06},
    "CHI": {"name": "Chicago Bears", "primary": "#0B162A", "secondary": "#C83803", "lat": 41.8623, "lon": -87.6167, "roof": "Open", "base_elo": 1495, "off_epa": 0.01, "def_epa": -0.04},
    "CIN": {"name": "Cincinnati Bengals", "primary": "#FB4F14", "secondary": "#000000", "lat": 39.0955, "lon": -84.5161, "roof": "Open", "base_elo": 1565, "off_epa": 0.11, "def_epa": 0.02},
    "CLE": {"name": "Cleveland Browns", "primary": "#311D00", "secondary": "#FF3C00", "lat": 41.5061, "lon": -81.6995, "roof": "Open", "base_elo": 1465, "off_epa": -0.05, "def_epa": -0.06},
    "DAL": {"name": "Dallas Cowboys", "primary": "#003594", "secondary": "#869397", "lat": 32.7473, "lon": -97.0945, "roof": "Retractable", "base_elo": 1510, "off_epa": 0.03, "def_epa": 0.01},
    "DEN": {"name": "Denver Broncos", "primary": "#FB4F14", "secondary": "#002244", "lat": 39.7439, "lon": -105.0201, "roof": "Open", "base_elo": 1535, "off_epa": 0.03, "def_epa": -0.08},
    "DET": {"name": "Detroit Lions", "primary": "#0076B6", "secondary": "#B0B7BC", "lat": 42.3400, "lon": -83.0456, "roof": "Dome", "base_elo": 1645, "off_epa": 0.17, "def_epa": -0.06},
    "GB":  {"name": "Green Bay Packers", "primary": "#203731", "secondary": "#FFB612", "lat": 44.5013, "lon": -88.0622, "roof": "Open", "base_elo": 1585, "off_epa": 0.10, "def_epa": -0.04},
    "HOU": {"name": "Houston Texans", "primary": "#03202F", "secondary": "#A71930", "lat": 29.6847, "lon": -95.4107, "roof": "Retractable", "base_elo": 1550, "off_epa": 0.05, "def_epa": -0.05},
    "IND": {"name": "Indianapolis Colts", "primary": "#002C5F", "secondary": "#A2AAAD", "lat": 39.7601, "lon": -86.1639, "roof": "Retractable", "base_elo": 1505, "off_epa": 0.02, "def_epa": 0.01},
    "JAX": {"name": "Jacksonville Jaguars", "primary": "#006778", "secondary": "#D7A22A", "lat": 30.3240, "lon": -81.6373, "roof": "Open", "base_elo": 1460, "off_epa": -0.02, "def_epa": 0.04},
    "KC":  {"name": "Kansas City Chiefs", "primary": "#E31837", "secondary": "#FFB81C", "lat": 39.0489, "lon": -94.4839, "roof": "Open", "base_elo": 1650, "off_epa": 0.13, "def_epa": -0.08},
    "LAC": {"name": "Los Angeles Chargers", "primary": "#0080C6", "secondary": "#FFC20E", "lat": 33.9535, "lon": -118.3390, "roof": "Dome", "base_elo": 1560, "off_epa": 0.06, "def_epa": -0.06},
    "LAR": {"name": "Los Angeles Rams", "primary": "#003594", "secondary": "#FFA300", "lat": 33.9535, "lon": -118.3390, "roof": "Dome", "base_elo": 1545, "off_epa": 0.07, "def_epa": 0.00},
    "LV":  {"name": "Las Vegas Raiders", "primary": "#000000", "secondary": "#A5ACAF", "lat": 36.0909, "lon": -115.1833, "roof": "Dome", "base_elo": 1420, "off_epa": -0.08, "def_epa": 0.03},
    "MIA": {"name": "Miami Dolphins", "primary": "#008E97", "secondary": "#FC4C02", "lat": 25.9580, "lon": -80.2389, "roof": "Open", "base_elo": 1515, "off_epa": 0.05, "def_epa": 0.00},
    "MIN": {"name": "Minnesota Vikings", "primary": "#4F2683", "secondary": "#FFC62F", "lat": 44.9736, "lon": -93.2575, "roof": "Dome", "base_elo": 1590, "off_epa": 0.08, "def_epa": -0.09},
    "NE":  {"name": "New England Patriots", "primary": "#002244", "secondary": "#C60C30", "lat": 42.0909, "lon": -71.2643, "roof": "Open", "base_elo": 1430, "off_epa": -0.06, "def_epa": 0.02},
    "NO":  {"name": "New Orleans Saints", "primary": "#D3BC8D", "secondary": "#101820", "lat": 29.9511, "lon": -90.0812, "roof": "Dome", "base_elo": 1455, "off_epa": -0.03, "def_epa": 0.02},
    "NYG": {"name": "New York Giants", "primary": "#0B2265", "secondary": "#A71930", "lat": 40.8128, "lon": -74.0742, "roof": "Open", "base_elo": 1405, "off_epa": -0.09, "def_epa": 0.04},
    "NYJ": {"name": "New York Jets", "primary": "#125740", "secondary": "#000000", "lat": 40.8128, "lon": -74.0742, "roof": "Open", "base_elo": 1450, "off_epa": -0.04, "def_epa": -0.03},
    "PHI": {"name": "Philadelphia Eagles", "primary": "#004C54", "secondary": "#A5ACAF", "lat": 39.9012, "lon": -75.1675, "roof": "Open", "base_elo": 1630, "off_epa": 0.13, "def_epa": -0.08},
    "PIT": {"name": "Pittsburgh Steelers", "primary": "#FFB612", "secondary": "#101820", "lat": 40.4468, "lon": -80.0158, "roof": "Open", "base_elo": 1570, "off_epa": 0.03, "def_epa": -0.09},
    "SEA": {"name": "Seattle Seahawks", "primary": "#002244", "secondary": "#69BE28", "lat": 47.5952, "lon": -122.3316, "roof": "Open", "base_elo": 1540, "off_epa": 0.05, "def_epa": -0.02},
    "SF":  {"name": "San Francisco 49ers", "primary": "#AA0000", "secondary": "#B3995D", "lat": 37.4033, "lon": -121.9694, "roof": "Open", "base_elo": 1595, "off_epa": 0.12, "def_epa": -0.05},
    "TB":  {"name": "Tampa Bay Buccaneers", "primary": "#D50A0A", "secondary": "#34302B", "lat": 27.9759, "lon": -82.5033, "roof": "Open", "base_elo": 1545, "off_epa": 0.08, "def_epa": 0.01},
    "TEN": {"name": "Tennessee Titans", "primary": "#0C2340", "secondary": "#4B92DB", "lat": 36.1665, "lon": -86.7713, "roof": "Open", "base_elo": 1415, "off_epa": -0.07, "def_epa": 0.03},
    "WAS": {"name": "Washington Commanders", "primary": "#5A1414", "secondary": "#FFB612", "lat": 38.9076, "lon": -76.8645, "roof": "Open", "base_elo": 1555, "off_epa": 0.10, "def_epa": 0.02}
}


def resolve_team_abbr(raw_name):
    """Maps any API team string ('LA Rams', 'Los Angeles Rams', 'NY Jets', 'WSH') to 3-letter NFL key."""
    if not raw_name:
        return None
    clean = raw_name.strip().lower()
    if clean == "wsh":
        return "WAS"
    for abbr, meta in NFL_TEAMS.items():
        full = meta["name"].lower()
        mascot = full.split()[-1]
        if clean == full or clean == abbr.lower() or clean.endswith(mascot):
            return abbr
    return None


def load_json(filepath, default):
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return default
    return default


def save_json(filepath, payload):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)


def american_to_prob(odds):
    if odds is None or odds == 0:
        return 0.5
    return (-odds) / ((-odds) + 100.0) if odds < 0 else 100.0 / (odds + 100.0)


def prob_to_american(prob):
    """Converts an implied probability (0-1) into standard American Moneyline odds."""
    p = max(0.01, min(0.99, prob))
    if abs(p - 0.5) < 0.002:
        return -105
    if p > 0.5:
        return -round((p / (1.0 - p)) * 100)
    return round(((1.0 - p) / p) * 100)


def fetch_odds_map():
    """Fetches pre-game NFL Moneyline, Spread, and Over/Under from The Odds API v4."""
    if not ODDS_API_KEY:
        print("WARNING: ODDS_API_KEY secret is empty! Add it under Settings -> Secrets -> Actions.")
        return {}
    url = "https://api.the-odds-api.com/v4/sports/americanfootball_nfl/odds"
    params = {
        "apiKey": ODDS_API_KEY,
        "regions": "us",
        "markets": "h2h,spreads,totals",
        "oddsFormat": "american"
    }
    try:
        resp = requests.get(url, params=params, timeout=15)
        rem = resp.headers.get("x-requests-remaining", "unknown")
        print(f"The Odds API Status: HTTP {resp.status_code} | Credits Remaining: {rem}")
        resp.raise_for_status()

        events = resp.json()
        odds_lookup = {}
        for ev in events:
            # Strict Pre-Game Rule: Skip games that have already kicked off
            commence_str = ev.get("commence_time")
            if commence_str:
                commence_dt = datetime.datetime.fromisoformat(commence_str.replace("Z", "+00:00")).astimezone(EST)
                if NOW_EST >= commence_dt:
                    continue

            home_abbr = resolve_team_abbr(ev.get("home_team"))
            away_abbr = resolve_team_abbr(ev.get("away_team"))
            if not home_abbr or not away_abbr:
                continue

            h_probs, a_probs, spreads, totals = [], [], [], []
            books = ev.get("bookmakers", [])
            for b in books:
                for m in b.get("markets", []):
                    key = m.get("key")
                    for o in m.get("outcomes", []):
                        o_abbr = resolve_team_abbr(o.get("name"))
                        if key == "h2h":
                            if o_abbr == home_abbr:
                                h_probs.append(american_to_prob(o["price"]))
                            elif o_abbr == away_abbr:
                                a_probs.append(american_to_prob(o["price"]))
                        elif key == "spreads" and o_abbr == home_abbr:
                            if o.get("point") is not None:
                                spreads.append(float(o["point"]))
                        elif key == "totals" and o.get("name") == "Over":
                            if o.get("point") is not None:
                                totals.append(float(o["point"]))

            if h_probs and a_probs:
                avg_raw_h = sum(h_probs) / len(h_probs)
                avg_raw_a = sum(a_probs) / len(a_probs)
                vig_free_home = avg_raw_h / (avg_raw_h + avg_raw_a)
                consensus_h_ml = prob_to_american(avg_raw_h)
                consensus_a_ml = prob_to_american(avg_raw_a)
            else:
                consensus_h_ml, consensus_a_ml, vig_free_home = None, None, None

            odds_lookup[f"{away_abbr}@{home_abbr}"] = {
                "home_ml": consensus_h_ml,
                "away_ml": consensus_a_ml,
                "home_spread": round(sum(spreads) / len(spreads), 1) if spreads else None,
                "over_under": round(sum(totals) / len(totals), 1) if totals else None,
                "market_home_prob": vig_free_home,
                "books_sampled": len(books)
            }
        print(f"Matched pre-game sportsbook odds for {len(odds_lookup)} upcoming NFL games.")
        return odds_lookup
    except Exception as e:
        print(f"Odds API Fetch Error: {e}")
        return {}


def fetch_stadium_weather(team_abbr, kickoff_iso):
    meta = NFL_TEAMS[team_abbr]
    if meta["roof"] in ("Dome", "Retractable"):
        return {
            "summary": f"Climate Controlled ({meta['roof']})",
            "temp_f": 72,
            "wind_mph": 0,
            "precip_prob": 0,
            "impact_score": 0.0,
            "note": "Zero wind or precipitation drag; optimal passing conditions."
        }
    try:
        dt = datetime.datetime.fromisoformat(kickoff_iso.replace("Z", "+00:00"))
        date_str = dt.strftime("%Y-%m-%d")
        params = {
            "latitude": meta["lat"],
            "longitude": meta["lon"],
            "hourly": "temperature_2m,precipitation_probability,wind_speed_10m",
            "temperature_unit": "fahrenheit",
            "wind_speed_unit": "mph",
            "start_date": date_str,
            "end_date": date_str,
            "timezone": "UTC"
        }
        r = requests.get("https://api.open-meteo.com/v1/forecast", params=params, timeout=10).json()
        hourly = r.get("hourly", {})
        target_hour = dt.strftime("%Y-%m-%dT%H:00")
        idx = hourly.get("time", []).index(target_hour) if target_hour in hourly.get("time", []) else 12

        temp = round(hourly["temperature_2m"][idx])
        wind = round(hourly["wind_speed_10m"][idx])
        precip = round(hourly["precipitation_probability"][idx])

        impact, notes = 0.0, []
        if wind >= 15:
            impact -= min(0.06, (wind - 14) * 0.004)
            notes.append(f"High crosswinds ({wind} mph) compress aDOT & FG accuracy")
        if precip >= 50:
            impact -= 0.025
            notes.append(f"Elevated precipitation risk ({precip}%)")
        if temp <= 28:
            impact -= 0.015
            notes.append(f"Sub-freezing turf/ball handling ({temp}°F)")

        return {
            "summary": f"{temp}°F • Wind {wind} mph • Precip {precip}%",
            "temp_f": temp,
            "wind_mph": wind,
            "precip_prob": precip,
            "impact_score": round(impact, 4),
            "note": "; ".join(notes) if notes else "Clean outdoor conditions; minimal meteorological drag."
        }
    except Exception:
        return {
            "summary": "Outdoor Venue (Forecast Pending)",
            "temp_f": 50,
            "wind_mph": 6,
            "precip_prob": 10,
            "impact_score": 0.0,
            "note": "Standard seasonal outdoor conditions."
        }


POSITION_IMPACT_WEIGHTS = {
    "QB": 0.055,
    "OT": 0.016, "LT": 0.018, "RT": 0.014,
    "DE": 0.015, "EDGE": 0.015, "LB": 0.010,
    "CB": 0.015, "S": 0.011,
    "WR": 0.014, "TE": 0.010, "RB": 0.010,
    "C": 0.012, "G": 0.009, "DT": 0.011
}

STATUS_MULTIPLIERS = {
    "Out": -1.0,
    "Injured Reserve": -1.0,
    "Suspension": -1.0,
    "Doubtful": -0.75,
    "Questionable": -0.25
}


def fetch_matchup_impact(game_id, home_abbr, away_abbr):
    """Pulls structured official NFL injury reports & game-specific news for this exact matchup."""
    url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/summary?event={game_id}"
    result = {
        home_abbr: {"items": [], "delta": 0.0},
        away_abbr: {"items": [], "delta": 0.0}
    }
    try:
        data = requests.get(url, timeout=12).json()

        # 1. Official Team Injury Designations (Position-Weighted)
        for team_block in data.get("injuries", []):
            t_name = team_block.get("team", {}).get("displayName", "")
            t_abbr = resolve_team_abbr(t_name) or team_block.get("team", {}).get("abbreviation")
            if t_abbr not in result:
                continue

            for inj in team_block.get("injuries", []):
                status = inj.get("status", "")
                mult = STATUS_MULTIPLIERS.get(status, 0.0)
                if mult == 0.0:
                    continue

                athlete = inj.get("athlete", {})
                player_name = athlete.get("displayName", "Player")
                pos = athlete.get("position", {}).get("abbreviation", "ATH")
                detail = inj.get("type", {}).get("description", "Injury")

                weight = POSITION_IMPACT_WEIGHTS.get(pos, 0.006)
                impact = weight * mult
                result[t_abbr]["delta"] += impact

                result[t_abbr]["items"].append((
                    abs(impact),
                    f"{player_name} ({pos}) — {status} ({detail})"
                ))

        # 2. Matchup-Specific Wire Headlines
        impact_words = ("injury", "injured", "out", "questionable", "doubtful", "start", "backup", "weather", "activated", "return", "concussion")
        for art in data.get("news", {}).get("articles", [])[:6]:
            headline = art.get("headline", "")
            if any(w in headline.lower() for w in impact_words):
                for abbr in (home_abbr, away_abbr):
                    mascot = NFL_TEAMS[abbr]["name"].split()[-1].lower()
                    if mascot in headline.lower():
                        result[abbr]["items"].append((0.005, f"Wire: {headline}"))

        for abbr in (home_abbr, away_abbr):
            sorted_notes = [text for _, text in sorted(result[abbr]["items"], key=lambda x: x[0], reverse=True)]
            result[abbr]["items"] = sorted_notes[:4]
            result[abbr]["delta"] = max(-0.085, min(0.085, result[abbr]["delta"]))

    except Exception as e:
        print(f"Matchup summary fetch notice for game {game_id}: {e}")

    return result


def parse_record(rec_str):
    try:
        parts = [int(x) for x in rec_str.split("-")]
        games = sum(parts)
        wins = parts[0] + (0.5 * parts[2] if len(parts) > 2 else 0)
        return wins / games if games > 0 else 0.5
    except Exception:
        return 0.5


def grade_completed_games(ledger):
    """Grades any ungraded pre-game picks in ledger.json against ESPN final scores."""
    picks = ledger.get("picks", {})
    checked_weeks = set((p["season"], p["season_type"], p["week"]) for p in picks.values() if not p.get("graded"))

    for season, stype, wk in checked_weeks:
        url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates={season}&seasontype={stype}&week={wk}"
        try:
            for ev in requests.get(url, timeout=12).json().get("events", []):
                gid = str(ev.get("id"))
                if gid not in picks or picks[gid].get("graded"):
                    continue
                comp = ev["competitions"][0]
                if comp["status"]["type"].get("completed"):
                    home = next(c for c in comp["competitors"] if c["homeAway"] == "home")
                    away = next(c for c in comp["competitors"] if c["homeAway"] == "away")
                    h_score, a_score = int(home.get("score", 0)), int(away.get("score", 0))
                    h_abbr = resolve_team_abbr(home["team"]["displayName"]) or home["team"]["abbreviation"]
                    a_abbr = resolve_team_abbr(away["team"]["displayName"]) or away["team"]["abbreviation"]

                    actual_winner = "TIE" if h_score == a_score else (h_abbr if h_score > a_score else a_abbr)
                    picks[gid]["graded"] = True
                    picks[gid]["actual_winner"] = actual_winner
                    picks[gid]["final_score"] = f"{a_abbr} {a_score} - {h_abbr} {h_score}"
                    picks[gid]["correct"] = (picks[gid]["predicted_winner"] == actual_winner) if actual_winner != "TIE" else None
        except Exception as e:
            print(f"Grading check error for week {wk}: {e}")

    graded_non_ties = [p for p in picks.values() if p.get("graded") and p.get("correct") is not None]
    correct_count = sum(1 for p in graded_non_ties if p["correct"])
    total_count = len(graded_non_ties)
    ledger["summary"] = {
        "launch_date_est": ledger.get("summary", {}).get("launch_date_est", NOW_EST.strftime("%Y-%m-%d")),
        "correct_predictions": correct_count,
        "total_graded": total_count,
        "accuracy_pct": round((correct_count / total_count) * 100, 2) if total_count > 0 else 0.0,
        "last_graded_est": NOW_EST.strftime("%Y-%m-%d %I:%M %p %Z")
    }
    return ledger


def fetch_active_scoreboard(existing_state):
    """
    Tuesday Morning EST Rollover Logic:
    - Monday (weekday 0): Keep the active week on screen so Sunday results & MNF stay visible.
    - Tuesday+ (weekday >= 1): Roll over to the upcoming NFL week immediately.
      Because ESPN's default /scoreboard endpoint waits until Wednesday ~3 AM EST to flip,
      if it returns a 100% completed slate on Tuesday, we explicitly request (api_week + 1).
    """
    base_resp = requests.get(
        "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard",
        timeout=15
    ).json()
    api_week = base_resp.get("week", {}).get("number", 1)
    api_stype = base_resp.get("season", {}).get("type", 2)
    api_year = base_resp.get("season", {}).get("year", NOW_EST.year)

    weekday_est = NOW_EST.weekday()  # Mon=0, Tue=1, Wed=2, Thu=3, Fri=4, Sat=5, Sun=6
    prev_week = existing_state.get("week")
    prev_stype = existing_state.get("season_type")

    # On Mondays Only: Hold current week if the external API ever flips early
    if weekday_est == 0 and prev_week and (prev_week != api_week):
        locked_url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates={api_year}&seasontype={prev_stype}&week={prev_week}"
        return requests.get(locked_url, timeout=15).json()

    # On Tuesday Morning+: Force advance to next week if ESPN default slate is already 100% completed
    events = base_resp.get("events", [])
    all_completed = len(events) > 0 and all(
        ev.get("competitions", [{}])[0].get("status", {}).get("type", {}).get("completed", False)
        for ev in events
    )

    if weekday_est >= 1 and all_completed:
        next_week = api_week + 1
        next_stype = api_stype

        # Handle Regular Season (18 weeks) -> Postseason (seasontype 3, week 1) transition
        if api_stype == 2 and next_week > 18:
            next_stype = 3
            next_week = 1

        next_url = f"https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard?dates={api_year}&seasontype={next_stype}&week={next_week}"
        next_resp = requests.get(next_url, timeout=15).json()
        if next_resp.get("events"):
            print(f"Tuesday+ Rollover Triggered: Advancing from completed Week {api_week} to upcoming Week {next_week}.")
            return next_resp

    return base_resp


def run_pipeline():
    existing_state = load_json(CURRENT_WEEK_FILE, {})
    existing_games_by_id = {g["game_id"]: g for g in existing_state.get("games", [])}

    ledger = load_json(LEDGER_FILE, {
        "summary": {
            "launch_date_est": NOW_EST.strftime("%Y-%m-%d"),
            "correct_predictions": 0,
            "total_graded": 0,
            "accuracy_pct": 0.0,
            "last_graded_est": NOW_EST.strftime("%Y-%m-%d %I:%M %p %Z")
        },
        "picks": {}
    })

    scoreboard = fetch_active_scoreboard(existing_state)
    odds_map = fetch_odds_map()

    season_year = scoreboard.get("season", {}).get("year", NOW_EST.year)
    season_type = scoreboard.get("season", {}).get("type", 2)
    week_num = scoreboard.get("week", {}).get("number", 1)

    games_output = []
    for ev in scoreboard.get("events", []):
        gid = str(ev["id"])
        comp = ev["competitions"][0]
        kickoff_iso = comp.get("date")
        dt_est = datetime.datetime.fromisoformat(kickoff_iso.replace("Z", "+00:00")).astimezone(EST)

        status_obj = comp.get("status", {}).get("type", {})
        is_completed = status_obj.get("completed", False)
        is_in_progress = status_obj.get("state") == "in"
        has_kicked_off = (NOW_EST >= dt_est) or is_in_progress or is_completed

        home_c = next(c for c in comp["competitors"] if c["homeAway"] == "home")
        away_c = next(c for c in comp["competitors"] if c["homeAway"] == "away")
        h_abbr = resolve_team_abbr(home_c["team"]["displayName"]) or home_c["team"]["abbreviation"]
        a_abbr = resolve_team_abbr(away_c["team"]["displayName"]) or away_c["team"]["abbreviation"]
        if h_abbr not in NFL_TEAMS or a_abbr not in NFL_TEAMS:
            continue

        h_meta, a_meta = NFL_TEAMS[h_abbr], NFL_TEAMS[a_abbr]
        h_rec = home_c.get("records", [{}])[0].get("summary", "0-0")
        a_rec = away_c.get("records", [{}])[0].get("summary", "0-0")

        # STRICT PRE-GAME LOCK: Once a game kicks off, NEVER recalculate its pre-game odds, weather, or win %
        if has_kicked_off and gid in existing_games_by_id:
            frozen_card = existing_games_by_id[gid]
            frozen_card["is_completed"] = is_completed
            frozen_card["is_live"] = is_in_progress
            frozen_card["status"] = "FINAL (PRE-GAME LOCKED)" if is_completed else "LOCKED AT KICKOFF"
            frozen_card["home"]["score"] = int(home_c.get("score", 0))
            frozen_card["away"]["score"] = int(away_c.get("score", 0))
            frozen_card["home"]["record"] = h_rec
            frozen_card["away"]["record"] = a_rec
            games_output.append(frozen_card)
            continue

        # 1. Pre-Game Elo & EPA Calculations
        h_dyn_elo = h_meta["base_elo"] + (parse_record(h_rec) - 0.5) * 160 + 42
        a_dyn_elo = a_meta["base_elo"] + (parse_record(a_rec) - 0.5) * 160
        elo_home_prob = 1.0 / (1.0 + 10 ** ((a_dyn_elo - h_dyn_elo) / 400.0))

        epa_diff = (h_meta["off_epa"] - h_meta["def_epa"]) - (a_meta["off_epa"] - a_meta["def_epa"])
        epa_home_prob = 1.0 / (1.0 + math.exp(-epa_diff * 5.2))

        # 2. Pre-Game Sportsbook Odds (The Odds API v4 -> ESPN Embedded Line -> Elo Fallback)
        match_key = f"{a_abbr}@{h_abbr}"
        odds_info = odds_map.get(match_key, {})
        espn_odds = comp.get("odds", [{}])[0] if comp.get("odds") else {}

        spread = odds_info.get("home_spread")
        if spread is None and espn_odds.get("details"):
            try:
                parts = espn_odds["details"].split()
                val = float(parts[-1])
                spread = val if resolve_team_abbr(parts[0]) == h_abbr else -val
            except Exception:
                spread = None
        if spread is None:
            spread = round(-(h_dyn_elo - a_dyn_elo) / 25.0, 1)

        over_under = odds_info.get("over_under") or espn_odds.get("overUnder") or 44.5
        market_home_prob = odds_info.get("market_home_prob")
        if market_home_prob is None:
            market_home_prob = 1.0 / (1.0 + math.exp(spread * 0.145))

        home_ml = odds_info.get("home_ml") or prob_to_american(min(0.96, market_home_prob * 1.022))
        away_ml = odds_info.get("away_ml") or prob_to_american(min(0.96, (1.0 - market_home_prob) * 1.022))

        # 3. Pre-Game Stadium Weather & Injury/News Wire
        weather = fetch_stadium_weather(h_abbr, kickoff_iso)
        impact_data = fetch_matchup_impact(gid, h_abbr, a_abbr)
        h_headlines, h_news_delta = impact_data[h_abbr]["items"], impact_data[h_abbr]["delta"]
        a_headlines, a_news_delta = impact_data[a_abbr]["items"], impact_data[a_abbr]["delta"]
        weather_home_shift = weather["impact_score"] * (0.4 if h_meta["def_epa"] < a_meta["def_epa"] else -0.4)

        # 4. Master Pre-Game Ensemble Probability
        raw_ensemble_home = (
            0.42 * market_home_prob +
            0.33 * epa_home_prob +
            0.25 * elo_home_prob +
            (h_news_delta - a_news_delta) +
            weather_home_shift
        )
        final_home_prob = round(max(0.05, min(0.95, raw_ensemble_home)), 4)
        final_away_prob = round(1.0 - final_home_prob, 4)

        predicted_winner = h_abbr if final_home_prob >= 0.5 else a_abbr
        confidence = round(max(final_home_prob, final_away_prob) * 100, 1)
        proj_margin = round((final_home_prob - 0.5) * 28.5, 1)

        # Record/Update Pre-Game Pick in Ledger ONLY Prior to Kickoff
        if not has_kicked_off:
            ledger["picks"][gid] = {
                "game_id": gid,
                "season": season_year,
                "season_type": season_type,
                "week": week_num,
                "matchup": f"{a_abbr} @ {h_abbr}",
                "predicted_winner": predicted_winner,
                "win_prob_pct": confidence,
                "locked_at_est": NOW_EST.strftime("%Y-%m-%d %I:%M %p %Z"),
                "graded": False,
                "correct": None
            }
        elif gid in ledger["picks"]:
            predicted_winner = ledger["picks"][gid]["predicted_winner"]
            confidence = ledger["picks"][gid]["win_prob_pct"]

        locked_ts = ledger["picks"].get(gid, {}).get("locked_at_est", NOW_EST.strftime("%Y-%m-%d %I:%M %p %Z"))
        status_label = "FINAL (PRE-GAME LOCKED)" if is_completed else ("LOCKED AT KICKOFF" if has_kicked_off else "PRE-GAME PROJECTION")

        games_output.append({
            "game_id": gid,
            "kickoff_est": dt_est.strftime("%a, %b %d • %I:%M %p EST"),
            "locked_at_est": locked_ts,
            "venue": comp.get("venue", {}).get("fullName", "NFL Stadium"),
            "status": status_label,
            "is_completed": is_completed,
            "is_live": is_in_progress,
            "home": {
                "abbr": h_abbr,
                "name": h_meta["name"],
                "record": h_rec,
                "score": int(home_c.get("score", 0)),
                "logo": home_c["team"].get("logo", f"https://a.espncdn.com/i/teamlogos/nfl/500/{h_abbr.lower()}.png"),
                "primary_color": h_meta["primary"],
                "secondary_color": h_meta["secondary"],
                "elo": round(h_dyn_elo),
                "off_epa": h_meta["off_epa"],
                "def_epa": h_meta["def_epa"],
                "win_prob": round(final_home_prob * 100, 1),
                "news": h_headlines
            },
            "away": {
                "abbr": a_abbr,
                "name": a_meta["name"],
                "record": a_rec,
                "score": int(away_c.get("score", 0)),
                "logo": away_c["team"].get("logo", f"https://a.espncdn.com/i/teamlogos/nfl/500/{a_abbr.lower()}.png"),
                "primary_color": a_meta["primary"],
                "secondary_color": a_meta["secondary"],
                "elo": round(a_dyn_elo),
                "off_epa": a_meta["off_epa"],
                "def_epa": a_meta["def_epa"],
                "win_prob": round(final_away_prob * 100, 1),
                "news": a_headlines
            },
            "betting": {
                "home_spread": spread,
                "over_under": over_under,
                "home_ml": home_ml,
                "away_ml": away_ml,
                "books_sampled": odds_info.get("books_sampled", 0),
                "vig_free_home_pct": round(market_home_prob * 100, 1),
                "model_edge_pct": round((final_home_prob - market_home_prob) * 100, 1)
            },
            "weather": weather,
            "prediction": {
                "winner": predicted_winner,
                "winner_name": h_meta["name"] if predicted_winner == h_abbr else a_meta["name"],
                "winner_color": h_meta["primary"] if predicted_winner == h_abbr else a_meta["primary"],
                "confidence_pct": confidence,
                "projected_home_margin": proj_margin
            }
        })

    ledger = grade_completed_games(ledger)
    save_json(LEDGER_FILE, ledger)

    save_json(CURRENT_WEEK_FILE, {
        "season": season_year,
        "season_type": season_type,
        "week": week_num,
        "updated_at_est": NOW_EST.strftime("%A, %b %d, %Y at %I:%M %p %Z"),
        "schedule_cadence": "Pre-Game Only (Locks at Kickoff) • Rollover Tue 8:30AM EST",
        "games": games_output
    })
    print(f"Pipeline complete: {season_year} NFL Week {week_num} ({len(games_output)} matchups).")


if __name__ == "__main__":
    run_pipeline()
