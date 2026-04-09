import streamlit as st
import pandas as pd
import plotly.express as px
import os

# --- Page Configuration ---
st.set_page_config(
    page_title="Netflix Data Explorer",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Netflix Theme ---
st.markdown("""
<style>
    /* Main Theme Details */
    .stApp {
        background-color: #141414;
        color: #ffffff;
    }
    
    html, body, [class*="st-"] {
        font-family: 'Inter', sans-serif;
    }
    
    /* Title and Header Typography */
    .netflix-title {
        font-family: 'Arial Black', sans-serif;
        font-size: 3.5rem;
        color: #E50914; /* Netflix Red */
        text-align: center;
        letter-spacing: 2px;
        margin-bottom: 2rem;
    }
    
    .netflix-header {
        font-weight: 800;
        font-size: 1.5rem;
        color: #ffffff;
        border-left: 4px solid #E50914;
        padding-left: 10px;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }

    /* Metric Cards */
    .metric-container {
        background-color: #1a1a1a; 
        border: 1px solid #333;
        border-radius: 8px;
        padding: 1.5rem;
        text-align: center;
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    .metric-container:hover {
        transform: translateY(-5px);
        border-color: #E50914;
    }
    .metric-value {
        font-size: 2.8rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.2;
    }
    .metric-label {
        font-size: 0.9rem;
        font-weight: 600;
        color: #b3b3b3;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-top: 5px;
    }
    
    /* Sidebar styling tweaks */
    [data-testid="stSidebar"] {
        background-color: #000000;
    }
</style>
""", unsafe_allow_html=True)

# --- Data Loading and Cleaning ---
@st.cache_data
def load_data():
    file_path = os.path.join(os.path.dirname(__file__), '..', 'netflix_titles.csv')
    if not os.path.exists(file_path):
        return None
    df = pd.read_csv(file_path)
    df.dropna(subset=['type', 'release_year', 'rating', 'country', 'duration'], inplace=True)
    df['primary_country'] = df['country'].apply(lambda x: str(x).split(',')[0].strip())
    return df

df = load_data()

# --- App Header ---
st.markdown('<div class="netflix-title">NETFLIX CONTENT DASHBOARD</div>', unsafe_allow_html=True)

if df is None:
    st.error("Error: 'netflix_titles.csv' not found. Please ensure it's in the parent directory.")
    st.stop()

# --- Sidebar Filters ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg", width=150)
    st.markdown("<br>", unsafe_allow_html=True)
    st.header("Filters")
    
    type_options = ["All"] + list(df['type'].unique())
    selected_type = st.selectbox("Content Type", options=type_options)
    
    min_year = int(df['release_year'].min())
    max_year = int(df['release_year'].max())
    selected_years = st.slider("Select Release Year Range", min_year, max_year, (1990, max_year))
    
    st.markdown("---")
    st.markdown("### About")
    st.markdown(
        "A professional dashboard providing insights into Netflix's expanding content catalog, "
        "analyzing movies, TV shows, and global production footprints."
    )

# --- Apply Filters ---
filtered_df = df.copy()
if selected_type != "All":
    filtered_df = filtered_df[filtered_df['type'] == selected_type]
filtered_df = filtered_df[(filtered_df['release_year'] >= selected_years[0]) & (filtered_df['release_year'] <= selected_years[1])]

if filtered_df.empty:
    st.warning("No data available for the selected filters.")
    st.stop()

# --- Top Level Metrics ---
total_titles = len(filtered_df)
total_movies = len(filtered_df[filtered_df['type'] == 'Movie'])
total_tv_shows = len(filtered_df[filtered_df['type'] == 'TV Show'])

if not filtered_df['primary_country'].empty:
    top_country = filtered_df['primary_country'].value_counts().index[0]
else:
    top_country = "N/A"

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.markdown(f'''
    <div class="metric-container">
        <div class="metric-value">{total_titles:,}</div>
        <div class="metric-label">Total Titles</div>
    </div>
    ''', unsafe_allow_html=True)
with col2:
    st.markdown(f'''
    <div class="metric-container">
        <div class="metric-value">{total_movies:,}</div>
        <div class="metric-label">Movies</div>
    </div>
    ''', unsafe_allow_html=True)
with col3:
    st.markdown(f'''
    <div class="metric-container">
        <div class="metric-value">{total_tv_shows:,}</div>
        <div class="metric-label">TV Shows</div>
    </div>
    ''', unsafe_allow_html=True)
with col4:
    st.markdown(f'''
    <div class="metric-container">
        <div class="metric-value">{top_country}</div>
        <div class="metric-label">Top Content Origin</div>
    </div>
    ''', unsafe_allow_html=True)

st.markdown("<br><br>", unsafe_allow_html=True)

# --- Visualizations ---
# Global Chart Layout config
chart_config = {
    'plot_bgcolor': 'rgba(0,0,0,0)',
    'paper_bgcolor': 'rgba(0,0,0,0)',
    'font': dict(color='white'),
}

# Row 1
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.markdown('<div class="netflix-header">Distribution of Content Type</div>', unsafe_allow_html=True)
    type_counts = filtered_df['type'].value_counts().reset_index()
    type_counts.columns = ['type', 'count']
    fig1 = px.pie(type_counts, values='count', names='type', 
                 color='type', color_discrete_map={'Movie': '#E50914', 'TV Show': '#564d4d'},
                 hole=0.6)
    fig1.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10), showlegend=True)
    fig1.update_traces(textposition='inside', textinfo='percent+label', hoverinfo='label+percent', hovertemplate='%{label}: %{value} <extra></extra>')
    st.plotly_chart(fig1, use_container_width=True)
    
with col_chart2:
    st.markdown('<div class="netflix-header">Content Release Trend</div>', unsafe_allow_html=True)
    release_counts = filtered_df.groupby(['release_year', 'type']).size().reset_index(name='count')
    # If the user filters to only "Movie", color_discrete_map will still work
    fig2 = px.area(release_counts, x='release_year', y='count', color='type',
                  color_discrete_map={'Movie': '#E50914', 'TV Show': '#ffffff'})
    fig2.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10), 
                       xaxis_title="", yaxis_title="Releases per Year", hovermode='x unified')
    fig2.update_traces(mode='lines', line=dict(width=3))
    st.plotly_chart(fig2, use_container_width=True)

# Row 2
st.markdown("<br>", unsafe_allow_html=True)
col_chart3, col_chart4 = st.columns(2)

with col_chart3:
    st.markdown('<div class="netflix-header">Top 10 Content Ratings</div>', unsafe_allow_html=True)
    rating_counts = filtered_df['rating'].value_counts().head(10).reset_index()
    rating_counts.columns = ['rating', 'count']
    fig3 = px.bar(rating_counts, x='rating', y='count',
                 color='count', color_continuous_scale=['#564d4d', '#E50914'])
    fig3.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10), showlegend=False, 
                       xaxis_title="", yaxis_title="Number of Titles")
    fig3.update_coloraxes(showscale=False)
    fig3.update_traces(hovertemplate='Rating: %{x}<br>Count: %{y} <extra></extra>')
    st.plotly_chart(fig3, use_container_width=True)

with col_chart4:
    st.markdown('<div class="netflix-header">Top 10 Value-Producing Countries</div>', unsafe_allow_html=True)
    country_count = filtered_df['primary_country'].value_counts().head(10).reset_index()
    country_count.columns = ['primary_country', 'count']
    country_count = country_count.sort_values(by='count', ascending=True)
    fig4 = px.bar(country_count, y='primary_country', x='count', orientation='h',
                 color='count', color_continuous_scale=['#564d4d', '#E50914'])
    fig4.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10), showlegend=False,
                       xaxis_title="Number of Titles", yaxis_title="")
    fig4.update_coloraxes(showscale=False)
    fig4.update_traces(hovertemplate='%{y}<br>Titles: %{x} <extra></extra>')
    st.plotly_chart(fig4, use_container_width=True)
    
st.markdown("<br>", unsafe_allow_html=True)

# --- Dataset Preview ---
st.markdown('<div class="netflix-header">Raw Dataset Explorer</div>', unsafe_allow_html=True)
with st.expander("Click to view raw dataset"):
    st.dataframe(
        filtered_df.style.set_properties(**{
            'background-color': '#1E1E1E',
            'color': 'white',
            'border-color': '#333'
        }), 
        use_container_width=True, 
        height=400
    )