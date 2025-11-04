import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Page configuration
st.set_page_config(
    page_title="Blinkit Data Analysis",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #FF6B00;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and preprocess the data"""
    try:
        df = pd.read_csv('blinkit_data.csv')
        df['order_date'] = pd.to_datetime(df['order_date'])
        df['hour'] = df['order_date'].dt.hour
        df['day_of_week'] = df['order_date'].dt.day_name()
        df['month'] = df['order_date'].dt.month_name()
        return df
    except FileNotFoundError:
        st.error("Data file not found. Please run blinkit_data_generator.py first.")
        return None

def main():
    st.markdown('<h1 class="main-header">🚚 Blinkit Delivery Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Load data
    df = load_data()
    
    if df is None:
        return
    
    # Sidebar
    st.sidebar.title("Filters")
    
    # Date range filter
    min_date = df['order_date'].min()
    max_date = df['order_date'].max()
    
    date_range = st.sidebar.date_input(
        "Select Date Range",
        [min_date.date(), max_date.date()],
        min_value=min_date.date(),
        max_value=max_date.date()
    )
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        df = df[(df['order_date'].dt.date >= start_date) & (df['order_date'].dt.date <= end_date)]
    
    # Category filter
    categories = st.sidebar.multiselect(
        "Select Categories",
        options=df['category'].unique(),
        default=df['category'].unique()
    )
    df = df[df['category'].isin(categories)]
    
    # Zone filter
    zones = st.sidebar.multiselect(
        "Select Zones",
        options=df['zone'].unique(),
        default=df['zone'].unique()
    )
    df = df[df['zone'].isin(zones)]
    
    # Main content
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Orders", f"{len(df):,}")
    
    with col2:
        st.metric("Average Order Value", f"₹{df['order_value'].mean():.2f}")
    
    with col3:
        st.metric("Average Delivery Time", f"{df['delivery_time'].mean():.1f} min")
    
    with col4:
        st.metric("Average Rating", f"{df['customer_rating'].mean():.2f} ⭐")
    
    st.markdown("---")
    
    # Row 1: Key metrics and charts
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Orders by Category")
        category_orders = df['category'].value_counts()
        fig = px.pie(
            values=category_orders.values,
            names=category_orders.index,
            hole=0.4
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Average Delivery Time by Zone")
        zone_delivery = df.groupby('zone')['delivery_time'].mean().sort_values()
        fig = px.bar(
            x=zone_delivery.values,
            y=zone_delivery.index,
            orientation='h',
            color=zone_delivery.values,
            color_continuous_scale='Viridis'
        )
        fig.update_layout(xaxis_title="Average Delivery Time (minutes)")
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 2: Time series analysis
    st.subheader("Order Trends Over Time")
    
    # Daily orders
    daily_orders = df.set_index('order_date').resample('D').size()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=daily_orders.index,
        y=daily_orders.values,
        mode='lines',
        name='Daily Orders',
        line=dict(color='#FF6B00', width=2)
    ))
    
    # 7-day moving average
    moving_avg = daily_orders.rolling(window=7).mean()
    fig.add_trace(go.Scatter(
        x=moving_avg.index,
        y=moving_avg.values,
        mode='lines',
        name='7-Day Moving Average',
        line=dict(color='#2E86AB', width=2, dash='dash')
    ))
    
    fig.update_layout(
        xaxis_title="Date",
        yaxis_title="Number of Orders",
        hovermode='x unified'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # Row 3: Hourly analysis and payment methods
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Orders by Hour of Day")
        hourly_orders = df['hour'].value_counts().sort_index()
        fig = px.bar(
            x=hourly_orders.index,
            y=hourly_orders.values,
            labels={'x': 'Hour of Day', 'y': 'Number of Orders'},
            color=hourly_orders.values,
            color_continuous_scale='thermal'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Payment Method Distribution")
        payment_counts = df['payment_method'].value_counts()
        fig = px.bar(
            x=payment_counts.values,
            y=payment_counts.index,
            orientation='h',
            color=payment_counts.values,
            color_continuous_scale='amp'
        )
        fig.update_layout(xaxis_title="Number of Orders")
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 4: Customer ratings and order value analysis
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Customer Rating Distribution")
        rating_counts = df['customer_rating'].value_counts().sort_index()
        fig = px.bar(
            x=rating_counts.index,
            y=rating_counts.values,
            labels={'x': 'Rating', 'y': 'Number of Orders'},
            color=rating_counts.values,
            color_continuous_scale='viridis'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Order Value Distribution")
        fig = px.histogram(
            df,
            x='order_value',
            nbins=30,
            title="Distribution of Order Values",
            labels={'order_value': 'Order Value (₹)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Row 5: Performance metrics
    st.subheader("Performance Analysis")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        # Peak vs Non-peak performance
        peak_performance = df.groupby('is_peak_hours').agg({
            'delivery_time': 'mean',
            'customer_rating': 'mean',
            'order_value': 'mean'
        }).round(2)
        peak_performance.index = ['Non-Peak', 'Peak']
        st.write("**Peak vs Non-Peak Hours:**")
        st.dataframe(peak_performance)
    
    with col2:
        # Weekend vs Weekday performance
        weekend_performance = df.groupby('is_weekend').agg({
            'delivery_time': 'mean',
            'customer_rating': 'mean',
            'order_value': 'mean'
        }).round(2)
        weekend_performance.index = ['Weekday', 'Weekend']
        st.write("**Weekday vs Weekend:**")
        st.dataframe(weekend_performance)
    
    with col3:
        # Zone performance summary
        zone_summary = df.groupby('zone').agg({
            'order_id': 'count',
            'order_value': 'mean',
            'delivery_time': 'mean',
            'customer_rating': 'mean'
        }).round(2)
        zone_summary.columns = ['Orders', 'Avg Value', 'Avg Time', 'Avg Rating']
        st.write("**Zone Performance Summary:**")
        st.dataframe(zone_summary.head())
    
    # Raw data section
    st.markdown("---")
    st.subheader("Raw Data")
    
    if st.checkbox("Show raw data"):
        st.dataframe(df)
    
    # Download processed data
    csv = df.to_csv(index=False)
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name=f"blinkit_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
        mime="text/csv"
    )

if __name__ == "__main__":
    main()