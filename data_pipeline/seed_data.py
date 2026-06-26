"""
IPL Intelligence Hub - Data Seeder
Generates comprehensive synthetic IPL data (2008-2025) for testing and development.
Run: python -m data_pipeline.seed_data
"""
import asyncio
import random
from datetime import datetime, timedelta
from motor.motor_asyncio import AsyncIOMotorClient

MONGODB_URL = "mongodb://localhost:27017/ipl_nexus"

TEAMS_BY_ERA = {
    (2008, 2025): ["Chennai Super Kings", "Mumbai Indians", "Royal Challengers Bangalore",
                    "Kolkata Knight Riders", "Delhi Capitals", "Rajasthan Royals", "Punjab Kings",
                    "Sunrisers Hyderabad"],
    (2022, 2025): ["Gujarat Titans", "Lucknow Super Giants"],
}

VENUES = [
    ("Wankhede Stadium", "Mumbai"), ("M Chinnaswamy Stadium", "Bangalore"),
    ("MA Chidambaram Stadium", "Chennai"), ("Eden Gardens", "Kolkata"),
    ("Arun Jaitley Stadium", "Delhi"), ("Rajiv Gandhi Intl Stadium", "Hyderabad"),
    ("Sawai Mansingh Stadium", "Jaipur"), ("IS Bindra Stadium", "Mohali"),
    ("Narendra Modi Stadium", "Ahmedabad"), ("BRSABV Ekana Stadium", "Lucknow"),
]

BATSMEN = [
    "V Kohli", "S Dhawan", "RG Sharma", "DA Warner", "KL Rahul", "F du Plessis",
    "SA Yadav", "RV Patel", "AB de Villiers", "SK Raina", "MS Dhoni", "S Watson",
    "CH Gayle", "AM Rahane", "KD Karthik", "RR Pant", "JC Buttler", "Q de Kock",
    "PP Shaw", "Shubman Gill", "Devon Conway", "Ruturaj Gaikwad", "Abhishek Sharma",
    "Yashasvi Jaiswal", "T Head", "HH Pandya", "RA Jadeja", "GJ Maxwell",
    "N Rana", "Sanju Samson", "Ishan Kishan", "R Tewatia",
]

BOWLERS = [
    "JJ Bumrah", "B Kumar", "YS Chahal", "R Ashwin", "DJ Bravo", "SP Narine",
    "RA Jadeja", "HH Pandya", "K Rabada", "T Boult", "MA Starc", "JR Hazlewood",
    "Rashid Khan", "Kuldeep Yadav", "M Shami", "A Mishra", "PP Chawla",
    "Arshdeep Singh", "Mohd Siraj", "Mohd Shami", "Umran Malik", "T Natarajan",
    "Avesh Khan", "Harshal Patel", "Shardul Thakur", "D Chahar",
]

ALL_PLAYERS = list(set(BATSMEN + BOWLERS))
WICKET_TYPES = ["bowled", "caught", "lbw", "run out", "stumped", "caught and bowled", "hit wicket"]


def get_teams_for_season(season: int) -> list:
    teams = []
    for era, team_list in TEAMS_BY_ERA.items():
        if era[0] <= season <= era[1]:
            teams.extend(team_list)
    return list(set(teams))


def generate_delivery(match_id, inning, over, ball, batting_team, bowling_team):
    striker = random.choice(BATSMEN)
    non_striker = random.choice([b for b in BATSMEN if b != striker])
    bowler = random.choice(BOWLERS)
    runs = random.choices([0, 1, 2, 3, 4, 6], weights=[35, 30, 12, 3, 12, 8])[0]
    extras = 0
    wides = noballs = byes = legbyes = 0
    if random.random() < 0.05:
        wides = 1
        extras = 1
    elif random.random() < 0.02:
        noballs = 1
        extras = 1
    wicket_type = None
    player_dismissed = None
    fielder = None
    if random.random() < 0.055 and runs == 0:
        wicket_type = random.choice(WICKET_TYPES)
        player_dismissed = striker
        if wicket_type in ["caught", "run out", "stumped"]:
            fielder = random.choice([p for p in ALL_PLAYERS if p != bowler and p != striker])
    return {
        "match_id": match_id, "inning": inning, "over": over, "ball": ball,
        "batting_team": batting_team, "bowling_team": bowling_team,
        "striker": striker, "non_striker": non_striker, "bowler": bowler,
        "runs_off_bat": runs, "extras": extras, "wides": wides, "noballs": noballs,
        "byes": byes, "legbyes": legbyes, "penalty": 0,
        "wicket_type": wicket_type, "player_dismissed": player_dismissed,
        "fielder": fielder,
    }


async def seed():
    client = AsyncIOMotorClient(MONGODB_URL)
    db = client["ipl_nexus"]

    # Clear existing
    await db.matches.drop()
    await db.deliveries.drop()
    print("Cleared existing data")

    match_id = 1
    all_matches = []
    all_deliveries = []

    for season in range(2008, 2026):
        teams = get_teams_for_season(season)
        num_matches = random.randint(56, 74)
        start_date = datetime(season, 3, 20)

        print(f"Generating Season {season} ({num_matches} matches, {len(teams)} teams)...")

        for m in range(num_matches):
            team1, team2 = random.sample(teams, 2)
            venue, city = random.choice(VENUES)
            toss_winner = random.choice([team1, team2])
            toss_decision = random.choice(["bat", "field"])
            match_date = start_date + timedelta(days=m)

            # Generate deliveries for both innings
            match_deliveries = []
            scores = {1: 0, 2: 0}
            wickets = {1: 0, 2: 0}

            for inning in [1, 2]:
                bat_team = team1 if (inning == 1 and toss_decision == "bat") or (inning == 2 and toss_decision == "field") else team2
                bowl_team = team2 if bat_team == team1 else team1

                for over in range(20):
                    for ball in range(1, 7):
                        if wickets[inning] >= 10:
                            break
                        d = generate_delivery(match_id, inning, over, ball, bat_team, bowl_team)
                        scores[inning] += d["runs_off_bat"] + d["extras"]
                        if d["wicket_type"]:
                            wickets[inning] += 1
                        match_deliveries.append(d)

                    if wickets[inning] >= 10:
                        break

                # 2nd innings: check if target chased
                if inning == 2 and scores[2] > scores[1]:
                    break

            # Determine winner
            bat_first_team = team1 if toss_decision == "bat" and toss_winner == team1 or toss_decision == "field" and toss_winner == team2 else team2
            bowl_first_team = team2 if bat_first_team == team1 else team1

            if scores[1] > scores[2]:
                winner = bat_first_team
                result = "runs"
                result_margin = scores[1] - scores[2]
            elif scores[2] > scores[1]:
                winner = bowl_first_team
                result = "wickets"
                result_margin = 10 - wickets[2]
            else:
                winner = random.choice([team1, team2])
                result = "tie"
                result_margin = 0

            pom = random.choice(ALL_PLAYERS)

            match_doc = {
                "match_id": match_id, "season": season,
                "date": match_date.strftime("%Y-%m-%d"),
                "city": city, "venue": venue,
                "team1": team1, "team2": team2,
                "toss_winner": toss_winner, "toss_decision": toss_decision,
                "winner": winner, "result": result,
                "result_margin": result_margin,
                "player_of_match": pom,
                "umpire1": random.choice(["HD Bird", "S Ravi", "CB Gaffaney", "AK Chaudhary"]),
                "umpire2": random.choice(["N Menon", "KN Ananthapadmanabhan", "VK Sharma"]),
                "dl_applied": False,
            }

            all_matches.append(match_doc)
            all_deliveries.extend(match_deliveries)
            match_id += 1

    # Bulk insert
    print(f"Inserting {len(all_matches)} matches...")
    if all_matches:
        await db.matches.insert_many(all_matches)
    print(f"Inserting {len(all_deliveries)} deliveries...")
    if all_deliveries:
        # Insert in batches of 10000
        batch_size = 10000
        for i in range(0, len(all_deliveries), batch_size):
            batch = all_deliveries[i:i + batch_size]
            await db.deliveries.insert_many(batch)
            print(f"   Batch {i // batch_size + 1}/{(len(all_deliveries) // batch_size) + 1} inserted")

    # Create indexes
    await db.matches.create_index("match_id", unique=True)
    await db.matches.create_index("season")
    await db.matches.create_index("venue")
    await db.matches.create_index("winner")
    await db.deliveries.create_index([("match_id", 1), ("inning", 1), ("over", 1), ("ball", 1)])
    await db.deliveries.create_index("striker")
    await db.deliveries.create_index("bowler")
    await db.deliveries.create_index("batting_team")

    print(f"Seeding complete! {len(all_matches)} matches, {len(all_deliveries)} deliveries")
    client.close()


if __name__ == "__main__":
    asyncio.run(seed())
