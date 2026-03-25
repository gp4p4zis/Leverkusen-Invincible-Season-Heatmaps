# StatsBomb Passing Networks Dashboard ⚽📊

An interactive Streamlit web application that analyzes and visualizes football passing networks using [StatsBomb Open Data](https://github.com/statsbomb/open-data). 

Initially inspired by Bayer Leverkusen's Invincibles season (23/24), this generalized tool allows users to explore any competition, season, team, and player available in the StatsBomb open database. It compares a player's passing accuracy and locations when their team is **Winning** vs when their team is **Not Winning** (Tied or Losing).

## Features
- **Dynamic Data Loading:** Automatically fetches available competitions, seasons, and teams via the `statsbombpy` API.
- **Match State Analysis:** Segregates passes based on the live score of the match.
- **Pass Maps:** Visualizes individual passes with starting/ending locations, using color-coding for successful (green) and unsuccessful (red) passes.
- **Fast Performance:** Utilizes Streamlit's caching to minimize data download times when switching players.

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/statsbomb-pass-dashboard.git](https://github.com/YOUR_USERNAME/statsbomb-pass-dashboard.git)
   cd statsbomb-pass-dashboard

2. **Create a virtual environment (optional but recommended):**
   ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows use: venv\Scripts\activate

4. **Install the required packages:**
   ```bash
    pip install -r requirements.txt
   ```

## Usage

Run the Streamlit application locally:
   ```bash
   streamlit run main.py
```

The app will open automatically in your default web browser. Use the sidebar to navigate through the available competitions, teams, and players!

## Credits

- Data provided by StatsBomb.

- Visualizations built with mplsoccer.
