import pandas as pd
import random
from datetime import datetime, timedelta

def create_ipl_sample_data():
    """Create sample IPL data for 2023, 2024, and 2025 seasons."""
    
    # Teams
    teams = {
        'RCB': 'Royal Challengers Bangalore',
        'CSK': 'Chennai Super Kings',
        'KKR': 'Kolkata Knight Riders',
        'MI': 'Mumbai Indians',
        'DC': 'Delhi Capitals',
        'RR': 'Rajasthan Royals',
        'SRH': 'Sunrisers Hyderabad',
        'PBKS': 'Punjab Kings'
    }
    
    # Venues
    venues = {
        'Royal Challengers Bangalore': 'M.Chinnaswamy Stadium',
        'Chennai Super Kings': 'MA Chidambaram Stadium',
        'Kolkata Knight Riders': 'Eden Gardens',
        'Mumbai Indians': 'Wankhede Stadium',
        'Delhi Capitals': 'Arun Jaitley Stadium',
        'Rajasthan Royals': 'Sawai Mansingh Stadium',
        'Sunrisers Hyderabad': 'Rajiv Gandhi International Stadium',
        'Punjab Kings': 'Punjab Cricket Association IS Bindra Stadium'
    }
    
    # Championship winners
    champions = {
        2023: 'Chennai Super Kings',
        2024: 'Kolkata Knight Riders',
        2025: 'Royal Challengers Bangalore'
    }
    
    matches = []
    match_id = 2000000
    
    for season in [2023, 2024, 2025]:
        champion = champions[season]
        start_date = datetime(season, 3, 25)
        
        # Generate league matches (each team plays others twice)
        match_count = 0
        for i, team1 in enumerate(list(teams.values())):
            for team2 in list(teams.values())[i+1:]:
                # Home and away matches
                for round_num in range(2):
                    match_count += 1
                    match_date = start_date + timedelta(days=match_count)
                    
                    # Determine venue
                    if round_num == 0:
                        venue = venues[team1]
                        home_team = team1
                    else:
                        venue = venues[team2]
                        home_team = team2
                    
                    # Toss
                    toss_winner = random.choice([team1, team2])
                    toss_decision = random.choice(['bat', 'field'])
                    
                    # Determine winner with bias towards champion
                    if champion in [team1, team2]:
                        # Champion has 70% win rate
                        if random.random() < 0.70:
                            winner = champion
                        else:
                            winner = team2 if team1 == champion else team1
                    else:
                        # Home team has slight advantage
                        if random.random() < 0.55:
                            winner = home_team
                        else:
                            winner = team2 if team1 == home_team else team1
                    
                    matches.append({
                        'match_id': match_id,
                        'season': season,
                        'date': match_date.strftime('%Y-%m-%d'),
                        'team1': team1,
                        'team2': team2,
                        'toss_winner': toss_winner,
                        'toss_decision': toss_decision,
                        'winner': winner,
                        'result': 'normal',
                        'venue': venue
                    })
                    match_id += 1
        
        # Add playoff matches
        playoffs = [
            ('Qualifier 1', [champion, random.choice([t for t in teams.values() if t != champion])]),
            ('Eliminator', [random.choice([t for t in teams.values() if t != champion]), 
                           random.choice([t for t in teams.values() if t != champion])]),
            ('Qualifier 2', [champion, random.choice([t for t in teams.values() if t != champion])]),
            ('Final', [champion, random.choice([t for t in teams.values() if t != champion])])
        ]
        
        for playoff_name, playoff_teams in playoffs:
            match_count += 1
            match_date = start_date + timedelta(days=match_count)
            team1, team2 = playoff_teams[0], playoff_teams[1]
            
            # Champion wins all playoff matches
            winner = champion if champion in playoff_teams else random.choice(playoff_teams)
            
            matches.append({
                'match_id': match_id,
                'season': season,
                'date': match_date.strftime('%Y-%m-%d'),
                'team1': team1,
                'team2': team2,
                'toss_winner': random.choice(playoff_teams),
                'toss_decision': random.choice(['bat', 'field']),
                'winner': winner,
                'result': 'normal',
                'venue': venues[team1]
            })
            match_id += 1
    
    # Create matches DataFrame
    matches_df = pd.DataFrame(matches)
    matches_df.to_csv('data/ipl_matches.csv', index=False)
    print(f"Created {len(matches_df)} matches")
    
    # Create player statistics
    players = {
        'Royal Challengers Bangalore': ['V Kohli', 'F du Plessis', 'GJ Maxwell', 'DM Willey', 'Mohammed Siraj', 'R Patidar', 'Cameron Green'],
        'Chennai Super Kings': ['MS Dhoni', 'R Gaikwad', 'RA Jadeja', 'Shivam Dube', 'M Ali', 'DR Mitchell', 'TU Deshpande'],
        'Kolkata Knight Riders': ['SP Narine', 'SS Iyer', 'Rinku Singh', 'AD Russell', 'V Iyer', 'Mitchell Starc', 'H Rana'],
        'Mumbai Indians': ['RG Sharma', 'Ishan Kishan', 'SA Yadav', 'HH Pandya', 'JJ Bumrah', 'TS Mills', 'TG Southee'],
        'Delhi Capitals': ['RR Pant', 'DA Warner', 'AP Shaw', 'A Nortje', 'K Rabada', 'AM Rahane', 'MK Pandey'],
        'Rajasthan Royals': ['SV Samson', 'JC Buttler', 'YS Jaiswal', 'R Ashwin', 'TA Boult', 'SO Hetmyer', 'YS Chahal'],
        'Sunrisers Hyderabad': ['KL Rahul', 'TM Head', 'Abhishek Sharma', 'HH Klaasen', 'Washington Sundar', 'NM Coulter-Nile', 'B Kumar'],
        'Punjab Kings': ['S Dhawan', 'JM Bairstow', 'Liam Livingstone', 'S Curran', 'KH Pandya', 'Harpreet Brar', 'Arshdeep Singh']
    }
    
    player_stats = []
    
    for season in [2023, 2024, 2025]:
        champion = champions[season]
        
        for team, team_players in players.items():
            for player in team_players:
                # Champions have better stats
                if team == champion:
                    runs_range = (400, 800)
                    wickets_range = (15, 30)
                    sr_range = (130, 180)
                    economy_range = (6.5, 8.5)
                else:
                    runs_range = (200, 500)
                    wickets_range = (8, 20)
                    sr_range = (115, 150)
                    economy_range = (7.5, 9.5)
                
                batting_runs = random.randint(*runs_range)
                batting_balls = int(batting_runs / random.uniform(1.2, 1.7))
                strike_rate = round((batting_runs / batting_balls * 100) if batting_balls > 0 else 0, 2)
                
                # Some players are bowlers
                is_bowler = random.random() > 0.5
                if is_bowler:
                    bowling_wickets = random.randint(*wickets_range)
                    bowling_runs = bowling_wickets * random.randint(18, 30)
                    economy = round(random.uniform(*economy_range), 2)
                else:
                    bowling_wickets = 0
                    bowling_runs = 0
                    economy = 0.0
                
                player_stats.append({
                    'player': player,
                    'team': team,
                    'season': season,
                    'batting_runs': batting_runs,
                    'batting_balls': batting_balls,
                    'strike_rate': strike_rate,
                    'bowling_wickets': bowling_wickets,
                    'bowling_runs': bowling_runs,
                    'economy': economy
                })
    
    # Create player stats DataFrame
    stats_df = pd.DataFrame(player_stats)
    stats_df.to_csv('data/ipl_player_stats.csv', index=False)
    print(f"Created stats for {len(stats_df)} player-season combinations")
    
    print("\n2023 Champion: Chennai Super Kings")
    print("2024 Champion: Kolkata Knight Riders")
    print("2025 Champion: Royal Challengers Bangalore")

if __name__ == '__main__':
    create_ipl_sample_data()
