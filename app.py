from flask import Flask, render_template, jsonify
import plotly.graph_objects as go
import plotly.express as px
from plotly.utils import PlotlyJSONEncoder
import json
from data_processor import IPLDataProcessor

app = Flask(__name__)
app.json_encoder = PlotlyJSONEncoder

processor = IPLDataProcessor('data/ipl_matches.csv', 'data/ipl_player_stats.csv')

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

@app.route('/api/top_performers')
def top_performers_api():
    data = {}
    for short_name, full_name in TEAMS.items():
        data[short_name] = processor.get_top_performers(full_name, SEASONS, top_n=5)
    return jsonify(data)

@app.route('/api/chart/winning_percentage')
def chart_winning_percentage():
    fig = go.Figure()
    
    for short_name, full_name in TEAMS.items():
        win_data = processor.calculate_winning_percentage(full_name, SEASONS)
        win_percentages = [win_data[season]['win_percentage'] for season in SEASONS]
        
        fig.add_trace(go.Bar(
            name=short_name,
            x=SEASONS,
            y=win_percentages,
            marker_color=TEAM_COLORS[full_name],
            text=[f"{wp:.1f}%" for wp in win_percentages],
            textposition='auto'
        ))
    
    fig.update_layout(
        title='Winning Percentage Comparison (2023-2025)',
        xaxis_title='Season',
        yaxis_title='Win Percentage (%)',
        barmode='group',
        template='plotly_white',
        height=500,
        hovermode='x unified'
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

@app.route('/api/chart/toss_impact/<team>')
def chart_toss_impact(team):
    full_name = TEAMS.get(team.upper())
    if not full_name:
        return jsonify({'error': 'Invalid team'}), 400
    
    toss_data = processor.analyze_toss_impact(full_name, SEASONS)
    
    seasons_list = []
    with_toss = []
    without_toss = []
    
    for season in SEASONS:
        seasons_list.append(str(season))
        with_toss.append(toss_data[season]['win_rate_with_toss'])
        without_toss.append(toss_data[season]['win_rate_without_toss'])
    
    fig = go.Figure()
    fig.add_trace(go.Bar(
        name='Won Toss',
        x=seasons_list,
        y=with_toss,
        marker_color=TEAM_COLORS[full_name],
        text=[f"{w:.1f}%" for w in with_toss],
        textposition='auto'
    ))
    fig.add_trace(go.Bar(
        name='Lost Toss',
        x=seasons_list,
        y=without_toss,
        marker_color='#888888',
        text=[f"{w:.1f}%" for w in without_toss],
        textposition='auto'
    ))
    
    fig.update_layout(
        title=f'Toss Impact - {team.upper()} (2023-2025)',
        xaxis_title='Season',
        yaxis_title='Win Rate (%)',
        barmode='group',
        template='plotly_white',
        height=400
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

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
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

@app.route('/api/chart/batting_bowling')
def chart_batting_bowling():
    fig = go.Figure()
    
    for short_name, full_name in TEAMS.items():
        batting_data = processor.get_batting_economy(full_name, SEASONS)
        strike_rates = [batting_data[season]['avg_strike_rate'] for season in SEASONS]
        
        fig.add_trace(go.Scatter(
            name=f'{short_name} - Batting',
            x=SEASONS,
            y=strike_rates,
            mode='lines+markers',
            line=dict(color=TEAM_COLORS[full_name], width=2),
            marker=dict(size=8)
        ))
    
    fig.update_layout(
        title='Average Strike Rate Comparison (2023-2025)',
        xaxis_title='Season',
        yaxis_title='Strike Rate',
        template='plotly_white',
        height=500,
        hovermode='x unified'
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

@app.route('/api/chart/bowling_economy')
def chart_bowling_economy_data():
    fig = go.Figure()
    
    for short_name, full_name in TEAMS.items():
        bowling_data = processor.get_bowling_economy(full_name, SEASONS)
        economies = [bowling_data[season]['avg_economy'] for season in SEASONS]
        
        fig.add_trace(go.Scatter(
            name=short_name,
            x=SEASONS,
            y=economies,
            mode='lines+markers',
            line=dict(color=TEAM_COLORS[full_name], width=2),
            marker=dict(size=8)
        ))
    
    fig.update_layout(
        title='Average Bowling Economy Comparison (2023-2025)',
        xaxis_title='Season',
        yaxis_title='Economy Rate',
        template='plotly_white',
        height=500,
        hovermode='x unified'
    )
    
    return json.dumps(fig, cls=PlotlyJSONEncoder)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
