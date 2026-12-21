import streamlit as st
import pandas as pd
import plotly.express as px

# Page Configuration
st.set_page_config(
    page_title="OTT & Movie Watching Preferences - Live Dashboard",
    page_icon="🎬",
    layout="wide"
)

# Custom Dark Cinema Theme CSS
st.markdown("""
    <style>
    .stApp { background-color: #0F172A; color: #F8FAFC; }
    div[data-testid="stMetric"] {
        background-color: #1E293B;
        border: 1px solid #334155;
        padding: 15px 20px;
        border-radius: 12px;
    }
    h1, h2, h3, p, span, label, div { color: #F8FAFC !important; }
    div[data-testid="stMetricLabel"] { color: #94A3B8 !important; font-size: 14px; }
    div[data-testid="stMetricValue"] { color: #F8FAFC !important; font-size: 32px; font-weight: bold; }
    </style>
""", unsafe_allow_html=True)

# Fetch Live Data from Google Sheets (Zero Cache for Real-Time Updates)
@st.cache_data(ttl=5)
def load_live_data():
    sheet_id = "1LSp32VGPMO77nd3dy3O7mYKj3CaNOchA-p2s8UaV4Lk"
    base_domain = "docs." + "google." + "com"
    url = f"https://{base_domain}/spreadsheets/d/{sheet_id}/export?format=csv"
    df = pd.read_csv(url)
    df = df.iloc[:, :9]
    
    df.columns = [
        'Timestamp', 'Full_Name', 'Age_Group', 'City', 
        'Favorite_Genre', 'Top_OTT', 'Monthly_Spend', 
        'Weekly_Hours', 'Preference'
    ]
    df['Full_Name'] = df['Full_Name'].str.strip().str.title()
    df['City'] = df['City'].str.strip().str.title()
    df['Weekly_Hours'] = pd.to_numeric(df['Weekly_Hours'], errors='coerce')
    
    def watch_category(hours):
        if hours <= 3:
            return "Casual Viewer"
        elif hours <= 7:
            return "Regular Viewer"
        else:
            return "Binge Watcher"
            
    df['Viewer_Type'] = df['Weekly_Hours'].apply(watch_category)
    df.drop_duplicates(subset=['Full_Name', 'City'], keep='last', inplace=True)
    return df

df = load_live_data()

# Header & City Filter
col_title, col_filter = st.columns([3, 1])
with col_title:
    st.title("🎬 OTT & MOVIE WATCHING PREFERENCES")
    st.caption("Real-Time Live Analytics Dashboard • Powered by Google Forms, Python & Streamlit")

with col_filter:
    cities = ["All"] + sorted(df['City'].dropna().unique().tolist())
    selected_city = st.selectbox("Filter by City", cities)

if selected_city != "All":
    df = df[df['City'] == selected_city]

# Top 3 KPI Cards
kpi1, kpi2, kpi3 = st.columns(3)
total_resp = len(df)
avg_hours = round(df['Weekly_Hours'].mean(), 2) if total_resp > 0 else 0
top_ott = df['Top_OTT'].mode()[0] if total_resp > 0 else "N/A"

kpi1.metric("Total Responses", total_resp)
kpi2.metric("Avg Weekly Watch Time (Hrs)", avg_hours)
kpi3.metric("Most Preferred OTT", top_ott)

st.markdown("---")

# Row 1 Charts
c1, c2 = st.columns(2)

with c1:
    ott_counts = df['Top_OTT'].value_counts().reset_index()
    ott_counts.columns = ['Top_OTT', 'Count']
    fig1 = px.pie(
        ott_counts, values='Count', names='Top_OTT', hole=0.5,
        title="Market Share by OTT Platform",
        color_discrete_sequence=['#E50914', '#38BDF8', '#F59E0B', '#10B981', '#A855F7']
    )
    fig1.update_layout(paper_bgcolor='#1E293B', plot_bgcolor='#1E293B', font_color='#F8FAFC')
    st.plotly_chart(fig1, use_container_width=True)

with c2:
    genre_counts = df['Favorite_Genre'].value_counts().reset_index()
    genre_counts.columns = ['Favorite_Genre', 'Count']
    fig2 = px.bar(
        genre_counts, x='Count', y='Favorite_Genre', orientation='h',
        title="Favorite Movie Genre", text='Count',
        color_discrete_sequence=['#E50914']
    )
    fig2.update_layout(
        paper_bgcolor='#1E293B', plot_bgcolor='#1E293B', font_color='#F8FAFC',
        yaxis={'categoryorder': 'total ascending'}
    )
    st.plotly_chart(fig2, use_container_width=True)

# Row 2 Charts
c3, c4 = st.columns(2)

with c3:
    age_viewer = df.groupby(['Age_Group', 'Viewer_Type']).size().reset_index(name='Count')
    fig3 = px.bar(
        age_viewer, x='Age_Group', y='Count', color='Viewer_Type',
        title="Viewer Type by Age Group", barmode='stack',
        color_discrete_map={'Casual Viewer': '#10B981', 'Regular Viewer': '#38BDF8', 'Binge Watcher': '#F59E0B'}
    )
    fig3.update_layout(paper_bgcolor='#1E293B', plot_bgcolor='#1E293B', font_color='#F8FAFC')
    st.plotly_chart(fig3, use_container_width=True)

with c4:
    pref_counts = df['Preference'].value_counts().reset_index()
    pref_counts.columns = ['Preference', 'Count']
    fig4 = px.bar(
        pref_counts, x='Count', y='Preference', orientation='h',
        title="Theatre vs OTT Preference", text='Count',
        color_discrete_sequence=['#38BDF8']
    )
    fig4.update_layout(
        paper_bgcolor='#1E293B', plot_bgcolor='#1E293B', font_color='#F8FAFC',
        yaxis={'categoryorder': 'total ascending'}
    )
    st.plotly_chart(fig4, use_container_width=True)
