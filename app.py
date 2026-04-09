import streamlit as st
import pandas as pd
import plotly.express as px
import base64
import os
from collections import Counter
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
from wordcloud import WordCloud, STOPWORDS
from textblob import TextBlob

# --- Page Configuration ---
st.set_page_config(
    page_title="Netflix Insights Studio",
    page_icon="🍿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Background Image ---
def add_bg_from_local(image_name):
    if os.path.exists(image_name):
        with open(image_name, "rb") as f:
            encoded_string = base64.b64encode(f.read()).decode()
        ext = image_name.split('.')[-1]
        st.markdown(
            f"""
            <style>
            .stApp {{
                background: linear-gradient(rgba(15, 15, 15, 0.85), rgba(15, 15, 15, 0.85)), url(data:image/{ext};base64,{encoded_string});
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                color: #ffffff;
            }}
            [data-testid="stHeader"] {{
                background-color: transparent;
            }}
            </style>
            """,
            unsafe_allow_html=True
        )
        return True
    return False

if not add_bg_from_local("image.webp"):
    if not add_bg_from_local("background.png"):
        add_bg_from_local("background.jpg")

# --- Custom CSS for Netflix Theme ---
st.markdown("""
<style>
    /* Typography */
    @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;600;800&display=swap');
    
    html, body, select, input, textarea, button {
        font-family: 'Inter', sans-serif;
    }
    
    .stApp { color: #ffffff; }

    /* Title */
    .netflix-title {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 4rem;
        color: #E50914;
        text-align: center;
        letter-spacing: 2px;
        margin-bottom: 0.5rem;
    }
    .netflix-subtitle {
        text-align: center;
        color: #b3b3b3;
        font-size: 1rem;
        letter-spacing: 3px;
        text-transform: uppercase;
        margin-bottom: 2rem;
    }

    /* Section Headers */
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
        background-color: rgba(229, 9, 20, 0.1);
        border: 1px solid rgba(229, 9, 20, 0.3);
        border-radius: 12px;
        padding: 1.5rem;
        text-align: center;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .metric-container:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 20px rgba(229, 9, 20, 0.2);
        background-color: rgba(229, 9, 20, 0.15);
    }
    .metric-value {
        font-size: 3rem;
        font-weight: 800;
        color: #ffffff;
        line-height: 1.2;
    }
    .metric-label {
        font-size: 1rem;
        font-weight: 600;
        color: #b3b3b3;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        margin-top: 5px;
    }
    
    /* Upload Prompt */
    .upload-prompt {
        text-align: center;
        padding: 60px;
        border: 2px dashed rgba(229, 9, 20, 0.4);
        border-radius: 20px;
        margin-top: 50px;
        color: #b3b3b3;
        background: rgba(229, 9, 20, 0.05);
    }
    .upload-prompt h2 { color: #ffffff; font-size: 2rem; }
    
    /* Hide Streamlit default elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Tab Styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        border-bottom: 2px solid rgba(229, 9, 20, 0.3);
    }
    .stTabs [data-baseweb="tab"] {
        color: #b3b3b3;
        font-weight: 600;
        font-size: 1rem;
        padding: 10px 20px;
        border-radius: 8px 8px 0 0;
    }
    .stTabs [aria-selected="true"] {
        background-color: rgba(229, 9, 20, 0.15) !important;
        color: #E50914 !important;
        border-bottom: 3px solid #E50914 !important;
    }
</style>
""", unsafe_allow_html=True)

# --- App Header ---
st.markdown('<div class="netflix-title">NETFLIX INSIGHTS STUDIO</div>', unsafe_allow_html=True)
st.markdown('<div class="netflix-subtitle">Enterprise Content Analytics Platform</div>', unsafe_allow_html=True)

# --- Sidebar: Data Ingestion ---
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg", width=150)
    st.markdown("<br>", unsafe_allow_html=True)
    st.header("Data Ingestion")
    st.caption("Securely upload the `netflix_titles.csv` payload to initialize the analytics engine.")
    uploaded_file = st.file_uploader("Select CSV Dataset", type=["csv"])

    st.markdown("---")
    st.markdown("### System Overview")
    st.markdown(
        "This enterprise-grade analytics dashboard provides comprehensive telemetry and strategic insights "
        "into the global Netflix content catalog, delivering actionable intelligence on content typologies, "
        "historical release trajectories, and international production footprints."
    )

# =============================================
# --- MAIN LOGIC (File Uploaded) ---
# =============================================
if uploaded_file is not None:

    # --- Data Loading and Cleaning ---
    @st.cache_data
    def load_data(file):
        df = pd.read_csv(file)
        df.dropna(subset=['type', 'release_year', 'rating', 'country', 'duration'], inplace=True)
        df['primary_country'] = df['country'].apply(lambda x: str(x).split(',')[0].strip())
        return df

    try:
        df_raw = load_data(uploaded_file)
    except Exception as e:
        st.error(f"Error loading dataset: {e}")
        st.stop()

    # --- Sidebar: Interactive Filters ---
    st.sidebar.markdown("---")
    st.sidebar.header("🎛️ Interactive Filters")
    st.sidebar.caption("All charts and metrics update dynamically.")

    min_year = int(df_raw['release_year'].min())
    max_year = int(df_raw['release_year'].max())
    selected_years = st.sidebar.slider("Release Year Range", min_year, max_year, (min_year, max_year))

    type_options = sorted(df_raw['type'].dropna().unique().tolist())
    selected_types = st.sidebar.multiselect("Content Type", options=type_options, default=type_options)

    rating_options = sorted(df_raw['rating'].dropna().unique().tolist())
    selected_ratings = st.sidebar.multiselect("Audience Rating", options=rating_options, default=rating_options)

    # Apply filters
    df = df_raw[
        (df_raw['release_year'] >= selected_years[0]) &
        (df_raw['release_year'] <= selected_years[1]) &
        (df_raw['type'].isin(selected_types if selected_types else type_options)) &
        (df_raw['rating'].isin(selected_ratings if selected_ratings else rating_options))
    ]

    if df.empty:
        st.warning("⚠️ No data matches your current filter selection. Please broaden your filters.")
        st.stop()

    # --- Chart Config ---
    chart_config = {
        'plot_bgcolor': 'rgba(0,0,0,0)',
        'paper_bgcolor': 'rgba(0,0,0,0)',
        'font': dict(color='white', family='Inter'),
    }

    # =============================================
    # TABS
    # =============================================
    tab1, tab2, tab3 = st.tabs(["📊 Main Dashboard", "🎬 Cast & Director Intelligence", "🧠 Semantic Analysis"])

    # ─────────────────────────────────────────────
    # TAB 1 — MAIN DASHBOARD
    # ─────────────────────────────────────────────
    with tab1:
        total_titles = len(df)
        total_movies = len(df[df['type'] == 'Movie'])
        total_tv_shows = len(df[df['type'] == 'TV Show'])
        top_country = df['primary_country'].value_counts().index[0] if not df.empty else "N/A"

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

        # Row 1 Charts
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown('<div class="netflix-header">Distribution of Content Type</div>', unsafe_allow_html=True)
            type_counts = df['type'].value_counts().reset_index()
            type_counts.columns = ['type', 'count']
            fig1 = px.pie(type_counts, values='count', names='type',
                          color='type', color_discrete_map={'Movie': '#E50914', 'TV Show': '#564d4d'},
                          hole=0.6)
            fig1.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10), showlegend=True)
            fig1.update_traces(textposition='inside', textinfo='percent+label',
                               hovertemplate='%{label}: %{value}<extra></extra>')
            st.plotly_chart(fig1, use_container_width=True)

        with col_c2:
            st.markdown('<div class="netflix-header">Top 10 Content Ratings</div>', unsafe_allow_html=True)
            rating_counts = df['rating'].value_counts().head(10).reset_index()
            rating_counts.columns = ['rating', 'count']
            fig2 = px.bar(rating_counts, x='rating', y='count',
                          color='count', color_continuous_scale=['#564d4d', '#E50914'])
            fig2.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10),
                               showlegend=False, xaxis_title="", yaxis_title="Number of Titles")
            fig2.update_coloraxes(showscale=False)
            fig2.update_traces(hovertemplate='Rating: %{x}<br>Count: %{y}<extra></extra>')
            st.plotly_chart(fig2, use_container_width=True)

        # Row 2 Charts
        st.markdown("<br>", unsafe_allow_html=True)
        col_c3, col_c4 = st.columns(2)
        with col_c3:
            st.markdown('<div class="netflix-header">Content Release Trend (2000–Present)</div>', unsafe_allow_html=True)
            recent_years = df[df['release_year'] >= 2000]
            if not recent_years.empty:
                release_counts = recent_years.groupby(['release_year', 'type']).size().reset_index(name='count')
                fig3 = px.area(release_counts, x='release_year', y='count', color='type',
                               color_discrete_map={'Movie': '#E50914', 'TV Show': '#ffffff'})
                fig3.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10),
                                   xaxis_title="", yaxis_title="Releases per Year", hovermode='x unified')
                fig3.update_traces(mode='lines', line=dict(width=3))
                st.plotly_chart(fig3, use_container_width=True)
            else:
                st.info("No data from 2000 onwards in current filter selection.")

        with col_c4:
            st.markdown('<div class="netflix-header">Top 10 Content-Producing Countries</div>', unsafe_allow_html=True)
            country_count = df['primary_country'].value_counts().head(10).reset_index()
            country_count.columns = ['primary_country', 'count']
            country_count = country_count.sort_values(by='count', ascending=True)
            fig4 = px.bar(country_count, y='primary_country', x='count', orientation='h',
                          color='count', color_continuous_scale=['#564d4d', '#E50914'])
            fig4.update_layout(**chart_config, margin=dict(t=30, b=30, l=10, r=10),
                               showlegend=False, xaxis_title="Number of Titles", yaxis_title="")
            fig4.update_coloraxes(showscale=False)
            fig4.update_traces(hovertemplate='%{y}<br>Titles: %{x}<extra></extra>')
            st.plotly_chart(fig4, use_container_width=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="netflix-header">Raw Dataset Explorer</div>', unsafe_allow_html=True)
        with st.expander("Click to expand and explore the raw dataset"):
            st.dataframe(df, use_container_width=True, height=400)

    # ─────────────────────────────────────────────
    # TAB 2 — CAST & DIRECTOR INTELLIGENCE
    # ─────────────────────────────────────────────
    with tab2:
        st.markdown("<br>", unsafe_allow_html=True)

        # --- Helper: parse comma-separated string columns ---
        def parse_list_column(series):
            all_names = []
            for entry in series.dropna():
                names = [n.strip() for n in str(entry).split(',') if n.strip() and n.strip().lower() != 'nan']
                all_names.extend(names)
            return Counter(all_names)

        col_d1, col_d2 = st.columns(2)

        # --- Top Directors ---
        with col_d1:
            st.markdown('<div class="netflix-header">🎥 Top Directors by Output</div>', unsafe_allow_html=True)
            st.caption("Directors ranked by total number of titles on the platform, based on current filters.")
            if 'director' in df.columns:
                director_counts = parse_list_column(df['director'])
                if director_counts:
                    top_directors = pd.DataFrame(director_counts.most_common(12), columns=['Director', 'Titles'])
                    top_directors = top_directors.sort_values('Titles', ascending=True)
                    fig_d = px.bar(top_directors, y='Director', x='Titles', orientation='h',
                                   color='Titles', color_continuous_scale=['#564d4d', '#E50914'])
                    fig_d.update_layout(**chart_config, margin=dict(t=20, b=20, l=10, r=10),
                                        showlegend=False, xaxis_title="Number of Titles", yaxis_title="")
                    fig_d.update_coloraxes(showscale=False)
                    fig_d.update_traces(hovertemplate='%{y}<br>Titles: %{x}<extra></extra>')
                    st.plotly_chart(fig_d, use_container_width=True)
                else:
                    st.info("No director data available for the current filter selection.")
            else:
                st.warning("Dataset does not contain a 'director' column.")

        # --- Star Power (Top Actors) ---
        with col_d2:
            st.markdown('<div class="netflix-header">⭐ Star Power — Top Actors</div>', unsafe_allow_html=True)
            st.caption("Most frequently appearing actors, indicating platform-wide star presence.")
            if 'cast' in df.columns:
                cast_counts = parse_list_column(df['cast'])
                if cast_counts:
                    top_actors = pd.DataFrame(cast_counts.most_common(12), columns=['Actor', 'Appearances'])
                    top_actors = top_actors.sort_values('Appearances', ascending=True)
                    fig_a = px.bar(top_actors, y='Actor', x='Appearances', orientation='h',
                                   color='Appearances', color_continuous_scale=['#564d4d', '#E50914'])
                    fig_a.update_layout(**chart_config, margin=dict(t=20, b=20, l=10, r=10),
                                        showlegend=False, xaxis_title="Number of Appearances", yaxis_title="")
                    fig_a.update_coloraxes(showscale=False)
                    fig_a.update_traces(hovertemplate='%{y}<br>Appearances: %{x}<extra></extra>')
                    st.plotly_chart(fig_a, use_container_width=True)
                else:
                    st.info("No cast data available for the current filter selection.")
            else:
                st.warning("Dataset does not contain a 'cast' column.")

        # --- Collaboration Synergy Table ---
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<div class="netflix-header">🤝 Director–Actor Collaboration Synergy</div>', unsafe_allow_html=True)
        st.caption("Pairings of directors and actors who have collaborated most frequently on Netflix titles.")

        if 'director' in df.columns and 'cast' in df.columns:
            collab_records = []
            for _, row in df[['director', 'cast', 'title']].dropna().iterrows():
                directors = [d.strip() for d in str(row['director']).split(',') if d.strip()]
                actors = [a.strip() for a in str(row['cast']).split(',') if a.strip()]
                for d in directors:
                    for a in actors[:3]:  # top 3 billed actors per title
                        collab_records.append({'Director': d, 'Actor': a})

            if collab_records:
                collab_df = pd.DataFrame(collab_records)
                collab_counts = collab_df.groupby(['Director', 'Actor']).size().reset_index(name='Collaborations')
                collab_top = collab_counts[collab_counts['Collaborations'] > 1].sort_values('Collaborations', ascending=False).head(20)

                if not collab_top.empty:
                    fig_collab = px.bar(
                        collab_top, x='Collaborations', y='Director',
                        color='Actor', orientation='h',
                        color_discrete_sequence=px.colors.sequential.Reds_r,
                        hover_data=['Actor', 'Collaborations']
                    )
                    fig_collab.update_layout(**chart_config, margin=dict(t=20, b=20, l=10, r=10),
                                             legend=dict(orientation='v', x=1.02),
                                             xaxis_title="Number of Collaborations", yaxis_title="")
                    st.plotly_chart(fig_collab, use_container_width=True)
                else:
                    st.info("Not enough recurring collaborations found within the current filter selection.")
            else:
                st.info("No collaboration data available.")
        else:
            st.warning("Dataset must contain both 'director' and 'cast' columns.")

    # ─────────────────────────────────────────────
    # TAB 3 — SEMANTIC ANALYSIS
    # ─────────────────────────────────────────────
    with tab3:
        st.markdown("<br>", unsafe_allow_html=True)

        descriptions = df['description'].dropna() if 'description' in df.columns else pd.Series([], dtype=str)

        if descriptions.empty:
            st.warning("No 'description' column found in the dataset.")
        else:
            col_s1, col_s2 = st.columns(2)

            # --- Word Cloud ---
            with col_s1:
                st.markdown('<div class="netflix-header">☁️ Thematic Word Cloud</div>', unsafe_allow_html=True)
                st.caption("Most frequent themes extracted from Netflix synopses — larger words appear more often.")

                custom_stopwords = set(STOPWORDS)
                custom_stopwords.update([
                    'film', 'series', 'story', 'one', 'life', 'new', 'find', 'must',
                    'two', 'man', 'woman', 'world', 'takes', 'set', 'get', 'also',
                    'use', 'come', 'back', 'make', 'take', 'show', 'movie', 'will',
                    'love', 'family', 'day', 'young', 'old', 'never', 'even', 'way'
                ])

                text_corpus = " ".join(descriptions.tolist())

                # Netflix red colormap
                def netflix_color_func(word, font_size, position, orientation, random_state=None, **kwargs):
                    red_shades = ['#E50914', '#FF1A1A', '#CC0000', '#FF4D4D', '#FF6666', '#FFAAAA', '#FFFFFF']
                    import random
                    return random.choice(red_shades)

                wc = WordCloud(
                    width=800, height=500,
                    background_color='black',
                    stopwords=custom_stopwords,
                    color_func=netflix_color_func,
                    max_words=120,
                    prefer_horizontal=0.85,
                    min_font_size=10
                ).generate(text_corpus)

                fig_wc, ax_wc = plt.subplots(figsize=(10, 6))
                ax_wc.imshow(wc, interpolation='bilinear')
                ax_wc.axis('off')
                fig_wc.patch.set_facecolor('#0f0f0f')
                st.pyplot(fig_wc)
                plt.close(fig_wc)

            # --- Sentiment Analysis ---
            with col_s2:
                st.markdown('<div class="netflix-header">📡 Content Sentiment Analysis</div>', unsafe_allow_html=True)
                st.caption("Each synopsis is scored from -1.0 (very dark/dramatic) to +1.0 (very positive/comedic).")

                with st.spinner("Running NLP sentiment analysis on all descriptions..."):
                    @st.cache_data
                    def compute_sentiment(descriptions_list):
                        sentiments = []
                        for desc in descriptions_list:
                            blob = TextBlob(str(desc))
                            sentiments.append({
                                'polarity': round(blob.sentiment.polarity, 3),
                                'subjectivity': round(blob.sentiment.subjectivity, 3)
                            })
                        return sentiments

                    sentiment_results = compute_sentiment(descriptions.tolist())
                    sentiment_df = pd.DataFrame(sentiment_results)
                    sentiment_df['release_year'] = df['release_year'].values[:len(sentiment_df)]
                    sentiment_df['type'] = df['type'].values[:len(sentiment_df)]
                    sentiment_df['title'] = df['title'].values[:len(sentiment_df)] if 'title' in df.columns else "N/A"

                    # Sentiment category label
                    def label_sentiment(p):
                        if p > 0.2: return "Positive / Comedic 😄"
                        elif p < -0.1: return "Dark / Dramatic 😟"
                        else: return "Neutral / Balanced 😐"

                    sentiment_df['tone'] = sentiment_df['polarity'].apply(label_sentiment)

                    fig_sent = px.scatter(
                        sentiment_df,
                        x='polarity', y='subjectivity',
                        color='type',
                        color_discrete_map={'Movie': '#E50914', 'TV Show': '#ffffff'},
                        hover_data={'title': True, 'tone': True, 'polarity': True, 'subjectivity': True, 'type': False},
                        labels={'polarity': 'Sentiment Polarity', 'subjectivity': 'Subjectivity Score'},
                        opacity=0.7
                    )
                    fig_sent.add_vline(x=0, line_dash="dash", line_color="rgba(255,255,255,0.3)", annotation_text="Neutral")
                    fig_sent.update_layout(**chart_config, margin=dict(t=20, b=20, l=10, r=10),
                                           legend=dict(orientation='h', y=-0.15))
                    fig_sent.update_traces(marker=dict(size=6))
                    st.plotly_chart(fig_sent, use_container_width=True)

            # --- Sentiment Tone Summary ---
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="netflix-header">🎭 Tone Distribution Summary</div>', unsafe_allow_html=True)
            tone_counts = sentiment_df['tone'].value_counts().reset_index()
            tone_counts.columns = ['Tone', 'Count']
            tone_col1, tone_col2, tone_col3 = st.columns(3)
            tone_colors = {"Positive / Comedic 😄": "#4CAF50", "Neutral / Balanced 😐": "#b3b3b3", "Dark / Dramatic 😟": "#E50914"}
            for i, (_, row) in enumerate(tone_counts.iterrows()):
                col_ref = [tone_col1, tone_col2, tone_col3][i % 3]
                clr = tone_colors.get(row['Tone'], '#E50914')
                with col_ref:
                    st.markdown(f'''
                    <div class="metric-container" style="border-color: {clr}33; background-color: {clr}15;">
                        <div class="metric-value" style="color: {clr};">{row["Count"]:,}</div>
                        <div class="metric-label">{row["Tone"]}</div>
                    </div>
                    ''', unsafe_allow_html=True)

            # --- Sentiment trend over years ---
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<div class="netflix-header">📈 Average Sentiment Polarity by Year</div>', unsafe_allow_html=True)
            st.caption("Tracks whether Netflix content has grown more positive or dramatic over the years.")
            yearly_sentiment = sentiment_df.groupby('release_year')['polarity'].mean().reset_index()
            yearly_sentiment.columns = ['Year', 'Avg Polarity']
            fig_trend = px.line(yearly_sentiment, x='Year', y='Avg Polarity',
                                markers=True, color_discrete_sequence=['#E50914'])
            fig_trend.add_hline(y=0, line_dash="dot", line_color="rgba(255,255,255,0.3)", annotation_text="Neutral baseline")
            fig_trend.update_layout(**chart_config, margin=dict(t=20, b=20, l=10, r=10),
                                    yaxis_title="Avg Sentiment Polarity", xaxis_title="Release Year")
            fig_trend.update_traces(line=dict(width=3), marker=dict(size=7))
            st.plotly_chart(fig_trend, use_container_width=True)

# =============================================
# --- NO FILE UPLOADED STATE ---
# =============================================
else:
    st.markdown(
        '''
        <div class="upload-prompt">
            <h2>Awaiting Data Payload</h2>
            <p>Please navigate to the <b>Data Ingestion</b> panel in the sidebar to securely upload the <code>netflix_titles.csv</code> dataset and initialize the analytics engine.</p>
        </div>
        ''', unsafe_allow_html=True
    )