import pandas as pd
import matplotlib.pyplot as plt
from statsbombpy import sb
from mplsoccer import Pitch
import streamlit as st
import warnings

# Disable warnings
warnings.filterwarnings('ignore')

st.set_page_config(layout="wide", page_title="StatsBomb Passing Networks")

st.title("Dynamic Passes Analysis (StatsBomb Open Data)")
st.markdown("Select Competition, Season, Team and Player from the side menu to see their passes when the team **LEADS** vs when **NOT WINNING**.")

# --- 1. Load available competitions ---
@st.cache_data
def load_competitions():
    return sb.competitions()

comps = load_competitions()

# --- Sidebar ---
st.sidebar.header("Analysis Parameters")

# Dynamic dropdown for Competition
comp_names = sorted(comps['competition_name'].unique())
selected_comp_name = st.sidebar.selectbox("1. Choose Competition:", comp_names)

# Dynamic dropdown for Season (Based on competition)
comp_seasons = comps[comps['competition_name'] == selected_comp_name]
season_names = sorted(comp_seasons['season_name'].unique(), reverse=True)
selected_season_name = st.sidebar.selectbox("2. Choose Season:", season_names)

# Find the corresponding IDs
comp_row = comp_seasons[comp_seasons['season_name'] == selected_season_name].iloc[0]
comp_id = comp_row['competition_id']
season_id = comp_row['season_id']

# --- 2. Load clubs of said season ---
@st.cache_data
def load_matches(comp_id, season_id):
    return sb.matches(competition_id=comp_id, season_id=season_id)

try:
    matches = load_matches(comp_id, season_id)
    teams = sorted(list(set(matches['home_team'].unique()) | set(matches['away_team'].unique())))
except Exception as e:
    st.error("No data found for this competition/season")
    st.stop()

# Dynamic dropdown for team
selected_team = st.sidebar.selectbox("3. Choose Team:", teams)

# --- 3. Load and edit team data ---
@st.cache_data
def load_team_data(comp_id, season_id, team_name):
    matches_df = load_matches(comp_id, season_id)
    team_matches = matches_df[(matches_df['home_team'] == team_name) | (matches_df['away_team'] == team_name)]
    
    passes_winning = []
    passes_not_winning = []
    
    for match_id in team_matches['match_id'].unique():
        df = sb.events(match_id=match_id)
        if df.empty:
            continue
            
        df = df.sort_values(['minute', 'second']).reset_index(drop=True)
        
        team_score = 0
        opp_score = 0
        state_list = []
        
        for idx, row in df.iterrows():
            if team_score > opp_score:
                state_list.append('Winning')
            else:
                state_list.append('Not Winning')
                
            if row.get('type') == 'Shot' and row.get('shot_outcome') == 'Goal':
                if row['team'] == team_name:
                    team_score += 1
                else:
                    opp_score += 1
            elif row.get('type') == 'Own Goal Against':
                if row['team'] == team_name:
                    opp_score += 1 
                else:
                    team_score += 1

        df['match_state'] = state_list
        
        # Check if passes exist in this game
        if 'pass_end_location' not in df.columns:
            continue

        team_passes = df[(df['team'] == team_name) & 
                          (df['location'].notnull()) & 
                          (df['pass_end_location'].notnull()) &
                          (df['type'] == 'Pass')].copy()
        
        team_passes['is_successful'] = team_passes['pass_outcome'].isnull()
                          
        passes_winning.append(team_passes[team_passes['match_state'] == 'Winning'])
        passes_not_winning.append(team_passes[team_passes['match_state'] == 'Not Winning'])

    # Safe data junction
    df_winning = pd.concat(passes_winning, ignore_index=True) if passes_winning else pd.DataFrame()
    df_not_winning = pd.concat(passes_not_winning, ignore_index=True) if passes_not_winning else pd.DataFrame()
    
    if not df_winning.empty:
        df_winning[['x', 'y']] = pd.DataFrame(df_winning['location'].tolist(), index=df_winning.index)
        df_winning[['end_x', 'end_y']] = pd.DataFrame(df_winning['pass_end_location'].tolist(), index=df_winning.index)
        
    if not df_not_winning.empty:
        df_not_winning[['x', 'y']] = pd.DataFrame(df_not_winning['location'].tolist(), index=df_not_winning.index)
        df_not_winning[['end_x', 'end_y']] = pd.DataFrame(df_not_winning['pass_end_location'].tolist(), index=df_not_winning.index)
        
    return df_winning, df_not_winning

with st.spinner(f"Loading and editing data for: {selected_team} (This will happen only the first time)..."):
    df_winning, df_not_winning = load_team_data(comp_id, season_id, selected_team)

# --- 4. Graphs design ---
if df_winning.empty and df_not_winning.empty:
    st.warning("No passes data found for this team.")
else:
    # Find players
    players_win = set(df_winning['player'].dropna().unique()) if not df_winning.empty else set()
    players_not_win = set(df_not_winning['player'].dropna().unique()) if not df_not_winning.empty else set()
    all_players_sorted = sorted(list(players_win | players_not_win))
    
    # Players dropdown on Sidebar
    selected_player = st.sidebar.selectbox("4. Choose Player:", all_players_sorted)

    # Filtering
    player_winning = df_winning[df_winning['player'] == selected_player] if not df_winning.empty else pd.DataFrame()
    player_not_winning = df_not_winning[df_not_winning['player'] == selected_player] if not df_not_winning.empty else pd.DataFrame()

    # Calculate percentages
    winning_total = len(player_winning)
    winning_suc = player_winning['is_successful'].sum() if winning_total > 0 else 0
    winning_acc = (winning_suc / winning_total * 100) if winning_total > 0 else 0

    not_winning_total = len(player_not_winning)
    not_winning_suc = player_not_winning['is_successful'].sum() if not_winning_total > 0 else 0
    not_winning_acc = (not_winning_suc / not_winning_total * 100) if not_winning_total > 0 else 0

    st.markdown(f"### Player profile: {selected_player} ({selected_team})")
    col1, col2 = st.columns(2)
    col1.metric("Passes (NOT WINNING)", f"{not_winning_suc}/{not_winning_total}", f"{not_winning_acc:.1f}% Success")
    col2.metric("Passes (WINNING)", f"{winning_suc}/{winning_total}", f"{winning_acc:.1f}% Success")

    fig, axs = plt.subplots(1, 2, figsize=(16, 8))
    fig.patch.set_facecolor('#22312b')
    pitch = Pitch(pitch_type='statsbomb', pitch_color='#22312b', line_color='#c7d5cc')

    def draw_player_passes(player_df, ax, title):
        pitch.draw(ax=ax)
        if not player_df.empty:
            colors = player_df['is_successful'].apply(lambda x: '#20a752' if x else '#ea1e23')
            pitch.arrows(
                xstart=player_df['x'], ystart=player_df['y'], 
                xend=player_df['end_x'], yend=player_df['end_y'], 
                ax=ax, color=colors, width=2, headwidth=4, headlength=4, alpha=0.6
            )
        ax.set_title(f'{title}\n({len(player_df)} Passes)', color='white', fontsize=16, pad=10)

    draw_player_passes(player_not_winning, axs[0], 'When NOT WINNING (Draw/Losing)')
    draw_player_passes(player_winning, axs[1], 'When WINNING')

    st.pyplot(fig)