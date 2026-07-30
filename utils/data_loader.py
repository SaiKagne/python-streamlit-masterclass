import pandas as pd
import streamlit as st

@st.cache_data
def load_efi_data():
    """Load and cache the FIFA EFI dataset."""
    df = pd.read_csv("data/spain_wc26.csv")
    return df