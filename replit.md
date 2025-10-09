# IPL Winning Team Analysis

## Project Overview
A comprehensive data science project analyzing the performance of IPL championship-winning teams across the 2023, 2024, and 2025 seasons. This Flask-based web application provides interactive visualizations and insights into what made these teams successful.

## Championship Winners
- **2023**: Chennai Super Kings (CSK)
- **2024**: Kolkata Knight Riders (KKR)
- **2025**: Royal Challengers Bangalore (RCB)

## Features
- **Winning Percentage Analysis**: Line chart comparing win rates across all three championship teams (2023-2025)
- **Toss Impact Visualization**: Interactive pie charts showing match outcomes after winning/losing toss (selectable by team and season)
- **Home vs Away Performance**: Detailed line chart breakdown of performance in home and away venues
- **Batting Economy Metrics**: Bar chart displaying average strike rates for each team across 3 seasons
- **Bowling Economy Analysis**: Bar chart showing average economy rates for each team across 3 seasons
- **Top Performers**: Comprehensive tables showing best batsmen and bowlers for each team across the three seasons

## Project Structure
```
.
├── app.py                    # Main Flask application with routes and API endpoints
├── data_processor.py         # Data analysis and processing module
├── create_sample_data.py     # Script to generate sample IPL data
├── data/
│   ├── ipl_matches.csv       # Match-level data (2023-2025)
│   └── ipl_player_stats.csv  # Player statistics (2023-2025)
├── templates/
│   └── index.html            # Main dashboard template
├── static/
│   └── css/
│       └── style.css         # Custom styling with team colors
└── .gitignore                # Python and Flask specific ignores
```

## Technology Stack
- **Backend**: Python 3.11, Flask
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Frontend**: HTML5, Bootstrap 5, JavaScript
- **Data Format**: CSV files

## Team Colors
- **RCB**: Red (#EC1C24)
- **CSK**: Yellow (#FDB913)
- **KKR**: Purple (#3A225D)

## Analysis Metrics

### 1. Winning Percentage
- Total matches played per season
- Wins and losses
- Win percentage calculation

### 2. Toss Impact
- Win rate when winning the toss
- Win rate when losing the toss
- Comparative analysis

### 3. Home vs Away
- Home match performance
- Away match performance
- Venue-specific win rates

### 4. Batting Metrics
- Average strike rate
- Total runs scored
- Top run-scorers

### 5. Bowling Metrics
- Average economy rate
- Total wickets taken
- Top wicket-takers

## API Endpoints
- `GET /` - Main dashboard
- `GET /api/winning_percentage` - Win percentage data for all teams
- `GET /api/toss_impact` - Toss impact analysis
- `GET /api/home_away` - Home vs away performance
- `GET /api/batting_economy` - Batting statistics
- `GET /api/bowling_economy` - Bowling statistics
- `GET /api/top_performers` - Top performers data
- `GET /api/chart/*` - Interactive Plotly charts

## Running the Application
The Flask application runs on port 5000 and is accessible via the webview. The workflow automatically starts when the Repl is run.

## Data Generation
Sample data for 2023-2025 seasons is generated using `create_sample_data.py`, which creates realistic match results with appropriate biases for championship-winning teams.

## Recent Changes
- **2025-10-09**: Fixed top performers data accuracy
  - Added team column to player statistics data
  - Updated all data processing functions to filter by team correctly
  - Top performers now show only players from the respective teams
  - Fixed batting and bowling economy calculations to use team-specific data
- **2025-10-09**: Updated visualizations based on user requirements
  - Changed winning percentage to line chart for better trend visualization
  - Updated toss impact to use pie charts with team/season selection
  - Modified batting and bowling economy to use grouped bar charts
  - Enhanced top performers display with comprehensive data tables
  - All visualizations now accurately represent championship team performance
- **2025-10-09**: Initial project setup with complete Flask application
  - Created data processing module with comprehensive analysis functions
  - Implemented interactive dashboard with Plotly visualizations
  - Added team-specific styling and color schemes
  - Generated sample data for 2023-2025 seasons

## User Preferences
- Uses Python and Flask as requested
- Interactive visualizations with Plotly
- Clean, professional UI with Bootstrap
- Team-specific color schemes for easy identification
- Comprehensive analysis covering all requested metrics
