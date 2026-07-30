import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import os
from utils.data_loader import load_efi_data

# Load the data (Ensure this matches your actual data loading utility)
df = load_efi_data()

# 1. Page Header and Description
st.title("🇪🇸 The Spanish Blueprint: Tactical Match Report")
st.markdown("*A masterclass in spatial control, zonal dominance, and line-breaking penetration during Spain's 2026 FIFA World Cup triumph, powered by Enhanced Football Intelligence (EFI).*")

st.divider()

match_opp = [
    "Spain vs Cape Verde",
    "Spain vs Saudi Arabia",
    "Spain vs Uruguay",
    "Spain vs Austria",
    "Spain vs Portugal",
    "Spain vs Belgium",
    "Spain vs France",
    "Spain vs Argentina"
]

# Using Streamlit's native segmented control
selected_opp = st.segmented_control(
    "Select a Match to Analyze:", 
    options=match_opp,
    default="Spain vs Cape Verde" # Sets the default active segment
)

# 2. Map Selection to Match ID & Opponent Names
# The match IDs correspond to the chronological order of the tournament
match_mapping = {
    "Spain vs Cape Verde": {"id": 151649, "opp_name": "Cape Verde", "flag": "🇨🇻"},
    "Spain vs Saudi Arabia": {"id": 151651, "opp_name": "Saudi Arabia", "flag": "🇸🇦"},
    "Spain vs Uruguay": {"id": 151653, "opp_name": "Uruguay", "flag": "🇺🇾"},
    "Spain vs Austria": {"id": 151690, "opp_name": "Austria", "flag": "🇦🇹"},
    "Spain vs Portugal": {"id": 151700, "opp_name": "Portugal", "flag": "🇵🇹"},
    "Spain vs Belgium": {"id": 151704, "opp_name": "Belgium", "flag": "🇧🇪"},
    "Spain vs France": {"id": 151707, "opp_name": "France", "flag": "🇫🇷"},
    "Spain vs Argentina": {"id": 151710, "opp_name": "Argentina", "flag": "🇦🇷"}
}

# Safely get mapping data; fallback to the default if nothing is selected
current_match = match_mapping.get(selected_opp, match_mapping["Spain vs Cape Verde"])
match_id = current_match["id"]
opp_name = current_match["opp_name"]
opp_flag = current_match["flag"]

# 3. Filter DataFrames for the Selected Match
esp_df = df[(df['match_id'] == match_id) & (df['team_name'] == 'ESP')]
opp_df = df[(df['match_id'] == match_id) & (df['team_name'] != 'ESP')]

# 4. Calculate the Final Score 
# A team's total score = Their players' goals + Own goals conceded by the opponent
esp_goals = int(esp_df['goals'].sum() + opp_df['own_goals'].sum())
opp_goals = int(opp_df['goals'].sum() + esp_df['own_goals'].sum())

st.write("") # Vertical spacing
st.write("")

# 5. Render the Scorecard using Streamlit Columns
col1, col2, col3 = st.columns([2, 1, 2])

with col1:
    st.markdown(f"<h2 style='text-align: right;'>🇪🇸 Spain</h2>", unsafe_allow_html=True)

with col2:
    st.markdown(
        f"""
        <div style="background-color: #E7EAF1; border-radius: 8px; padding: 8px; text-align: center;">
            <h1 style="margin: 0; font-size: 3rem; color: black;">{esp_goals} - {opp_goals}</h1>
        </div>
        """, 
        unsafe_allow_html=True
    )

with col3:
    st.markdown(f"<h2 style='text-align: left;'>{opp_name} {opp_flag}</h2>", unsafe_allow_html=True)

st.divider()

# --- ADVANCED MATCH METRICS: DIVERGING KPI CHART ---
st.subheader("⚖️ Match Dynamics: Head-to-Head KPIs")
st.markdown(f"A comparative look at tactical efficiency between Spain and {opp_name}.")

# Safe Division Helper
def safe_pct(numerator, denominator):
    return (numerator / denominator * 100) if denominator > 0 else 0.0

# 1. Calculate Aggregates for both teams
esp_metrics = esp_df.sum(numeric_only=True)
opp_metrics = opp_df.sum(numeric_only=True)

# 2. Calculate Shared Denominators
total_match_passes = esp_metrics.get('passes', 0) + opp_metrics.get('passes', 0)

# 3. Calculate the 9 KPIs for Spain
esp_kpis = [
    safe_pct(esp_metrics.get('passes', 0), total_match_passes),                                                  # Pass based on possession %
    safe_pct(esp_metrics.get('attempt_at_goal_on_target', 0), esp_metrics.get('attempt_at_goal', 0)),            # Shot accuracy on target %
    safe_pct(esp_metrics.get('attempt_at_goal_inside_the_penalty_area', 0), esp_metrics.get('attempt_at_goal', 0)), # Attempts on goal inside area %
    safe_pct(esp_metrics.get('attempt_at_goal_outside_the_penalty_area', 0), esp_metrics.get('attempt_at_goal', 0)),# Attempts on goal outside area %
    safe_pct(esp_metrics.get('linebreaks_attempted_completed', 0), esp_metrics.get('linebreaks_attempted', 0)),  # Total Line Breaks Eff %
    safe_pct(esp_metrics.get('linebreaks_attempted_defensive_line_completed', 0), esp_metrics.get('linebreaks_attempted_defensive_line', 0)), # Def Line Breaks eff %
    safe_pct(esp_metrics.get('passes_completed', 0), esp_metrics.get('passes', 0)),                              # Passing Accuracy %
    safe_pct(esp_metrics.get('crosses_completed', 0), esp_metrics.get('crosses', 0)),                            # Crossing Acc %
    safe_pct(esp_metrics.get('completed_switches_of_play', 0), esp_metrics.get('attempted_switches_of_play', 0)) # Switches of Play Acc %
]

# 4. Calculate the 9 KPIs for Opponent
opp_kpis = [
    safe_pct(opp_metrics.get('passes', 0), total_match_passes),
    safe_pct(opp_metrics.get('attempt_at_goal_on_target', 0), opp_metrics.get('attempt_at_goal', 0)),
    safe_pct(opp_metrics.get('attempt_at_goal_inside_the_penalty_area', 0), opp_metrics.get('attempt_at_goal', 0)),
    safe_pct(opp_metrics.get('attempt_at_goal_outside_the_penalty_area', 0), opp_metrics.get('attempt_at_goal', 0)),
    safe_pct(opp_metrics.get('linebreaks_attempted_completed', 0), opp_metrics.get('linebreaks_attempted', 0)),
    safe_pct(opp_metrics.get('linebreaks_attempted_defensive_line_completed', 0), opp_metrics.get('linebreaks_attempted_defensive_line', 0)),
    safe_pct(opp_metrics.get('passes_completed', 0), opp_metrics.get('passes', 0)),
    safe_pct(opp_metrics.get('crosses_completed', 0), opp_metrics.get('crosses', 0)),
    safe_pct(opp_metrics.get('completed_switches_of_play', 0), opp_metrics.get('attempted_switches_of_play', 0))
]

# 5. Define KPI Labels (Y-axis)
kpi_labels = [
    "Pass-Based Possession %",
    "Shot Accuracy on Target %",
    "Attempts Inside Penalty Area %",
    "Attempts Outside Penalty Area %",
    "Total Line Breaks Eff. %",
    "Def. Line Breaks Eff. %",
    "Passing Accuracy %",
    "Crossing Accuracy %",
    "Switches of Play Acc. %"
]

# 3. Collect Raw Values (Numerators & Denominators)
esp_num = [
    esp_metrics.get('passes', 0),
    esp_metrics.get('attempt_at_goal_on_target', 0),
    esp_metrics.get('attempt_at_goal_inside_the_penalty_area', 0),
    esp_metrics.get('attempt_at_goal_outside_the_penalty_area', 0),
    esp_metrics.get('linebreaks_attempted_completed', 0),
    esp_metrics.get('linebreaks_attempted_defensive_line_completed', 0),
    esp_metrics.get('passes_completed', 0),
    esp_metrics.get('crosses_completed', 0),
    esp_metrics.get('completed_switches_of_play', 0)
]

esp_den = [
    total_match_passes,
    esp_metrics.get('attempt_at_goal', 0),
    esp_metrics.get('attempt_at_goal', 0),
    esp_metrics.get('attempt_at_goal', 0),
    esp_metrics.get('linebreaks_attempted', 0),
    esp_metrics.get('linebreaks_attempted_defensive_line', 0),
    esp_metrics.get('passes', 0),
    esp_metrics.get('crosses', 0),
    esp_metrics.get('attempted_switches_of_play', 0)
]

opp_num = [
    opp_metrics.get('passes', 0),
    opp_metrics.get('attempt_at_goal_on_target', 0),
    opp_metrics.get('attempt_at_goal_inside_the_penalty_area', 0),
    opp_metrics.get('attempt_at_goal_outside_the_penalty_area', 0),
    opp_metrics.get('linebreaks_attempted_completed', 0),
    opp_metrics.get('linebreaks_attempted_defensive_line_completed', 0),
    opp_metrics.get('passes_completed', 0),
    opp_metrics.get('crosses_completed', 0),
    opp_metrics.get('completed_switches_of_play', 0)
]

opp_den = [
    total_match_passes,
    opp_metrics.get('attempt_at_goal', 0),
    opp_metrics.get('attempt_at_goal', 0),
    opp_metrics.get('attempt_at_goal', 0),
    opp_metrics.get('linebreaks_attempted', 0),
    opp_metrics.get('linebreaks_attempted_defensive_line', 0),
    opp_metrics.get('passes', 0),
    opp_metrics.get('crosses', 0),
    opp_metrics.get('attempted_switches_of_play', 0)
]

# Calculate KPIs
esp_kpis = [safe_pct(n, d) for n, d in zip(esp_num, esp_den)]
opp_kpis = [safe_pct(n, d) for n, d in zip(opp_num, opp_den)]

# Reverse lists for Plotly (so the first metric appears at the top)
esp_kpis.reverse()
opp_kpis.reverse()
esp_num.reverse()
esp_den.reverse()
opp_num.reverse()
opp_den.reverse()
kpi_labels.reverse()

# For the butterfly chart, we make Spain's values negative so they extend to the left
esp_kpis_negative = [-val for val in esp_kpis]

# Generate exact raw-value tooltips
esp_hover = [f"<b>{label}</b><br>{int(n)} off {int(d)}" for label, n, d in zip(kpi_labels, esp_num, esp_den)]
opp_hover = [f"<b>{label}</b><br>{int(n)} off {int(d)}" for label, n, d in zip(kpi_labels, opp_num, opp_den)]

# 5. Build Plotly Butterfly/Diverging Chart
fig_kpi = go.Figure()

# --- 100% BACKGROUND BARS ---
# Left Side (Spain Background)
fig_kpi.add_trace(go.Bar(
    y=kpi_labels,
    x=[-100] * len(kpi_labels),
    orientation='h',
    marker=dict(color='#E7EAF1'), # Light gray background fill
    hoverinfo='skip',
    showlegend=False
))

# Right Side (Opponent Background)
fig_kpi.add_trace(go.Bar(
    y=kpi_labels,
    x=[100] * len(kpi_labels),
    orientation='h',
    marker=dict(color='#E7EAF1'), # Light gray background fill
    hoverinfo='skip',
    showlegend=False
))

# --- ACTUAL DATA BARS ---
# Spain Trace (Left side)
fig_kpi.add_trace(go.Bar(
    y=kpi_labels,
    x=esp_kpis_negative,
    name='Spain',
    orientation='h',
    marker=dict(color='#D43D51'), # Spain Red
    text=[f"{val:.1f}%" for val in esp_kpis],
    textposition='inside', # Placing text inside looks much cleaner with background bars
    textfont=dict(size=15, family='Arial'),
    insidetextanchor='end',
    hoverinfo='text',
    hovertext=esp_hover
))

# Opponent Trace (Right side)
fig_kpi.add_trace(go.Bar(
    y=kpi_labels,
    x=opp_kpis,
    name=opp_name,
    orientation='h',
    marker=dict(color='#505B73'), # Opponent Blue
    text=[f"{val:.1f}%" for val in opp_kpis],
    textposition='inside',
    textfont=dict(size=15, family='Arial'),
    insidetextanchor='end',
    hoverinfo='text',
    hovertext=opp_hover
))

# 6. Update Layout for the full background UI style
fig_kpi.update_layout(
    barmode='overlay', # Crucial: Overlays the color bars on top of the gray background bars
    plot_bgcolor='#F5F5F5',
    paper_bgcolor='#F5F5F5',
    height=600,
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(
        showgrid=False,
        showticklabels=False,
        zeroline=True,
        zerolinecolor='white',
        zerolinewidth=6, # Creates a clean vertical whitespace gap in the middle
        range=[-100, 100]
    ),
    yaxis=dict(
        showgrid=False,
        tickfont=dict(size=14, color='black', family='Arial'),
        title=""
    ),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="center",
        x=0.5
    ),
    hoverlabel=dict(
        bgcolor="white",
        font_size=14,
        font_family="Arial"
    )
)

st.plotly_chart(fig_kpi, use_container_width=True)

st.divider()

# --- OFFERS TO RECEIVE: 100% STACKED BAR CHART ---
st.subheader("🧬 Tactical DNA: Spatial Offers to Receive")
st.markdown("Tracking where players move to receive the pass. High **In Behind** numbers indicate looking for quick scoring chances.")
st.write("")

# 1. Extract raw values for the 3 tactical zones
esp_front = esp_df['offers_to_receive_in_front'].sum()
esp_between = esp_df['offers_to_receive_in_between'].sum()
esp_behind = esp_df['offers_to_receive_in_behind'].sum()
esp_total = esp_front + esp_between + esp_behind

opp_front = opp_df['offers_to_receive_in_front'].sum()
opp_between = opp_df['offers_to_receive_in_between'].sum()
opp_behind = opp_df['offers_to_receive_in_behind'].sum()
opp_total = opp_front + opp_between + opp_behind

# Safe percentage calculation
esp_pct = [safe_pct(esp_front, esp_total), safe_pct(esp_between, esp_total), safe_pct(esp_behind, esp_total)]
opp_pct = [safe_pct(opp_front, opp_total), safe_pct(opp_between, opp_total), safe_pct(opp_behind, opp_total)]

# Raw values for tooltips
esp_raw = [esp_front, esp_between, esp_behind]
opp_raw = [opp_front, opp_between, opp_behind]

# 2. Setup colors reflecting team themes (Light to Dark)
# Spain = Red theme, Opponent = Blue theme
colors_front = ['#fca5a5', '#B6BAC2']   # Light Red (ESP) / Light Blue (OPP)
colors_between = ['#ef4444', '#9BA0AD'] # Mid Red (ESP) / Mid Blue (OPP)
colors_behind = ['#b91c1c', '#505B73']  # Dark Red (ESP) / Dark Blue (OPP)

y_labels = ['🇪🇸 Spain', f"{opp_flag} {opp_name}"]

# 3. Build the Plotly 100% Stacked Chart
fig_dna = go.Figure()

# Trace 1: In Front (Deep/Safe Offers)
fig_dna.add_trace(go.Bar(
    y=y_labels,
    x=[esp_pct[0], opp_pct[0]],
    orientation='h',
    name='In Front',
    marker=dict(color=colors_front, line=dict(color='white', width=2)),
    text=[f"<b>In Front</b><br>{esp_pct[0]:.1f}%", f"<b>In Front</b><br>{opp_pct[0]:.1f}%"],
    textposition='inside',
    insidetextanchor='middle',
    textfont=dict(color='#ffffff', size=15), # Kept white for contrast against red/blue
    hovertemplate="<b>In Front</b><br>%{customdata[0]} off %{customdata[1]}<extra></extra>",
    customdata=[[esp_raw[0], esp_total], [opp_raw[0], opp_total]]
))

# Trace 2: In Between (Midfield/Progression Offers)
fig_dna.add_trace(go.Bar(
    y=y_labels,
    x=[esp_pct[1], opp_pct[1]],
    orientation='h',
    name='In Between',
    marker=dict(color=colors_between, line=dict(color='white', width=2)),
    text=[f"<b>In Between</b><br>{esp_pct[1]:.1f}%", f"<b>In Between</b><br>{opp_pct[1]:.1f}%"],
    textposition='inside',
    insidetextanchor='middle',
    textfont=dict(color='white', size=15),
    hovertemplate="<b>In Between</b><br>%{customdata[0]} off %{customdata[1]}<extra></extra>",
    customdata=[[esp_raw[1], esp_total], [opp_raw[1], opp_total]]
))

# Trace 3: In Behind (Penetration/Threat Offers)
fig_dna.add_trace(go.Bar(
    y=y_labels,
    x=[esp_pct[2], opp_pct[2]],
    orientation='h',
    name='In Behind',
    marker=dict(color=colors_behind, line=dict(color='white', width=2)),
    text=[f"<b>In Behind</b><br>{esp_pct[2]:.1f}%", f"<b>In Behind</b><br>{opp_pct[2]:.1f}%"],
    textposition='inside',
    insidetextanchor='middle',
    textfont=dict(color='white', size=15),
    hovertemplate="<b>In Behind</b><br>%{customdata[0]} off %{customdata[1]}<extra></extra>",
    customdata=[[esp_raw[2], esp_total], [opp_raw[2], opp_total]]
))

# 4. Styling the Layout
fig_dna.update_layout(
    barmode='stack',
    plot_bgcolor='#F5F5F5',
    paper_bgcolor='#F5F5F5',
    height=350, # Slimmer height for a tight, elegant look
    margin=dict(l=20, r=20, t=20, b=20),
    xaxis=dict(
        showgrid=False,
        showticklabels=False,
        range=[0, 100]
    ),
    yaxis=dict(
        showgrid=False,
        tickfont=dict(size=16, color='#0f172a', family='Arial', weight='bold'),
    ),
    showlegend=False, # Legend is unnecessary due to in-bar text
    hoverlabel=dict(bgcolor="white", font_size=14, font_family="Arial")
)

st.plotly_chart(fig_dna, use_container_width=True)

# --- TACTICAL BREAKDOWN MVPs ---
st.divider()
st.subheader("🏆 Tactical Performance Breakdown: MVPs")
st.markdown("Highlighting Spain's standout performers compared to the overall match average.")
st.write("")

# 1. Define the 6 KPIs for the 2x3 Grid
mvp_kpis = [
    {"label": "Passes Completed", "col": "passes_completed"},
    {"label": "Completed Line Breaks", "col": "linebreaks_attempted_completed"},
    {"label": "Total Offers to Receive", "col": "offers_to_receive_total"},
    {"label": "Defensive Pressures", "col": "defensive_pressures_applied"},
    {"label": "Forced Turnovers", "col": "forced_turnovers"},
    {"label": "Distributions Completed Under Pressure", "col": "distributions_completed_under_pressure"}
]

# 2. Setup the 2x3 Grid Layout
# By combining two rows of 3 columns into a single list, we can easily loop through them
row1 = st.columns(3)
st.write("") # Add a little vertical breathing room between rows
row2 = st.columns(3)
grid_columns = row1 + row2

active_players = df[(df['match_id'] == match_id) & (df['time_played'] > 0)]

# 3. Populate the Grid
for idx, kpi in enumerate(mvp_kpis):
    col_name = kpi["col"]
    label = kpi["label"]
    
    # Calculate the average player performance for this specific match
    match_avg = active_players[col_name].mean()
    
    # Find Spain's top performer for this metric
    top_player_idx = esp_df[col_name].idxmax()
    top_player_row = esp_df.loc[top_player_idx]
    
    player_name = top_player_row['player_name']
    metric_val = top_player_row[col_name]
    
    # Calculate the delta against the average player
    delta = metric_val - match_avg
    
# --- LOCAL IMAGE LOGIC ---
    # Clean the ID to ensure it's a string without decimals (e.g., '411375' instead of '411375.0')
    clean_id = str(int(top_player_row['player_id']))
    img_path = f"images/{clean_id}.png"
    
    # Render using native Streamlit components in the assigned column
    with grid_columns[idx]:
        
        # Check if the file actually exists in your local folder
        if os.path.exists(img_path):
            st.image(img_path, width=65) 
        else:
            # Fallback text so the app doesn't crash if an image is missing
            st.caption(f"No image: {clean_id}.png")
            
        st.metric(
            label=f"{player_name} • {label}",
            value=f"{int(metric_val)}",
            delta=f"+{delta:.1f} vs Avg Player", 
            delta_color="normal" 
        )

st.divider()