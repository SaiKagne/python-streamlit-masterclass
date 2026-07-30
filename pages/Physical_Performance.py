import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
from utils.data_loader import load_efi_data

# Load the data
df = load_efi_data()


st.title("🇪🇸 The Engine of Champions: Physical & Movement Dynamics")
st.markdown("An in-depth analysis of the distance, intensity, and explosive movements that drove the team to ultimate success.")

st.divider()

esp_df = df[(df['team_name'] == 'ESP') & (df['time_played'] > 0)]
spain_matches = esp_df['match_id'].unique()
opp_df = df[(df['match_id'].isin(spain_matches)) & (df['team_name'] != 'ESP') & (df['time_played'] > 0)]

# Create the two tabs
tab1, tab2 = st.tabs(["👟 Locomotion & Distance", "🚀 Explosivity & Impact"])

# --- Helper function for aggregations & unit conversions ---
def get_aggregated_value(df, col, agg_type, is_distance=False):
    # Handle the aggregation
    if agg_type == "sum":
        val = df[col].sum()
    elif agg_type == "mean":
        val = df[col].mean()
    elif agg_type == "max":
        val = df[col].max()
    else:
        val = 0
        
    # If it's a distance metric (recorded in meters), convert to Kilometers
    if is_distance:
        val = val / 1000 
        
    return val

# --- TAB 1: LOCOMOTION & DISTANCE (Converted to KM) ---
with tab1:
    # is_dist=True ensures we divide the raw meters by 1000
    locomotion_kpis = [
        {"col": "total_distance", "label": "Total Distance (km)", "agg": "sum", "fmt": "{:.1f}", "is_dist": True},
        {"col": "distance_walking", "label": "Total Walking (km)", "agg": "sum", "fmt": "{:.1f}", "is_dist": True},
        {"col": "distance_jogging", "label": "Total Jogging (km)", "agg": "sum", "fmt": "{:.1f}", "is_dist": True},
        {"col": "distance_high_speed_running", "label": "Total Hi-Speed Running (km)", "agg": "sum", "fmt": "{:.1f}", "is_dist": True},
        {"col": "distance_low_speed_sprinting", "label": "Total Low-Speed Sprinting (km)", "agg": "sum", "fmt": "{:.1f}", "is_dist": True},
        {"col": "distance_high_speed_sprinting", "label": "Total Hi-Speed Sprinting (km)", "agg": "sum", "fmt": "{:.1f}", "is_dist": True}
    ]
    
    t1_row1 = st.columns(3)
    st.write("") 
    t1_row2 = st.columns(3)
    t1_cols = t1_row1 + t1_row2
    
    for idx, kpi in enumerate(locomotion_kpis):
        esp_val = get_aggregated_value(esp_df, kpi["col"], kpi["agg"], kpi["is_dist"])
        opp_val = get_aggregated_value(opp_df, kpi["col"], kpi["agg"], kpi["is_dist"])
        
        delta = esp_val - opp_val
        
        with t1_cols[idx]:
            st.metric(
                label=kpi["label"],
                value=kpi["fmt"].format(esp_val),
                delta=f"{delta:+.1f} km vs Opp",
                delta_color="normal" # Positive = Green (Better), Negative = Red (Worse)
            )

# --- TAB 2: EXPLOSIVITY & IMPACT ---
with tab2:
    # Speeds are already in km/h, no conversion needed
    explosivity_kpis = [
        {"col": "sprints", "label": "Avg Sprints", "agg": "mean", "fmt": "{:.0f}", "is_dist": False},
        {"col": "speed_runs", "label": "Avg Speed Runs", "agg": "mean", "fmt": "{:.0f}", "is_dist": False},
        {"col": "top_speed", "label": "Peak Top Speed (km/h)", "agg": "max", "fmt": "{:.1f}", "is_dist": False},
        {"col": "avg_speed", "label": "Avg Speed (km/h)", "agg": "mean", "fmt": "{:.1f}", "is_dist": False},
        {"col": "number_of_involvements", "label": "Avg Player Involvements", "agg": "mean", "fmt": "{:.0f}", "is_dist": False},
        {"col": "threat", "label": "Avg Threat", "agg": "mean", "fmt": "{:.1f}", "is_dist": False}
    ]
    
    t2_row1 = st.columns(3)
    st.write("") 
    t2_row2 = st.columns(3)
    t2_cols = t2_row1 + t2_row2
    
    for idx, kpi in enumerate(explosivity_kpis):
        esp_val = get_aggregated_value(esp_df, kpi["col"], kpi["agg"], kpi["is_dist"])
        opp_val = get_aggregated_value(opp_df, kpi["col"], kpi["agg"], kpi["is_dist"])
        
        delta = esp_val - opp_val
        
        # Clean formatting for delta units
        unit = " km/h" if kpi["col"].endswith("speed") else ""
        delta_str = f"{int(delta):+d}{unit} vs Opp" if kpi["fmt"] == "{:.0f}" else f"{delta:+.1f}{unit} vs Opp"
            
        with t2_cols[idx]:
            st.metric(
                label=kpi["label"],
                value=kpi["fmt"].format(esp_val),
                delta=delta_str,
                delta_color="normal" # Positive = Green (Better), Negative = Red (Worse)
            )

st.divider()

st.subheader("⚙️ The Mechanics of Victory: Advanced Physical Profiling")
st.markdown("Explore how Spain combined explosive speed, relentless work rate, and tactical threat to overwhelm opponents.")
st.write("")

# --- Player-Level Aggregation ---
player_agg = esp_df.groupby(['player_id', 'player_name']).agg({
    'sprints': 'mean',
    'threat': 'mean',
    'top_speed': 'max', 
    'distance_high_speed_running': 'mean',
    'number_of_possession_sequences': 'mean',
    'number_of_shot_ending_sequences': 'mean',
    'number_of_involvements': 'mean'
}).reset_index()

# Convert high-speed running to km
player_agg['hsr_km'] = player_agg['distance_high_speed_running'] / 1000

# Format Display Text (Bold Name)
player_agg['Display_Text'] = player_agg['player_name'].apply(lambda name: f"<b>{name}</b>")

# Streamlit Segmented control
viz_selection = st.segmented_control(
    "Select a Physical Profile View:",
    options=["The Work-Rate Matrix Performance", "The Velocity Profile Analysis", "The Playmaker's Footprint Breakdown"],
    default="The Work-Rate Matrix Performance"
)

# Helper function to generate the beautifully standardized quadrant scatter plot
def build_quadrant_scatter(df, x_col, y_col, x_title, y_title, chart_title, q_labels, custom_data=None, hover_template=None):
    fig = go.Figure()
    
    # 1. Base Scatter Trace (Red dots + Text)
    scatter_args = dict(
        x=df[x_col],
        y=df[y_col],
        mode='markers+text',
        text=df['Display_Text'],
        textposition='top center',
        textfont=dict(size=13),
        marker=dict(color="#DC241F", size=12, line=dict(width=1, color="white")),
        hovertemplate=hover_template
    )
    
    if custom_data:
        scatter_args['customdata'] = df[custom_data]
        
    fig.add_trace(go.Scatter(**scatter_args))
    
    # 2. Crosshairs (Means)
    x_mid = df[x_col].mean()
    y_mid = df[y_col].mean()
    fig.add_hline(y=y_mid, line_dash="dash", line_color="#505B73", opacity=0.8)
    fig.add_vline(x=x_mid, line_dash="dash", line_color="#505B73", opacity=0.8)
    
    # 3. Quadrant Text Annotations (Locked to corners via paper coords)
    annotations = [
        dict(x=0.98, y=0.98, text=q_labels['q1'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#d62728"), xanchor="right", yanchor="top", opacity=0.7), # Top-Right: Red
        dict(x=0.02, y=0.98, text=q_labels['q2'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#ff7f0e"), xanchor="left", yanchor="top", opacity=0.7), # Top-Left: Orange
        dict(x=0.98, y=0.02, text=q_labels['q3'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#7f7f7f"), xanchor="right", yanchor="bottom", opacity=0.7), # Bottom-Right: Gray
        dict(x=0.02, y=0.02, text=q_labels['q4'], xref="paper", yref="paper", showarrow=False, font=dict(size=14, color="#2ca02c"), xanchor="left", yanchor="bottom", opacity=0.7)  # Bottom-Left: Green
    ]
    
    # 4. Chart Layout Styling (Matching Overview exactly)
    fig.update_layout(
        title=dict(text=chart_title, font=dict(size=18)),
        xaxis_title=x_title,
        yaxis_title=y_title,
        height=600,
        plot_bgcolor='#F5F5F5', 
        paper_bgcolor='#F5F5F5',
        annotations=annotations,
        margin=dict(t=60, b=60, l=60, r=60),
        xaxis=dict(range=[df[x_col].min() * 0.85, df[x_col].max() * 1.15], showgrid=False,title=dict(font=dict(size=15, color="black"))),
        yaxis=dict(range=[df[y_col].min() * 0.85, df[y_col].max() * 1.15], showgrid=False,title=dict(font=dict(size=15, color="black"))),
        # --- PREMIUM TOOLTIP DESIGN ---
        hoverlabel=dict(
            bgcolor="white",
            font_size=14,           # Base font size
            font_family="Arial, sans-serif",
            font_color="gray",     # High contrast text
        )
    )
    
    return fig

# --- 1. The Work-Rate Matrix Performance ---
if viz_selection == "The Work-Rate Matrix Performance":
    fig = build_quadrant_scatter(
        df=player_agg,
        x_col='sprints',
        y_col='threat',
        x_title="Avg Sprints per Match",
        y_title="Avg Tactical Threat",
        chart_title="Work-Rate vs. Threat Output",
        q_labels={
            'q1': "<b>Elite Engines</b><br>(High Sprint, High Threat)",           # Top-Right (High Sprint, High Threat)
            'q2': "<b>Lethal Executioners</b><br>(Low Sprint, High Threat)",     # Top-Left (Low Sprint, High Threat)
            'q3': "<b>Tireless Workers</b><br>(High Sprint, Low Threat)",        # Bottom-Right (High Sprint, Low Threat)
            'q4': "<b>System Anchors</b><br>(Low Sprint, Low Threat)"           # Bottom-Left (Low Sprint, Low Threat)
        },
        # Enhanced Hovertemplate: Larger text for name, icons for metrics, clean line breaks
        hover_template="<span style='font-size:14px;'>%{text}</span><br><br>" +
                       "<b>Avg Sprints:</b> %{x:.1f}<br>" +
                       "<b>Avg Threat:</b> %{y:.2f}<extra></extra>"
    )
    st.plotly_chart(fig, use_container_width=True)

# --- 2. The Velocity Profile Analysis ---
elif viz_selection == "The Velocity Profile Analysis":
    fig = build_quadrant_scatter(
        df=player_agg,
        x_col='top_speed',
        y_col='hsr_km',
        x_title="Peak Top Speed (km/h)",
        y_title="Avg High-Speed Running (km)",
        chart_title="Peak Speed vs. High-Intensity Distance",
        q_labels={
            'q1': "<b>Relentless Sprinters</b><br>(High Top Speed, High Avg Hi-Speed)",    # Top-Right
            'q2': "<b>Endurance Engines</b><br>(Low Top Speed, High Avg Hi-Speed)",       # Top-Left 
            'q3': "<b>Burst Specialists</b><br>(High Top Speed, Low Avg Hi-Speed)",       # Bottom-Right 
            'q4': "<b>Positional Operators</b><br>(Low Top Speed, Low Avg Hi-Speed)"     # Bottom-Left
        },
        hover_template="<span style='font-size:14px;'>%{text}</span><br><br>" +
                       "<b>Peak Speed:</b> %{x:.1f} km/h<br>" +
                       "<b>Avg Hi-Speed:</b> %{y:.2f} km<br>"
    )
    st.plotly_chart(fig, use_container_width=True)

# --- 3. The Playmaker's Footprint Breakdown ---
elif viz_selection == "The Playmaker's Footprint Breakdown":
    fig = build_quadrant_scatter(
        df=player_agg,
        x_col='number_of_possession_sequences',
        y_col='number_of_shot_ending_sequences',
        x_title="Avg Possession Sequences",
        y_title="Avg Shot-Ending Sequences",
        chart_title="Possession Build-Up vs. Final Third Impact",
        q_labels={
            'q1': "<b>Complete Orchestrators</b><br>(High Possession Seq, High Shot-Ending Seq)",  # Top-Right
            'q2': "<b>Direct Finishers</b><br>(Low Possession Seq, High Shot-Ending Seq)",        # Top-Left
            'q3': "<b>Deep-Lying Dictators</b><br>(High Possession Seq, Low Shot-Ending Seq)",    # Bottom-Right
            'q4': "<b>Supporting Cast</b><br>(Low Possession Seq, Low Shot-Ending Seq)"          # Bottom-Left
        },
        hover_template="<span style='font-size:14px;'>%{text}</span><br><br>" +
                       "<b>Possession Seq:</b> %{x:.1f}<br>" +
                       "<b>Shot-Ending Seq:</b> %{y:.2f}<br>"
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

st.subheader("🏆 Physical & Movement Breakdown: MVPs")
st.markdown("Recognizing the ultimate engines of the Spanish squad. Top performers across key physical and tactical metrics for the entire tournament.")
st.write("")

# --- MVP Data Aggregation ---
# Summing the values for the entire tournament per player
mvp_agg = esp_df.groupby(['player_id', 'player_name']).agg({
    'total_distance': 'sum',
    'distance_high_speed_running': 'sum',
    'distance_high_speed_sprinting': 'sum',
    'sprints': 'sum',
    'speed_runs': 'sum',
    'number_of_involvements': 'sum'
}).reset_index()

# Convert required distance metrics to kilometers
mvp_agg['distance_km'] = mvp_agg['total_distance'] / 1000
mvp_agg['hsr_km'] = mvp_agg['distance_high_speed_running'] / 1000
mvp_agg['hss_km'] = mvp_agg['distance_high_speed_sprinting'] / 1000

# Dictionary to map the UI selection to the DataFrame column, format, and icon
mvp_metrics = {
    "Total Distance (km)": {"col": "distance_km", "format": ":.2f"},
    "Total Hi-Speed Running (km)": {"col": "hsr_km", "format": ":.2f"},
    "Total Hi-Speed Sprinting (km)": {"col": "hss_km", "format": ":.2f"},
    "Total Sprints": {"col": "sprints", "format": ":.0f"},
    "Total Speed Runs": {"col": "speed_runs", "format": ":.0f"},
    "Total Player Involvements": {"col": "number_of_involvements", "format": ":.0f"}
}

# Streamlit Segmented control for MVP Categories
mvp_selection = st.segmented_control(
    "Select a MVP Category:",
    options=list(mvp_metrics.keys()),
    default="Total Distance (km)"
)

# --- Process Selected MVP Data ---
sel_info = mvp_metrics[mvp_selection]
col_name = sel_info["col"]
val_format = sel_info["format"]

# Calculate the Team Average for the selected metric
team_avg = mvp_agg[col_name].mean()

# Sort ascending for horizontal bar (Plotly draws bottom-to-top, so highest goes last)
top7_df = mvp_agg.sort_values(by=col_name, ascending=True).tail(7).copy()

# Calculate percentage difference vs Team Average for the tooltip
top7_df['diff_avg'] = top7_df[col_name] - team_avg
top7_df['diff_avg_fmt'] = top7_df['diff_avg'].apply(lambda x: f"+{x:.2f}" if x > 0 else f"-{x:.2f}")

# Format the text labels that will sit at the end of the bars
if val_format == ":.0f":
    text_template = "%{x:,.0f}"
else:
    text_template = "%{x:,.2f}"

# --- Build the Horizontal Bar Chart ---
fig_bar = go.Figure()

fig_bar.add_trace(go.Bar(
    y=top7_df['player_name'],
    x=top7_df[col_name],
    orientation='h',
    marker=dict(
        color=top7_df[col_name], # Map color intensity to the metric value
        colorscale=[[0, "#B6BAC2"], [1, "#505B73"]], # Light red to Dark Spain Blue
        showscale=False
    ),
    text=top7_df[col_name],
    texttemplate=text_template,
    textposition='outside', # Places the value at the end of the bar
    textfont=dict(size=14, color="#212121", weight="bold"),
    customdata=top7_df['diff_avg_fmt'],
    # Premium tooltip with percentage vs average
    hovertemplate=f"<span style='font-size:14px;'><b>%{{y}}</b></span><br><br>" +
                  f"<b>{mvp_selection}:</b> %{{x{val_format}}}<br>" +
                  f"<b>vs Team Avg:</b> %{{customdata}}<extra></extra>"
))

# Calculate the maximum value to add 15% padding to the X-axis (prevents text clipping)
max_val = top7_df[col_name].max()

# Format the team average string dynamically for the annotation
avg_str = f"{team_avg:{val_format.replace(':', '')}}"

fig_bar.update_layout(
    height=600,
    plot_bgcolor='#F5F5F5', 
    paper_bgcolor='#F5F5F5',
    margin=dict(t=40, b=40, l=40, r=40),
    yaxis=dict(
        showgrid=False, 
        tickfont=dict(size=14, color="#424242", weight="bold"),
        zeroline=False
    ),
    xaxis=dict(
        range=[0, max_val * 1.15], # 15% head room for the text on the right
        showgrid=True, 
        gridcolor="#F5F5F5", 
        zeroline=False, 
        showticklabels=False # Hide X-axis numbers since we have exact values on the bars
    ),
    hoverlabel=dict(
            bgcolor="white",
            font_size=14,           # Base font size
            font_family="Arial, sans-serif",
            font_color="gray",     # High contrast text
        )
)

# Add Team Average Reference Line
fig_bar.add_vline(
    x=team_avg, 
    line_dash="dash", 
    line_color="#505B73", 
    line_width=2,
    annotation_text=f"Team Avg: {avg_str}", 
    annotation_position="bottom right",
    annotation_font=dict(size=14, color="#595959")
)

st.plotly_chart(fig_bar, use_container_width=True)

st.divider()
