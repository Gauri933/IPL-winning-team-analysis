import pandas as pd
import numpy as np
from typing import Dict, List, Tuple

class IPLDataProcessor:
    def __init__(self, matches_file: str, player_stats_file: str):
        """Initialize the IPL data processor with match and player statistics."""
        self.matches_df = pd.read_csv(matches_file)
        self.player_stats_df = pd.read_csv(player_stats_file)
        
        # Team name mappings
        self.teams = {
            'RCB': 'Royal Challengers Bangalore',
            'CSK': 'Chennai Super Kings',
            'KKR': 'Kolkata Knight Riders'
        }
        
        # Team colors for visualization
        self.team_colors = {
            'Royal Challengers Bangalore': '#EC1C24',
            'Chennai Super Kings': '#FDB913',
            'Kolkata Knight Riders': '#3A225D'
        }
    
    def get_team_matches(self, team_name: str, seasons: List[int] = None) -> pd.DataFrame:
        """Get all matches for a specific team, optionally filtered by seasons."""
        team_matches = self.matches_df[
            (self.matches_df['team1'] == team_name) | 
            (self.matches_df['team2'] == team_name)
        ].copy()
        
        if seasons:
            team_matches = team_matches[team_matches['season'].isin(seasons)]
        
        return team_matches
    
    def calculate_winning_percentage(self, team_name: str, seasons: List[int]) -> Dict:
        """Calculate winning percentage for a team across specified seasons."""
        results = {}
        
        for season in seasons:
            season_matches = self.get_team_matches(team_name, [season])
            total_matches = len(season_matches)
            
            if total_matches == 0:
                results[season] = {
                    'total_matches': 0,
                    'wins': 0,
                    'losses': 0,
                    'win_percentage': 0
                }
                continue
            
            wins = len(season_matches[season_matches['winner'] == team_name])
            losses = total_matches - wins
            win_percentage = (wins / total_matches) * 100 if total_matches > 0 else 0
            
            results[season] = {
                'total_matches': total_matches,
                'wins': wins,
                'losses': losses,
                'win_percentage': round(win_percentage, 2)
            }
        
        return results
    
    def analyze_toss_impact(self, team_name: str, seasons: List[int]) -> Dict:
        """Analyze the impact of winning the toss on match outcomes."""
        results = {}
        
        for season in seasons:
            season_matches = self.get_team_matches(team_name, [season])
            
            if len(season_matches) == 0:
                results[season] = {
                    'toss_won': 0,
                    'toss_won_and_match_won': 0,
                    'toss_lost': 0,
                    'toss_lost_and_match_won': 0,
                    'win_rate_with_toss': 0,
                    'win_rate_without_toss': 0
                }
                continue
            
            # Matches where team won the toss
            toss_won = season_matches[season_matches['toss_winner'] == team_name]
            toss_won_count = len(toss_won)
            toss_won_and_match_won = len(toss_won[toss_won['winner'] == team_name])
            
            # Matches where team lost the toss
            toss_lost = season_matches[season_matches['toss_winner'] != team_name]
            toss_lost_count = len(toss_lost)
            toss_lost_and_match_won = len(toss_lost[toss_lost['winner'] == team_name])
            
            win_rate_with_toss = (toss_won_and_match_won / toss_won_count * 100) if toss_won_count > 0 else 0
            win_rate_without_toss = (toss_lost_and_match_won / toss_lost_count * 100) if toss_lost_count > 0 else 0
            
            results[season] = {
                'toss_won': toss_won_count,
                'toss_won_and_match_won': toss_won_and_match_won,
                'toss_lost': toss_lost_count,
                'toss_lost_and_match_won': toss_lost_and_match_won,
                'win_rate_with_toss': round(win_rate_with_toss, 2),
                'win_rate_without_toss': round(win_rate_without_toss, 2)
            }
        
        return results
    
    def analyze_home_vs_away(self, team_name: str, seasons: List[int]) -> Dict:
        """Analyze team performance in home vs away matches."""
        results = {}
        
        # Define home venues for each team
        home_venues = {
            'Royal Challengers Bangalore': ['M.Chinnaswamy Stadium', 'M Chinnaswamy Stadium'],
            'Chennai Super Kings': ['MA Chidambaram Stadium', 'M.A. Chidambaram Stadium', 'Maharashtra Cricket Association Stadium'],
            'Kolkata Knight Riders': ['Eden Gardens']
        }
        
        team_home_venues = home_venues.get(team_name, [])
        
        for season in seasons:
            season_matches = self.get_team_matches(team_name, [season])
            
            if len(season_matches) == 0:
                results[season] = {
                    'home_matches': 0,
                    'home_wins': 0,
                    'home_win_rate': 0,
                    'away_matches': 0,
                    'away_wins': 0,
                    'away_win_rate': 0
                }
                continue
            
            # Home matches
            home_matches = season_matches[season_matches['venue'].isin(team_home_venues)]
            home_count = len(home_matches)
            home_wins = len(home_matches[home_matches['winner'] == team_name])
            home_win_rate = (home_wins / home_count * 100) if home_count > 0 else 0
            
            # Away matches
            away_matches = season_matches[~season_matches['venue'].isin(team_home_venues)]
            away_count = len(away_matches)
            away_wins = len(away_matches[away_matches['winner'] == team_name])
            away_win_rate = (away_wins / away_count * 100) if away_count > 0 else 0
            
            results[season] = {
                'home_matches': home_count,
                'home_wins': home_wins,
                'home_win_rate': round(home_win_rate, 2),
                'away_matches': away_count,
                'away_wins': away_wins,
                'away_win_rate': round(away_win_rate, 2)
            }
        
        return results
    
    def get_head_to_head(self, team1: str, team2: str, seasons: List[int]) -> Dict:
        """Get head-to-head comparison between two teams."""
        results = {
            'team1': team1,
            'team2': team2,
            'overall': {
                'team1_wins': 0,
                'team2_wins': 0,
                'total_matches': 0
            },
            'by_season': {}
        }
        
        for season in seasons:
            # Get matches where both teams played against each other
            season_matches = self.matches_df[
                (self.matches_df['season'] == season) &
                (((self.matches_df['team1'] == team1) & (self.matches_df['team2'] == team2)) |
                 ((self.matches_df['team1'] == team2) & (self.matches_df['team2'] == team1)))
            ]
            
            if len(season_matches) == 0:
                results['by_season'][season] = {
                    'team1_wins': 0,
                    'team2_wins': 0,
                    'total_matches': 0
                }
                continue
            
            team1_wins = len(season_matches[season_matches['winner'] == team1])
            team2_wins = len(season_matches[season_matches['winner'] == team2])
            total_matches = len(season_matches)
            
            results['by_season'][season] = {
                'team1_wins': team1_wins,
                'team2_wins': team2_wins,
                'total_matches': total_matches
            }
            
            # Add to overall totals
            results['overall']['team1_wins'] += team1_wins
            results['overall']['team2_wins'] += team2_wins
            results['overall']['total_matches'] += total_matches
        
        return results
    
    def get_batting_economy(self, team_name: str, seasons: List[int]) -> Dict:
        """Calculate average batting economy (strike rate, runs) for a team."""
        results = {}
        
        for season in seasons:
            season_stats = self.player_stats_df[
                (self.player_stats_df['season'] == season) & 
                (self.player_stats_df['team'] == team_name)
            ].copy()
            
            if len(season_stats) == 0:
                results[season] = {
                    'avg_strike_rate': 0,
                    'total_runs': 0,
                    'avg_runs_per_player': 0
                }
                continue
            
            # Filter players with significant batting contribution
            batting_stats = season_stats[season_stats['batting_runs'] > 50]
            
            avg_strike_rate = batting_stats['strike_rate'].mean() if len(batting_stats) > 0 else 0
            total_runs = season_stats['batting_runs'].sum()
            avg_runs = season_stats['batting_runs'].mean()
            
            results[season] = {
                'avg_strike_rate': round(avg_strike_rate, 2),
                'total_runs': int(total_runs),
                'avg_runs_per_player': round(avg_runs, 2)
            }
        
        return results
    
    def get_bowling_economy(self, team_name: str, seasons: List[int]) -> Dict:
        """Calculate average bowling economy for a team."""
        results = {}
        
        for season in seasons:
            season_stats = self.player_stats_df[
                (self.player_stats_df['season'] == season) & 
                (self.player_stats_df['team'] == team_name)
            ].copy()
            
            if len(season_stats) == 0:
                results[season] = {
                    'avg_economy': 0,
                    'total_wickets': 0,
                    'avg_wickets_per_bowler': 0
                }
                continue
            
            # Filter bowlers with wickets
            bowling_stats = season_stats[season_stats['bowling_wickets'] > 0]
            
            avg_economy = bowling_stats['economy'].mean() if len(bowling_stats) > 0 else 0
            total_wickets = season_stats['bowling_wickets'].sum()
            avg_wickets = bowling_stats['bowling_wickets'].mean() if len(bowling_stats) > 0 else 0
            
            results[season] = {
                'avg_economy': round(avg_economy, 2),
                'total_wickets': int(total_wickets),
                'avg_wickets_per_bowler': round(avg_wickets, 2)
            }
        
        return results
