import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import load_efi_data

# Load the data
df = load_efi_data()

# 1. Page Header and Description
st.title("🇪🇸 Spain's Road to Glory: World Cup 2026")
st.markdown("*An interactive analysis of Spain's tactical and physical dominance during their 2026 FIFA World Cup victory, powered by Enhanced Football Intelligence (EFI) tracking data.*")

st.divider()

spain_df = df[df['team_name'] == 'ESP']

# 3. Create the Four Tabs
tab1, tab2, tab3, tab4 = st.tabs([
    "🎯 Attacking Statistics", 
    "📊 Distribution Statistics", 
    "🛡️ Defending Statistics", 
    "🔍 Discipline Statistics"
])

# 4. Build out Tab 1: Attacking Statistics
with tab1:
    st.write("") # Vertical spacing

    # --- OPPONENT DATA FILTERING ---
    spain_matches = spain_df['match_id'].unique()
    opp_df = df[(df['match_id'].isin(spain_matches)) & (df['team_name'] != 'ESP')]

    # --- UPDATED DELTA LOGIC ---
    def calculate_delta(esp_val, opp_val, is_rate=False, is_float=False):
        """Calculates the absolute difference for the Streamlit delta parameter."""
        diff = esp_val - opp_val
        prefix = "+" if diff > 0 else ""
        
        if is_rate:
            # For percentages (Conversion Rate, xG Efficiency)
            return f"{prefix}{diff:.1f}% vs Opponents"
        elif is_float:
            # For decimal values (xG)
            return f"{prefix}{diff:.2f} vs Opponents"
        else:
            # For raw counts (Goals, Assists, Corners, etc.)
            return f"{prefix}{int(diff)} vs Opponents"

    # --- METRIC CALCULATIONS ---
    # 1. Goals
    goals_esp = int(spain_df['goals'].sum()+1)
    goals_opp = int(opp_df['goals'].sum())
    
    # 2. Assists
    assists_esp = int(spain_df['assists'].sum())
    assists_opp = int(opp_df['assists'].sum())
    
    # 3. Attempts
    attempts_esp = int(spain_df['attempt_at_goal'].sum())
    attempts_opp = int(opp_df['attempt_at_goal'].sum())
    
    # 4. Target
    target_esp = int(spain_df['attempt_at_goal_on_target'].sum())
    target_opp = int(opp_df['attempt_at_goal_on_target'].sum())
    
    # 5. Conversion Rate
    conv_rate_esp = (goals_esp / attempts_esp * 100) if attempts_esp > 0 else 0.0
    conv_rate_opp = (goals_opp / attempts_opp * 100) if attempts_opp > 0 else 0.0
    
    # 6. xG
    xg_esp = float(spain_df['xg'].sum())
    xg_opp = float(opp_df['xg'].sum())
    
    # 7. xG Efficiency
    xg_eff_esp = (goals_esp / xg_esp) if xg_esp > 0 else 0.0
    xg_eff_opp = (goals_opp / xg_opp) if xg_opp > 0 else 0.0
    
    # 8. Corners
    corners_esp = int(spain_df['corners'].sum())
    corners_opp = int(opp_df['corners'].sum())

    # --- RENDER THE 2x4 GRID ---
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Goals", f"{goals_esp}", delta=calculate_delta(goals_esp, goals_opp))
    with col2:
        st.metric("Assists", f"{assists_esp}", delta=calculate_delta(assists_esp, assists_opp))
    with col3:
        st.metric("Attempts at Goal", f"{attempts_esp}", delta=calculate_delta(attempts_esp, attempts_opp))
    with col4:
        st.metric("Attempts on Target", f"{target_esp}", delta=calculate_delta(target_esp, target_opp))
        
    st.write("") # Vertical spacing
        
    col5, col6, col7, col8 = st.columns(4)
    with col5:
        st.metric("Goal Conv. Rate", f"{conv_rate_esp:.1f}%", delta=calculate_delta(conv_rate_esp, conv_rate_opp, is_rate=True))
    with col6:
        st.metric("xG", f"{xg_esp:.2f}", delta=calculate_delta(xg_esp, xg_opp, is_float=True))
    with col7:
        st.metric("xG Efficiency", f"{xg_eff_esp:.1f}%", delta=calculate_delta(xg_eff_esp, xg_eff_opp, is_rate=True))
    with col8:
        st.metric("Corners", f"{corners_esp}", delta=calculate_delta(corners_esp, corners_opp))


# 5. Build out Tab 2: Distribution Statistics
with tab2:
    st.write("") # Vertical spacing
            
    # --- SAFE DIVISION HELPER ---
    def safe_div(numerator, denominator):
        return (numerator / denominator * 100) if denominator > 0 else 0.0

    # --- METRIC CALCULATIONS ---
    # 1. Passes
    passes_esp = int(spain_df['passes'].sum())
    passes_opp = int(opp_df['passes'].sum())
    
    # 2. Passes Completed
    passes_comp_esp = int(spain_df['passes_completed'].sum())
    passes_comp_opp = int(opp_df['passes_completed'].sum())
    
    # 3. Passing Accuracy %
    pass_acc_esp = safe_div(passes_comp_esp, passes_esp)
    pass_acc_opp = safe_div(passes_comp_opp, passes_opp)
    
    # 4. Crosses
    crosses_esp = int(spain_df['crosses'].sum())
    crosses_opp = int(opp_df['crosses'].sum())
    
    # 5. Crossing Accuracy %
    crosses_comp_esp = int(spain_df['crosses_completed'].sum())
    crosses_comp_opp = int(opp_df['crosses_completed'].sum())
    cross_acc_esp = safe_div(crosses_comp_esp, crosses_esp)
    cross_acc_opp = safe_div(crosses_comp_opp, crosses_opp)
    
    # 6. Defensive Linebreaks Attempted
    dlb_att_esp = int(spain_df['linebreaks_attempted_defensive_line'].sum())
    dlb_att_opp = int(opp_df['linebreaks_attempted_defensive_line'].sum())
    
    # 7. Defensive Linebreaks Accuracy %
    dlb_comp_esp = int(spain_df['linebreaks_attempted_defensive_line_completed'].sum())
    dlb_comp_opp = int(opp_df['linebreaks_attempted_defensive_line_completed'].sum())
    dlb_acc_esp = safe_div(dlb_comp_esp, dlb_att_esp)
    dlb_acc_opp = safe_div(dlb_comp_opp, dlb_att_opp)
    
    # 8. Switches of Play Accuracy %
    sw_att_esp = int(spain_df['attempted_switches_of_play'].sum())
    sw_att_opp = int(opp_df['attempted_switches_of_play'].sum())
    sw_comp_esp = int(spain_df['completed_switches_of_play'].sum())
    sw_comp_opp = int(opp_df['completed_switches_of_play'].sum())
    sw_acc_esp = safe_div(sw_comp_esp, sw_att_esp)
    sw_acc_opp = safe_div(sw_comp_opp, sw_att_opp)

    # --- RENDER THE 2x4 GRID ---
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Passes", f"{passes_esp}", delta=calculate_delta(passes_esp, passes_opp))
    with col2:
        st.metric("Passes Completed", f"{passes_comp_esp}", delta=calculate_delta(passes_comp_esp, passes_comp_opp))
    with col3:
        st.metric("Passing Accuracy", f"{pass_acc_esp:.1f}%", delta=calculate_delta(pass_acc_esp, pass_acc_opp, is_rate=True))
    with col4:
        st.metric("Switches of Play Acc.", f"{sw_acc_esp:.1f}%", delta=calculate_delta(sw_acc_esp, sw_acc_opp, is_rate=True))
        
    st.write("") # Vertical spacing
        
    col5, col6, col7, col8 = st.columns(4)
    with col5:
        st.metric("Crosses", f"{crosses_esp}", delta=calculate_delta(crosses_esp, crosses_opp))
    with col6:
        st.metric("Crossing Accuracy", f"{cross_acc_esp:.1f}%", delta=calculate_delta(cross_acc_esp, cross_acc_opp, is_rate=True))
    with col7:
        st.metric("Def. Linebreaks Att.", f"{dlb_att_esp}", delta=calculate_delta(dlb_att_esp, dlb_att_opp))
    with col8:
        st.metric("Def. Linebreaks Acc.", f"{dlb_acc_esp:.1f}%", delta=calculate_delta(dlb_acc_esp, dlb_acc_opp, is_rate=True))

# 6. Build out Tab 3: Defending Statistics
with tab3:
    st.write("") # Vertical spacing

    # --- METRIC CALCULATIONS ---
    # 1. Goals Conceded (Spain's conceded goals = Opponent's scored goals)
    goals_conc_esp = int(opp_df['goals'].sum())
    goals_conc_opp = int(spain_df['goals'].sum())
    
    # 2. Forced Turnovers
    forced_turn_esp = int(spain_df['forced_turnovers'].sum())
    forced_turn_opp = int(opp_df['forced_turnovers'].sum())
    
    # 3. Defensive Pressures Applied
    def_press_esp = int(spain_df['defensive_pressures_applied'].sum())
    def_press_opp = int(opp_df['defensive_pressures_applied'].sum())
    
    # 4. Direct Defensive Pressures Applied
    dir_press_esp = int(spain_df['direct_defensive_pressures_applied'].sum())
    dir_press_opp = int(opp_df['direct_defensive_pressures_applied'].sum())
    
    # 5. Take-ons Completed
    takeons_esp = int(spain_df['take_ons_completed'].sum())
    takeons_opp = int(opp_df['take_ons_completed'].sum())
    
    # 6. Receptions Under Pressure
    rec_press_esp = int(spain_df['receptions_under_pressure'].sum())
    rec_press_opp = int(opp_df['receptions_under_pressure'].sum())
    
    # 7. Receptions In Behind
    rec_behind_esp = int(spain_df['receptions_in_behind'].sum())
    rec_behind_opp = int(opp_df['receptions_in_behind'].sum())
    
    # 8. Offers to Receive
    offers_esp = int(spain_df['offers_to_receive_total'].sum())
    offers_opp = int(opp_df['offers_to_receive_total'].sum())

    # --- RENDER THE 2x4 GRID ---
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        # INVERSE: Conceding fewer goals is good (Negative Delta = Green)
        st.metric("Goals Conceded", f"{goals_conc_esp}", delta=calculate_delta(goals_conc_esp, goals_conc_opp), delta_color="inverse")
    with col2:
        # NORMAL: Forcing more turnovers is good
        st.metric("Forced Turnovers", f"{forced_turn_esp}", delta=calculate_delta(forced_turn_esp, forced_turn_opp))
    with col3:
        # INVERSE: For a possession team, applying LESS pressure means you dominated the ball
        st.metric("Defensive Pressures", f"{def_press_esp}", delta=calculate_delta(def_press_esp, def_press_opp), delta_color="inverse")
    with col4:
        # INVERSE: Same logic as above
        st.metric("Direct Def. Pressures", f"{dir_press_esp}", delta=calculate_delta(dir_press_esp, dir_press_opp), delta_color="inverse")
        
    st.write("") # Vertical spacing
        
    col5, col6, col7, col8 = st.columns(4)
    with col5:
        st.metric("Take-ons Completed", f"{takeons_esp}", delta=calculate_delta(takeons_esp, takeons_opp))
    with col6:
        st.metric("Receptions Under Press.", f"{rec_press_esp}", delta=calculate_delta(rec_press_esp, rec_press_opp))
    with col7:
        st.metric("Receptions In Behind", f"{rec_behind_esp}", delta=calculate_delta(rec_behind_esp, rec_behind_opp))
    with col8:
        st.metric("Offers to Receive", f"{offers_esp}", delta=calculate_delta(offers_esp, offers_opp))

# 7. Build out Tab 4: Discipline Statistics
with tab4:
    st.write("") # Vertical spacing
    
    # --- METRIC CALCULATIONS ---
    # 1. Fouls Against (Fouls committed by Spain)
    fouls_against_esp = int(spain_df['fouls_against'].sum())
    fouls_against_opp = int(opp_df['fouls_against'].sum())
    
    # 2. Fouls For (Fouls won by Spain)
    fouls_for_esp = int(spain_df['fouls_for'].sum())
    fouls_for_opp = int(opp_df['fouls_for'].sum())
    
    # 3. Offsides (Times caught offside)
    offsides_esp = int(spain_df['offsides'].sum())
    offsides_opp = int(opp_df['offsides'].sum())
    
    # 4. Yellow Cards
    yellow_esp = int(spain_df['yellow_cards'].sum())
    yellow_opp = int(opp_df['yellow_cards'].sum())
    
    # 5. Indirect Red Cards (Second yellow card resulting in a red)
    ind_red_esp = int(spain_df['indirect_red_cards'].sum())
    ind_red_opp = int(opp_df['indirect_red_cards'].sum())

    # 6. Direct Red Cards
    red_esp = int(spain_df['red_cards'].sum())
    red_opp = int(opp_df['red_cards'].sum())

    # --- RENDER THE 2x3 GRID ---
    col1, col2, col3 = st.columns(3)
    with col1:
        # INVERSE: Committing fewer fouls is a positive outcome (Negative Delta = Green)
        st.metric("Fouls Against", f"{fouls_against_esp}", delta=calculate_delta(fouls_against_esp, fouls_against_opp), delta_color="inverse")
    with col2:
        # NORMAL: Winning more fouls is a positive outcome (Positive Delta = Green)
        st.metric("Fouls For", f"{fouls_for_esp}", delta=calculate_delta(fouls_for_esp, fouls_for_opp))
    with col3:
        # INVERSE: Getting caught offside fewer times is a positive outcome
        st.metric("Offsides", f"{offsides_esp}", delta=calculate_delta(offsides_esp, offsides_opp), delta_color="inverse")
        
    st.write("") # Vertical spacing
        
    col4, col5, col6 = st.columns(3)
    with col4:
        # INVERSE: Fewer yellow cards is a positive outcome
        st.metric("Yellow Cards", f"{yellow_esp}", delta=calculate_delta(yellow_esp, yellow_opp), delta_color="inverse")
    with col5:
        # INVERSE: Fewer indirect reds is a positive outcome
        st.metric("Indirect Red Cards", f"{ind_red_esp}", delta=calculate_delta(ind_red_esp, ind_red_opp), delta_color="inverse")
    with col6:
        # INVERSE: Fewer direct reds is a positive outcome
        st.metric("Red Cards", f"{red_esp}", delta=calculate_delta(red_esp, red_opp), delta_color="inverse")

st.divider()

# --- OVERVIEW PAGE: MATCH-BY-MATCH COMPARATIVE TRENDS ---
st.subheader("⚽ Quantifying the Campaign: Spain’s Performance Trajectory")
st.markdown("Analyze Spain's performance directly against their opponents across every stage of the tournament.")

# 1. Filter Spain's data and get chronological match IDs
match_ids = sorted(spain_df['match_id'].unique())

# 2. Map match stages & opponent names (matching the reference sequence)
match_stages = [
    "vs Cape Verde",
    "vs Saudi Arabia",
    "vs Uruguay",
    "vs Austria",
    "vs Portugal",
    "vs Belgium",
    "vs France",
    "vs Argentina"
]

# 3. Helper function for safe percentage division
def safe_pct(numerator, denominator):
    return (numerator / denominator * 100) if denominator > 0 else 0.0

# 4. Calculate metrics for BOTH Spain and Opponent per match
trend_data = []

for i, m_id in enumerate(match_ids):
    m_esp = spain_df[spain_df['match_id'] == m_id]
    m_opp = df[(df['match_id'] == m_id) & (df['team_name'] != 'ESP')]
    stage_label = match_stages[i]
    
    # --- METRIC CALCULATIONS (ESP vs OPP) ---
    
    # 1. xG
    esp_xg = m_esp['xg'].sum()
    opp_xg = m_opp['xg'].sum()
    
    # 2. xG Efficiency %
    esp_xg_eff = (m_esp['goals'].sum() / esp_xg) if esp_xg > 0 else 0.0
    opp_xg_eff = (m_opp['goals'].sum() / opp_xg) if opp_xg > 0 else 0.0
    
    # 3. Pass-Based Possession %
    esp_passes = m_esp['passes'].sum()
    opp_passes = m_opp['passes'].sum()
    total_passes = esp_passes + opp_passes
    esp_poss = safe_pct(esp_passes, total_passes)
    opp_poss = safe_pct(opp_passes, total_passes)
    
    # 4. Passing Accuracy %
    esp_pass_acc = safe_pct(m_esp['passes_completed'].sum(), esp_passes)
    opp_pass_acc = safe_pct(m_opp['passes_completed'].sum(), opp_passes)
    
    # 5. Crossing Accuracy %
    esp_cross_acc = safe_pct(m_esp['crosses_completed'].sum(), m_esp['crosses'].sum())
    opp_cross_acc = safe_pct(m_opp['crosses_completed'].sum(), m_opp['crosses'].sum())
    
    # 6. Line-Breaking Efficiency %
    esp_lb_eff = safe_pct(m_esp['linebreaks_attempted_completed'].sum(), m_esp['linebreaks_attempted'].sum())
    opp_lb_eff = safe_pct(m_opp['linebreaks_attempted_completed'].sum(), m_opp['linebreaks_attempted'].sum())
    
    # 7. Press-Resistance Passing %
    esp_press_res = safe_pct(m_esp['distributions_completed_under_pressure'].sum(), m_esp['distributions_under_pressure'].sum())
    opp_press_res = safe_pct(m_opp['distributions_completed_under_pressure'].sum(), m_opp['distributions_under_pressure'].sum())
    
    # 8. Shot Accuracy %
    esp_shot_acc = safe_pct(m_esp['attempt_at_goal_on_target'].sum(), m_esp['attempt_at_goal'].sum())
    opp_shot_acc = safe_pct(m_opp['attempt_at_goal_on_target'].sum(), m_opp['attempt_at_goal'].sum())
    
    trend_data.append({
        "Match_Stage": stage_label,
        "xG_ESP": esp_xg, "xG_OPP": opp_xg,
        "xG Efficiency %_ESP": esp_xg_eff, "xG Efficiency %_OPP": opp_xg_eff,
        "Pass-Based Possession %_ESP": esp_poss, "Pass-Based Possession %_OPP": opp_poss,
        "Passing Accuracy %_ESP": esp_pass_acc, "Passing Accuracy %_OPP": opp_pass_acc,
        "Crossing Accuracy %_ESP": esp_cross_acc, "Crossing Accuracy %_OPP": opp_cross_acc,
        "Line-Breaking Efficiency %_ESP": esp_lb_eff, "Line-Breaking Efficiency %_OPP": opp_lb_eff,
        "Press-Resistance Passing %_ESP": esp_press_res, "Press-Resistance Passing %_OPP": opp_press_res,
        "Shot Accuracy %_ESP": esp_shot_acc, "Shot Accuracy %_OPP": opp_shot_acc
    })

trend_df = pd.DataFrame(trend_data)

# 5. Metric Selection Dropdown
metric_options = [
    "xG",
    "xG Efficiency %",
    "Pass-Based Possession %",
    "Passing Accuracy %",
    "Crossing Accuracy %",
    "Line-Breaking Efficiency %",
    "Press-Resistance Passing %",
    "Shot Accuracy %"
]

st.write("")

# Using Streamlit's native segmented control
selected_metric = st.segmented_control(
    "Select a KPI to Compare:", 
    options=metric_options,
    default="Pass-Based Possession %" # Sets the default active segment
)

# Extract specific columns for selected metric
esp_series = trend_df[f"{selected_metric}_ESP"]
opp_series = trend_df[f"{selected_metric}_OPP"]
diff_series = esp_series - opp_series

# Format units for tooltip (whether percentage or raw numbers)
is_percentage = "%" in selected_metric
unit = "%" if is_percentage else ""

# Prepare hover custom data string for the unified tooltip
customdata = []
for esp_v, opp_v, diff_v in zip(esp_series, opp_series, diff_series):
    sign = "+" if diff_v > 0 else ""
    diff_str = f"{sign}{diff_v:.1f}{unit}"
    customdata.append([esp_v, opp_v, diff_str])


# 6. Plotly Comparative Area/Line Chart
fig = go.Figure()

# --- TRACE 1: SPAIN (Red Line + Area Fill) ---
fig.add_trace(go.Scatter(
    x=trend_df['Match_Stage'],
    y=esp_series,
    mode='lines+markers+text',
    name='Spain',
    text=esp_series.round(1).astype(str) + unit,
    textposition='top center',
    textfont=dict(color='#d62728', size=14, weight='bold'),
    line=dict(color='#d62728', width=3), # Spain Red
    marker=dict(size=8, color='#d62728'),
    fill='tozeroy',
    fillcolor='rgba(214, 39, 40, 0.08)', # Subtle pink/red tint
    customdata=customdata,
    hovertemplate=(
        "<b>Spain:</b> %{customdata[0]:.1f}" + unit + "<br>" +
        "<b>Opponent:</b> %{customdata[1]:.1f}" + unit + "<br>" +
        "<b>Net Delta:</b> %{customdata[2]}<extra></extra>"
    )
))

# --- TRACE 2: OPPONENT (Blue Line) ---
fig.add_trace(go.Scatter(
    x=trend_df['Match_Stage'],
    y=opp_series,
    mode='lines+markers+text',
    name='Opponent',
    text=opp_series.round(1).astype(str) + unit,
    textposition='bottom center',
    textfont=dict(color='#505B73', size=14, weight='bold'),
    line=dict(color='#505B73', width=3, dash='solid'), # Opponent Blue
    marker=dict(size=8, color='#505B73'),
    hoverinfo='skip'
))

# --- CHART LAYOUT STYLING ---
max_val = max(esp_series.max(), opp_series.max())

fig.update_layout(
    title=dict(
        text=f"Match-by-Match Breakdown: <b>{selected_metric}</b>",
        font=dict(size=18, family="Arial")
    ),
    plot_bgcolor='#F5F5F5',
    paper_bgcolor='#F5F5F5',
    hovermode="x unified", # Combines both traces into one clean hover card
    hoverlabel=dict(
        bgcolor="white",
        font_size=12,
        font_family="Arial"
    ),
    legend=dict(
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),
    xaxis=dict(
        showgrid=True, 
        gridcolor='#F5F5F5', 
        tickangle=0,
        tickfont=dict(size=14, color="black")
    ),
    yaxis=dict(
        showticklabels=False,
        showgrid=True, 
        gridcolor='#F5F5F5',
        title=f"<b>{selected_metric}</b>",
        range=[0, max_val * 1.25] # Padding for text labels
    ),
    margin=dict(t=80, b=60, l=40, r=40)
)

st.plotly_chart(fig, use_container_width=True)

st.divider()

# --- OVERVIEW PAGE: DEFENSIVE QUADRANT ANALYSIS ---
st.subheader("🛡️ Tactical Suffocation: Opponent Quadrant Analysis")
st.markdown("Analyze Spain's defensive masterclass by tracking how completely they neutralized the opposition's output. **The target zone for Spain is the Bottom-Left (Total Suffocation).**")

st.write("")

# 1. Setup the Segmented Control for the 4 Concepts
quadrant_options = [
    "Progression Denial Analysis",
    "Threat Neutralization Analysis",
    "The Territory Trap Analysis",
    "The Passing Paralysis"
]

selected_quadrant = st.segmented_control(
    "Select Tactical Opponent Metrics:", 
    options=quadrant_options,
    default="Progression Denial Analysis"
)

# Failsafe for unselected state
if not selected_quadrant:
    selected_quadrant = "Progression Denial Analysis"

# 2. Helper function for safe percentage division
def safe_pct(numerator, denominator):
    return (numerator / denominator * 100) if denominator > 0 else 0.0

# # 3. Data Extraction: Get Opponent data per match
# match_ids = sorted(spain_df['match_id'].unique())

# Naming conventions tailored for opponent plotting
opponent_labels = [
    "Cape Verde", "Saudi Arabia", "Uruguay", 
    "Austria", "Portugal", "Belgium", 
    "France", "Argentina"
]

quad_data = []

for i, m_id in enumerate(match_ids):
    # Isolate ONLY the opponent's data for this specific match
    m_opp = df[(df['match_id'] == m_id) & (df['team_name'] != 'ESP')]
    opp_name = opponent_labels[i]
    
    # Concept 1: Control vs. Penetration
    opp_dist_comp_up = m_opp['distributions_completed_under_pressure'].sum()
    opp_dist_up = m_opp['distributions_under_pressure'].sum()
    press_res = safe_pct(opp_dist_comp_up, opp_dist_up)
    
    opp_lb_comp = m_opp['linebreaks_attempted_completed'].sum()
    opp_lb_att = m_opp['linebreaks_attempted'].sum()
    lb_eff = safe_pct(opp_lb_comp, opp_lb_att)
    
    # Concept 2: Dominance vs. Lethality
    opp_xg = m_opp['xg'].sum()
    opp_shots_ot = m_opp['attempt_at_goal_on_target'].sum()
    opp_shots = m_opp['attempt_at_goal'].sum()
    shot_acc = safe_pct(opp_shots_ot, opp_shots)
    
    # Concept 3: Territory vs. Threat (Using .get() as a failsafe for column names)
    # If 'entries_into_final_third' is named slightly differently in your set, adjust it here.
    opp_entries = m_opp.get('entries_into_final_third', m_opp['passes_completed']).sum() 
    opp_threat = opp_shots
    
    # Concept 4: Passing Purpose
    opp_passes_comp = m_opp['passes_completed'].sum()
    opp_lb_comp_total = m_opp['linebreaks_attempted_completed'].sum()
    
    quad_data.append({
        "Opponent": opp_name,
        "Press-Resistance %": press_res,
        "Line-Breaking %": lb_eff,
        "xG Allowed": opp_xg,
        "Shot Accuracy %": shot_acc,
        "Opponent Passes Completed": opp_entries,
        "Attempts at Goal": opp_threat,
        "Passes Completed": opp_passes_comp,
        "Linebreaks Completed": opp_lb_comp_total
    })

quad_df = pd.DataFrame(quad_data)

# 4. Configuration Dictionary for dynamic axis swapping & quadrant storytelling
quad_config = {
    "Progression Denial Analysis": {
        "x": "Press-Resistance %", "y": "Line-Breaking %",
        "q1": "<b>Failed Press</b><br>(Opponent Resisted & Penetrated)", 
        "q2": "<b>Direct Threat</b><br>(Opponent Broke Lines Quickly)",
        "q3": "<b>Sterile Opponent</b><br>(High Resistance, No Penetration)", 
        "q4": "<b>Total Suffocation</b><br>(No Resistance, No Penetration)"
    },
    "Threat Neutralization Analysis": {
        "x": "xG Allowed", "y": "Shot Accuracy %",
        "q1": "<b>High Threat</b><br>(High xG, High Accuracy)", 
        "q2": "<b>Smash & Grab</b><br>(Low xG, High Accuracy)",
        "q3": "<b>Wasteful</b><br>(High xG, Poor Finishing)", 
        "q4": "<b>Complete Shutout</b><br>(Low xG, Poor Finishing)"
    },
    "The Territory Trap Analysis": {
        "x": "Opponent Passes Completed", "y": "Attempts at Goal",
        "q1": "<b>Under Siege</b><br>(High Territory, Constant Shots)", 
        "q2": "<b>Lethal Counters</b><br>(Low Territory, Frequent Shots)",
        "q3": "<b>Containment</b><br>(High Territory, Blocked/No Shots)", 
        "q4": "<b>Midfield Dominance</b><br>(Denied Territory, Denied Shots)"
    },
    "The Passing Paralysis": {
        "x": "Passes Completed", "y": "Linebreaks Completed",
        "q1": "<b>Opponent Dictated</b><br>(High Volume, High Progression)", 
        "q2": "<b>Direct & Incisive</b><br>(Low Volume, High Progression)",
        "q3": "<b>Harmless Circulation</b><br>(High Volume, Zero Progression)", 
        "q4": "<b>Possession Denial</b><br>(Denied Ball, Denied Progression)"
    }
}

cfg = quad_config[selected_quadrant]
x_col, y_col = cfg["x"], cfg["y"]

# Calculate medians to draw the quadrant crosshairs
x_mid = quad_df[x_col].mean()
y_mid = quad_df[y_col].mean()

# 5. Plotly Scatter Chart Generation

# 1. Dictionary mapping opponent labels to flag emojis
flag_emojis = {
    "Cape Verde": "🇨🇻",
    "Saudi Arabia": "🇸🇦",
    "Uruguay": "🇺🇾",
    "Austria": "🇦🇹",
    "Portugal": "🇵🇹",
    "Belgium": "🇧🇪",
    "France": "🇫🇷",
    "Argentina": "🇦🇷"
}

# 2. Combine Flag Emoji and Label (using <br> for a clean line break)
quad_df['Display_Text'] = quad_df['Opponent'].apply(
    lambda name: f"{flag_emojis.get(name, '')}<br><b>{name}</b>"
)

# 3. Plotly Scatter Chart Generation
fig = go.Figure()

fig.add_trace(go.Scatter(
    x=quad_df[x_col],
    y=quad_df[y_col],
    mode='text',
    text=quad_df['Display_Text'],
    textposition='top center',
    textfont=dict(size=15), # Adjust size to scale both emoji and label
    hovertemplate="<b>%{text}</b><br>" + x_col + ": %{x:.1f}<br>" + y_col + ": %{y:.1f}<extra></extra>"
))


# Draw Quadrant Crosshairs (Dashed lines at the means)
fig.add_hline(y=y_mid, line_dash="dash", line_color="#505B73", opacity=0.8)
fig.add_vline(x=x_mid, line_dash="dash", line_color="#505B73", opacity=0.8)

# Add background text annotations for the 4 quadrants using paper coordinates 
# (This keeps them locked into the corners regardless of zooming or data scale)
annotations = [
    dict(x=0.98, y=0.98, text=cfg['q1'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#d62728"), xanchor="right", yanchor="top", opacity=0.7), # Red (Danger)
    dict(x=0.02, y=0.98, text=cfg['q2'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#ff7f0e"), xanchor="left", yanchor="top", opacity=0.7), # Orange (Warning)
    dict(x=0.98, y=0.02, text=cfg['q3'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#7f7f7f"), xanchor="right", yanchor="bottom", opacity=0.7), # Gray (Neutral/Safe)
    dict(x=0.02, y=0.02, text=cfg['q4'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#2ca02c"), xanchor="left", yanchor="bottom", opacity=0.7)  # Green (Target)
]

# Chart Layout Styling
fig.update_layout(
    title=dict(text=f"Opponents Performance Breakdown: {selected_quadrant}", font=dict(size=18)),
    xaxis_title=x_col,
    yaxis_title=y_col,
    height=600,
    plot_bgcolor='#F5F5F5', # Very subtle off-white background
    paper_bgcolor='#F5F5F5',
    annotations=annotations,
    hoverlabel=dict(
        bgcolor="white",
        font_size=12,
        font_family="Arial"
    ),
    margin=dict(t=60, b=60, l=60, r=60),
    # Add 15% padding to axes to ensure text labels don't get cut off at the edges
    xaxis=dict(range=[quad_df[x_col].min() * 0.85, quad_df[x_col].max() * 1.15], showgrid=False,title=dict(font=dict(size=15, color="black"))),
    yaxis=dict(range=[quad_df[y_col].min() * 0.85, quad_df[y_col].max() * 1.15], showgrid=False,title=dict(font=dict(size=15, color="black")))
)

st.plotly_chart(fig, use_container_width=True)

st.divider()