from flask import Flask, render_template, jsonify, request
import plotly.graph_objects as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder
import json
from data_processor import IPLDataProcessor
from win_predictor import IPLWinPredictor

app = Flask(__name__)
app.json_encoder = PlotlyJSONEncoder

processor = IPLDataProcessor('data/ipl_matches.csv', 'data/ipl_player_stats.csv')
predictor = IPLWinPredictor('data/ipl_matches.csv')

TEAMS = {
    'RCB': 'Royal Challengers Bangalore',
    'CSK': 'Chennai Super Kings',
    'KKR': 'Kolkata Knight Riders'
}

SEASONS = [2023, 2024, 2025]

TEAM_COLORS = {
    'Royal Challengers Bangalore': '#EC1C24',
    'Chennai Super Kings': '#FDB913',
    'Kolkata Knight Riders': '#3A225D'
}

CHAMPIONS = {
    2023: 'Chennai Super Kings',
    2024: 'Kolkata Knight Riders',
    2025: 'Royal Challengers Bangalore'
}

@app.route('/')
def index():
    return render_template('index.html', 
                          teams=TEAMS, 
                          seasons=SEASONS,
                          champions=CHAMPIONS)

@app.route('/api/winning_percentage')
def winning_percentage_api():
    data = {}
    for short_name, full_name in TEAMS.items():
        data[short_name] = processor.calculate_winning_percentage(full_name, SEASONS)
    return jsonify(data)

@app.route('/api/toss_impact')
def toss_impact_api():
    data = {}
    for short_name, full_name in TEAMS.items():
        data[short_name] = processor.analyze_toss_impact(full_name, SEASONS)
    return jsonify(data)

@app.route('/api/home_away')
def home_away_api():
    data = {}
    for short_name, full_name in TEAMS.items():
        data[short_name] = processor.analyze_home_vs_away(full_name, SEASONS)
    return jsonify(data)

@app.route('/api/batting_economy')
def batting_economy_api():
    data = {}
    for short_name, full_name in TEAMS.items():
        data[short_name] = processor.get_batting_economy(full_name, SEASONS)
    return jsonify(data)

@app.route('/api/bowling_economy')
def bowling_economy_api():
    data = {}
    for short_name, full_name in TEAMS.items():
        data[short_name] = processor.get_bowling_economy(full_name, SEASONS)
    return jsonify(data)

@app.route('/api/head_to_head/<team1>/<team2>')
def head_to_head_api(team1, team2):
    full_name1 = TEAMS.get(team1.upper())
    full_name2 = TEAMS.get(team2.upper())
    
    if not full_name1 or not full_name2:
        return jsonify({'error': 'Invalid team'}), 400
    
    if full_name1 == full_name2:
        return jsonify({'error': 'Please select different teams'}), 400
    
    data = processor.get_head_to_head(full_name1, full_name2, SEASONS)
    return jsonify(data)

@app.route('/api/chart/winning_percentage')
def chart_winning_percentage():
    fig = go.Figure()
    for short_name, full_name in TEAMS.items():
        win_data = processor.calculate_winning_percentage(full_name, SEASONS)
        win_percentages = [win_data[season]['win_percentage'] for season in SEASONS]
        wins = [win_data[season]['wins'] for season in SEASONS]
        losses = [win_data[season]['losses'] for season in SEASONS]
        str_seasons = [str(s) for s in SEASONS]

        fig.add_trace(go.Scatter(
            name=short_name,
            x=str_seasons,
            y=win_percentages,
            mode='lines+markers',
            line=dict(color=TEAM_COLORS[full_name], width=3),
            marker=dict(size=12),
            text=[f"{wp:.1f}%" for wp in win_percentages],
            textposition='top center',
            hovertemplate=(
                'Season: %{x}<br>'
                f'Team: {short_name}<br>'
                'Win %: %{y:.1f}%<br>'
                'Wins: %{customdata[0]}<br>'
                'Losses: %{customdata[1]}'
            ),
            customdata=[[w, l] for w, l in zip(wins, losses)]
        ))
    fig.update_layout(
        title='Winning Percentage Comparison (2023-2025)',
        xaxis_title='Season',
        yaxis_title='Win Percentage (%)',
        template='plotly_white',
        height=500,
        hovermode='x unified',
        xaxis=dict(type='category'),
        yaxis=dict(range=[0, 100])
    )
    return jsonify(fig.to_dict())

@app.route('/api/chart/toss_impact/<team>/<int:season>')
def chart_toss_impact(team, season):
    full_name = TEAMS.get(team.upper())
    if not full_name:
        return jsonify({'error': 'Invalid team'}), 400
    
    toss_data = processor.analyze_toss_impact(full_name, [season])
    season_data = toss_data[season]
    
    labels = ['Won Toss & Won Match', 'Won Toss & Lost Match', 'Lost Toss & Won Match', 'Lost Toss & Lost Match']
    
    won_toss_won_match = season_data['toss_won_and_match_won']
    won_toss_lost_match = season_data['toss_won'] - season_data['toss_won_and_match_won']
    lost_toss_won_match = season_data['toss_lost_and_match_won']
    lost_toss_lost_match = season_data['toss_lost'] - season_data['toss_lost_and_match_won']
    
    values = [won_toss_won_match, won_toss_lost_match, lost_toss_won_match, lost_toss_lost_match]
    colors = [TEAM_COLORS[full_name], '#ffcccc', '#90EE90', '#cccccc']
    
    fig = go.Figure(data=[go.Pie(
        labels=labels,
        values=values,
        marker=dict(colors=colors),
        textinfo='label+percent',
        hovertemplate='%{label}<br>Matches: %{value}<br>Percentage: %{percent}<extra></extra>'
    )])
    
    fig.update_layout(
        title=f'Toss Impact - {team.upper()} ({season})',
        template='plotly_white',
        height=400
    )

    return jsonify(fig.to_dict())

@app.route('/api/chart/home_away/<team>')
def chart_home_away(team):
    full_name = TEAMS.get(team.upper())
    if not full_name:
        return jsonify({'error': 'Invalid team'}), 400
    
    home_away_data = processor.analyze_home_vs_away(full_name, SEASONS)
    
    seasons_list = []
    home_rates = []
    away_rates = []
    
    for season in SEASONS:
        seasons_list.append(str(season))
        home_rates.append(home_away_data[season]['home_win_rate'])
        away_rates.append(home_away_data[season]['away_win_rate'])
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        name='Home',
        x=seasons_list,
        y=home_rates,
        mode='lines+markers',
        line=dict(color=TEAM_COLORS[full_name], width=3),
        marker=dict(size=10)
    ))
    fig.add_trace(go.Scatter(
        name='Away',
        x=seasons_list,
        y=away_rates,
        mode='lines+markers',
        line=dict(color='#888888', width=3),
        marker=dict(size=10)
    ))
    
    fig.update_layout(
        title=f'Home vs Away Performance - {team.upper()} (2023-2025)',
        xaxis_title='Season',
        yaxis_title='Win Rate (%)',
        template='plotly_white',
        height=400,
        hovermode='x unified'
    )

    return jsonify(fig.to_dict())

@app.route('/api/chart/batting_economy')
def chart_batting_economy():
    teams_list = []
    strike_rates_2023 = []
    strike_rates_2024 = []
    strike_rates_2025 = []
    
    for short_name, full_name in TEAMS.items():
        teams_list.append(short_name)
        batting_data = processor.get_batting_economy(full_name, SEASONS)
        strike_rates_2023.append(batting_data[2023]['avg_strike_rate'])
        strike_rates_2024.append(batting_data[2024]['avg_strike_rate'])
        strike_rates_2025.append(batting_data[2025]['avg_strike_rate'])
    
    fig = go.Figure()
    fig.add_trace(go.Bar(name='2023', x=teams_list, y=strike_rates_2023, marker_color='#FFD700'))
    fig.add_trace(go.Bar(name='2024', x=teams_list, y=strike_rates_2024, marker_color='#87CEEB'))
    fig.add_trace(go.Bar(name='2025', x=teams_list, y=strike_rates_2025, marker_color='#90EE90'))
    
    fig.update_layout(
        title='Average Batting Strike Rate Comparison (2023-2025)',
        xaxis_title='Team',
        yaxis_title='Strike Rate',
        barmode='group',
        template='plotly_white',
        height=500
    )

    return jsonify(fig.to_dict())

@app.route('/api/chart/bowling_economy')
def chart_bowling_economy_data():
    teams_list = []
    economy_2023 = []
    economy_2024 = []
    economy_2025 = []
    
    for short_name, full_name in TEAMS.items():
        teams_list.append(short_name)
        bowling_data = processor.get_bowling_economy(full_name, SEASONS)
        economy_2023.append(bowling_data[2023]['avg_economy'])
        economy_2024.append(bowling_data[2024]['avg_economy'])
        economy_2025.append(bowling_data[2025]['avg_economy'])
    
    fig = go.Figure()
    fig.add_trace(go.Bar(name='2023', x=teams_list, y=economy_2023, marker_color='#FFD700'))
    fig.add_trace(go.Bar(name='2024', x=teams_list, y=economy_2024, marker_color='#87CEEB'))
    fig.add_trace(go.Bar(name='2025', x=teams_list, y=economy_2025, marker_color='#90EE90'))
    
    fig.update_layout(
        title='Average Bowling Economy Comparison (2023-2025)',
        xaxis_title='Team',
        yaxis_title='Economy Rate',
        barmode='group',
        template='plotly_white',
        height=500
    )

    return jsonify(fig.to_dict())

@app.route('/api/predict_win', methods=['POST'])
def predict_win_api():
    data = request.json
    required = ['team1', 'team2', 'venue', 'toss_winner', 'toss_decision']
    if not all(k in data for k in required):
        return jsonify({'error': 'Missing parameters'}), 400
    try:
        win_prob = predictor.predict(
            data['team1'], data['team2'], data['venue'], data['toss_winner'], data['toss_decision'])
        return jsonify({'team1': data['team1'], 'team2': data['team2'], 'win_probability': win_prob})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
