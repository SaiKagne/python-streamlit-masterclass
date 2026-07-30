import streamlit as st

# Configure the app layout to use full screen width
st.set_page_config(
    page_title="Spain WC 2026",
    page_icon="🇪🇸",
    layout="wide"  # <--- Expands the layout to full width
)

# Place this at the very top of your sidebar script/layout
st.logo("images/WC26_Logo.png",size="large")

# --- CUSTOM CSS FOR METRIC CARDS ---
st.markdown("""
<style>
    /* 1. Metric Container / Card Styling */
    [data-testid="stMetric"] {
        background-color: #F5F5F5 !important;       /* Clean white background */
        border: 1px solid #E0E0E0 !important;       /* Subtle gray border */
        border-top: 4px solid #505B73 !important;   /* FIFA color top accent line */
        border-radius: 8px !important;              /* Rounded corners */
        padding: 15px 20px !important;              /* Inner spacing */
        box-shadow: 0 4px 6px rgba(0,0,0,0.04) !important; /* Soft premium shadow */
    }

    /* 2. Metric Label (The title above the number) */
    [data-testid="stMetricLabel"] {
        font-size: 15px !important;
        font-weight: 500 !important;
        color: #757575 !important;                  /* Professional dark gray */
        text-transform: capitalize !important;       /* Makes it look like a dashboard label */
        letter-spacing: 0.5px !important;
    }

    /* 3. Metric Value (The main large number) */
    [data-testid="stMetricValue"] {
        font-size: 30px !important;
        font-weight: 800 !important;
        color: #212121 !important;                  /* High-contrast near black */
    }

    /* 4. Metric Delta (The smaller up/down indicator if you use it) */
    [data-testid="stMetricDelta"] {
        font-size: 14px !important;
        font-weight: 500 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- CUSTOM CSS FOR SIDEBAR NAVIGATION ---
st.markdown("""
<style>
    /* 1. Add spacing between each page link in the sidebar */
    [data-testid="stSidebarNav"] li {
        margin-bottom: 14px !important;     /* Increases distance between links */
    }

    /* 2. Target the font size and weight of the page names */
    [data-testid="stSidebarNav"] span {
        font-size: 16px !important;         /* Larger, more readable text */
        font-weight: 600 !important;        /* Semi-bold for a cleaner look */
        letter-spacing: 0.5px !important;
    }

    /* 3. Style the ACTIVE page to stand out with the Spain Red theme */
    [data-testid="stSidebarNav"] a[aria-current="page"] span {
        color: #F5F5F5 !important;          /* White for active page */
        font-weight: 800 !important;        /* Extra bold for active page */
    }

    /* 4. Optional: Clean up the hover effect for inactive pages */
    [data-testid="stSidebarNav"] a:hover span {
        color: #F5F5F5 !important;
        opacity: 0.8;
    }
</style>
""", unsafe_allow_html=True)


# Define the pages using the modern Streamlit API
overview = st.Page("pages/Overview.py", title="Overview", icon="🏆")
match_report = st.Page("pages/Match_Report.py", title="Match Report", icon="📋")
physical_perf = st.Page("pages/Physical_Performance.py", title="Physical Performance", icon="⚡")

# Initialize the router
pg = st.navigation([overview, match_report, physical_perf])

st.sidebar.markdown("<br>" * 17, unsafe_allow_html=True) # Pushes it to the bottom
st.sidebar.caption("Developed by: [Saiprasad Kagne](https://www.linkedin.com/in/saiprasad-kagne/)")
st.sidebar.caption("Check out: [AthlyticZ Masterclasses](https://athlyticz.com/masterclass?am_id=saiprasad3723)")

# Run the selected page
pg.run()
