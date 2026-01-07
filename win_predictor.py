import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
import joblib
import os

class IPLWinPredictor:
    def __init__(self, matches_file: str):
        self.matches_file = matches_file
        self.model = None
        self.le_team = LabelEncoder()
        self.le_venue = LabelEncoder()
        self.le_toss_decision = LabelEncoder()
        self.fitted = False
    
    def load_preprocess(self):
        df = pd.read_csv(self.matches_file)
        # Only keep matches where there was a clear winner
        df = df[df['winner'].notnull()].copy()
        # Features: team1, team2, venue, toss_winner, toss_decision
        features = df[['team1', 'team2', 'venue', 'toss_winner', 'toss_decision']]
        # Target: did team1 win?
        target = (df['winner'] == df['team1']).astype(int)
        # Encode teams, venue, toss_decision
        all_teams = pd.concat([features['team1'], features['team2'], features['toss_winner']])
        self.le_team.fit(all_teams)
        self.le_venue.fit(features['venue'])
        self.le_toss_decision.fit(features['toss_decision'])
        
        # Transform features
        X = pd.DataFrame({
            'team1': self.le_team.transform(features['team1']),
            'team2': self.le_team.transform(features['team2']),
            'venue': self.le_venue.transform(features['venue']),
            'toss_winner': self.le_team.transform(features['toss_winner']),
            'toss_decision': self.le_toss_decision.transform(features['toss_decision'])
        })
        return X, target

    def train(self):
        X, y = self.load_preprocess()
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        model = LogisticRegression(max_iter=1000)
        model.fit(X_train, y_train)
        self.model = model
        self.fitted = True
        # Save the model
        joblib.dump((model, self.le_team, self.le_venue, self.le_toss_decision), 'win_predictor_model.joblib')
        # Score
        return model.score(X_test, y_test)

    def load_model(self):
        if os.path.exists('win_predictor_model.joblib'):
            self.model, self.le_team, self.le_venue, self.le_toss_decision = joblib.load('win_predictor_model.joblib')
            self.fitted = True
        else:
            self.train()

    def predict(self, team1, team2, venue, toss_winner, toss_decision):
        if not self.fitted:
            self.load_model()
        # Encode
        X_pred = pd.DataFrame({
            'team1': [team1],
            'team2': [team2],
            'venue': [venue],
            'toss_winner': [toss_winner],
            'toss_decision': [toss_decision]
        })
        X_pred_enc = pd.DataFrame({
            'team1': self.le_team.transform(X_pred['team1']),
            'team2': self.le_team.transform(X_pred['team2']),
            'venue': self.le_venue.transform(X_pred['venue']),
            'toss_winner': self.le_team.transform(X_pred['toss_winner']),
            'toss_decision': self.le_toss_decision.transform(X_pred['toss_decision'])
        })
        proba = self.model.predict_proba(X_pred_enc)[0][1] # Prob that team1 wins
        return float(proba)

if __name__ == "__main__":
    predictor = IPLWinPredictor('data/ipl_matches.csv')
    acc = predictor.train()
    print(f"Model trained. Accuracy on test: {acc:.3f}")
