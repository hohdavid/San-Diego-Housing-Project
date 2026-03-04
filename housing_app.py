import streamlit as st
import pandas as pd
import requests
from bs4 import BeautifulSoup
import re
import numpy as np
import time 

# Basic page layout
st.set_page_config(page_title="San Diego Housing Tracker", layout="wide")
st.title("🏙️ San Diego Housing Market Analyzer")
st.markdown("Live data scraped directly from Craigslist to identify the best rental values.")

@st.cache_data
def get_data():
    parsed_data = []
    
    # Grab the first 3 pages of results
    for page_start in [0, 120, 240]:
        url = f"https://sandiego.craigslist.org/search/apa?s={page_start}"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Handle different Craigslist class names for search results
        listings = soup.find_all('li', class_='cl-search-result')
        if len(listings) == 0:
            listings = soup.find_all('li', class_='cl-static-search-result')

        for listing in listings:
            title_tag = listing.find('div', class_='title')
            price_tag = listing.find('div', class_='price')
            full_text = listing.text
            
            # Pull SqFt, Beds, and Baths using regex patterns
            sqft_match = re.search(r'(\d+)\s*ft2', full_text)
            sqft = int(sqft_match.group(1)) if sqft_match else None
            
            br_match = re.search(r'(\d+)br', full_text, re.IGNORECASE)
            beds = int(br_match.group(1)) if br_match else None
            
            ba_match = re.search(r'(\d+(?:\.\d+)?)ba', full_text, re.IGNORECASE)
            baths = float(ba_match.group(1)) if ba_match else None
            
            # Try to grab neighborhood from the text in parentheses
            neighborhood = full_text.split('(')[-1].split(')')[0].strip() if '(' in full_text else "San Diego"

            if title_tag and price_tag:
                parsed_data.append({
                    'Apartment': title_tag.text.strip(),
                    'Rent': price_tag.text.strip(),
                    'Beds': beds,
                    'Baths': baths,
                    'Neighborhood': neighborhood,
                    #'SqFt': sqft
                })
        
        # Timer to not get banned on the server
        time.sleep(1)

    df = pd.DataFrame(parsed_data)
    
    # Convert rent strings to integers for math
    df['Rent'] = df['Rent'].str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(int)
    
    # Drop $0 spam and tiny outliers
    df = df[df['Rent'] > 500] 
    return df

# Initialize data and sidebar filters
df = get_data()
st.sidebar.header("Filter Options")

all_neighborhoods = ["All"] + sorted(df['Neighborhood'].unique().tolist())
selected_hood = st.sidebar.selectbox("Select Neighborhood", all_neighborhoods)

max_price = int(df['Rent'].max())
price_range = st.sidebar.slider("Rent Range", 500, max_price, (500, max_price))

# Apply filter logic
filtered_df = df[(df['Rent'] >= price_range[0]) & (df['Rent'] <= price_range[1])]

if selected_hood != "All":
    filtered_df = filtered_df[filtered_df['Neighborhood'] == selected_hood]

# Top level metrics
col1, col2, col3 = st.columns(3)
col1.metric("Listings Found", len(filtered_df))
col2.metric("Avg Rent", f"${int(filtered_df['Rent'].mean())}")
col3.metric("Max Rent", f"${filtered_df['Rent'].max()}")

# Sortable data table
st.subheader("Live Market Data")
st.dataframe(filtered_df.sort_values(by='Rent'), use_container_width=True)

# Bar chart grouped by neighborhood
st.subheader("Average Rent by Neighborhood")
chart_data = filtered_df.groupby('Neighborhood')['Rent'].mean().sort_values(ascending=False)
st.bar_chart(chart_data)