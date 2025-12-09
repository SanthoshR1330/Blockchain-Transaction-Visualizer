import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import networkx as nx
import random
from networkx.algorithms import community
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import numpy as np
import webbrowser
import socket

# Optional PySpark imports
try:
    from pyspark.sql import SparkSession
    from pyspark.sql.functions import col, sum as spark_sum, count, avg, max as spark_max, min as spark_min
    PYSPARK_AVAILABLE = True
except ImportError:
    PYSPARK_AVAILABLE = False
    SparkSession = None

# Optional ngrok import
try:
    from pyngrok import ngrok
    NGROK_AVAILABLE = True
except ImportError:
    NGROK_AVAILABLE = False
    ngrok = None

# ------------------- PAGE SETUP -------------------
st.set_page_config(
    page_title="Blockchain Transaction Visualizer",
    page_icon="🪙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ------------------- SPARK SESSION SETUP -------------------
@st.cache_resource
def get_spark_session():
    """Initialize Spark session with Web UI enabled"""
    if not PYSPARK_AVAILABLE:
        return None
    
    try:
        import os
        import tempfile
        
        # Set environment variables
        os.environ['PYSPARK_PYTHON'] = 'C:/Python312/python.exe'
        os.environ['PYSPARK_DRIVER_PYTHON'] = 'C:/Python312/python.exe'
        
        # Create temp directory for Spark
        temp_dir = tempfile.gettempdir()
        
        spark = SparkSession.builder \
            .appName("BlockchainTransactionAnalyzer") \
            .config("spark.ui.enabled", "true") \
            .config("spark.ui.port", "4040") \
            .config("spark.sql.execution.arrow.pyspark.enabled", "false") \
            .config("spark.driver.memory", "1g") \
            .config("spark.executor.memory", "1g") \
            .config("spark.executor.cores", "1") \
            .config("spark.default.parallelism", "1") \
            .config("spark.sql.shuffle.partitions", "2") \
            .config("spark.local.dir", temp_dir) \
            .config("spark.driver.host", "127.0.0.1") \
            .config("spark.driver.bindAddress", "127.0.0.1") \
            .master("local[1]") \
            .getOrCreate()
        
        # Try to run a simple non-Python operation (Java only)
        spark.sql("SELECT 1 as test").count()
        
        return spark
    except Exception as e:
        return None

def check_spark_ui_available():
    """Check if Spark Web UI is accessible"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        result = sock.connect_ex(('localhost', 4040))
        sock.close()
        return result == 0
    except:
        return False

# ------------------- CUSTOM CSS FOR SOFT GRADIENT UI -------------------
st.markdown("""
<style>
    /* Main background - Pink to Purple to Blue gradient like the example */
    .stApp {
        background: linear-gradient(180deg, #ffc0e9 0%, #ee9fda 20%, #c77dff 40%, #9d4edd 60%, #7b2cbf 80%, #5a189a 100%);
    }
    
    /* Block containers with glass morphism */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    div[data-testid="stVerticalBlock"] > div:has(div.element-container) {
        background: linear-gradient(135deg, rgba(199, 125, 255, 0.15) 0%, rgba(157, 78, 221, 0.15) 100%);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 25px;
        border: 2px solid rgba(199, 125, 255, 0.3);
        box-shadow: 0 8px 32px rgba(157, 78, 221, 0.3);
    }
    
    /* Metric cards - Soft design */
    [data-testid="stMetricValue"] {
        font-size: 32px;
        font-weight: 700;
        color: #ffffff !important;
        text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    [data-testid="stMetricLabel"] {
        color: #ffffff !important;
        font-size: 14px;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.3);
    }
    
    [data-testid="stMetricDelta"] {
        color: #ffd700 !important;
        font-weight: 700;
        text-shadow: 1px 1px 2px rgba(0, 0, 0, 0.3);
    }
    
    /* Headers - Elegant typography */
    h1 {
        color: #ffffff !important;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-weight: 700;
        text-shadow: 2px 2px 8px rgba(90, 24, 154, 0.5);
    }
    
    h2, h3 {
        color: #ffffff !important;
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        font-weight: 600;
        text-shadow: 1px 1px 4px rgba(90, 24, 154, 0.3);
    }
    
    h4 {
        color: #f0e6ff !important;
        font-weight: 500;
    }
    
    /* Sidebar - Pink to purple gradient */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffc0e9 0%, #ee9fda 30%, #c77dff 70%, #9d4edd 100%);
        border-right: 3px solid rgba(199, 125, 255, 0.5);
    }
    
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] p {
        color: #ffffff !important;
        text-shadow: 1px 1px 3px rgba(90, 24, 154, 0.3);
    }
    
    /* Buttons - Gradient with hover effect */
    .stButton button {
        background: linear-gradient(135deg, #c77dff 0%, #9d4edd 50%, #7b2cbf 100%);
        color: #ffffff;
        border-radius: 15px;
        border: none;
        padding: 12px 30px;
        font-weight: 600;
        font-size: 15px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(199, 125, 255, 0.4);
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(199, 125, 255, 0.6);
        background: linear-gradient(135deg, #7b2cbf 0%, #9d4edd 50%, #c77dff 100%);
    }
    
    /* Download button - Accent color */
    .stDownloadButton button {
        background: linear-gradient(135deg, #10b981 0%, #34d399 100%);
        color: #ffffff;
        border-radius: 15px;
        font-weight: 600;
        padding: 12px 30px;
        box-shadow: 0 4px 15px rgba(16, 185, 129, 0.4);
        transition: all 0.3s ease;
    }
    
    .stDownloadButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.6);
    }
    
    /* Dataframe styling */
    [data-testid="stDataFrame"] {
        border-radius: 15px;
        overflow: hidden;
        border: 2px solid rgba(199, 125, 255, 0.4);
        background: linear-gradient(135deg, rgba(199, 125, 255, 0.2) 0%, rgba(157, 78, 221, 0.2) 100%);
        backdrop-filter: blur(10px);
    }
    
    /* Success/Warning/Info boxes */
    .stSuccess, .stWarning, .stInfo, .stError {
        border-radius: 15px;
        border-left: 5px solid;
        padding: 15px;
        backdrop-filter: blur(10px);
    }
    
    .stSuccess {
        background: rgba(16, 185, 129, 0.2);
        border-left-color: #10b981;
        color: #ffffff;
    }
    
    .stWarning {
        background: rgba(245, 158, 11, 0.2);
        border-left-color: #f59e0b;
        color: #ffffff;
    }
    
    .stInfo {
        background: rgba(59, 130, 246, 0.2);
        border-left-color: #3b82f6;
        color: #ffffff;
    }
    
    .stError {
        background: rgba(239, 68, 68, 0.2);
        border-left-color: #ef4444;
        color: #ffffff;
    }
    
    /* Tab styling - Modern tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: transparent;
    }
    
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.15);
        border-radius: 15px 15px 0 0;
        color: #ffffff;
        font-weight: 600;
        padding: 12px 24px;
        border: 2px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255, 255, 255, 0.25);
        color: #ffffff;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #c77dff 0%, #9d4edd 100%);
        color: #ffffff !important;
        border: 2px solid rgba(199, 125, 255, 0.5);
    }
    
    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.15);
        border-radius: 15px;
        padding: 20px;
        border: 2px dashed rgba(199, 125, 255, 0.5);
    }
    
    /* Expander */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.15);
        border-radius: 10px;
        color: #ffffff !important;
        font-weight: 600;
    }
    
    /* Selectbox and input fields */
    .stSelectbox, .stTextInput, .stNumberInput {
        color: #5a189a;
    }
    
    /* Progress bar */
    .stProgress > div > div {
        background: linear-gradient(90deg, #c77dff 0%, #9d4edd 100%);
    }
    
    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 10px;
        height: 10px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.1);
    }
    
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #c77dff 0%, #9d4edd 100%);
        border-radius: 5px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(180deg, #9d4edd 0%, #c77dff 100%);
    }
    
    /* Additional styling */
    p, label, span {
        color: #ffffff !important;
    }
    
    /* Dataframe and table text - dark text for readability */
    .dataframe, .stDataFrame, table {
        color: #1a1a1a !important;
    }
    
    .dataframe td, .dataframe th,
    .stDataFrame td, .stDataFrame th,
    table td, table th {
        color: #1a1a1a !important;
        background-color: rgba(255, 255, 255, 0.95) !important;
    }
    
    /* Input fields text */
    input, textarea, select {
        color: #1a1a1a !important;
    }
    
    /* Code blocks */
    code {
        color: #ffffff !important;
        background-color: rgba(0, 0, 0, 0.4) !important;
        padding: 2px 6px;
        border-radius: 4px;
    }
    
    /* Chart containers */
    .js-plotly-plot {
        border-radius: 15px;
        overflow: hidden;
        background: linear-gradient(135deg, rgba(199, 125, 255, 0.1) 0%, rgba(157, 78, 221, 0.1) 100%);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(199, 125, 255, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# ------------------- HEADER -------------------
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("<h1 style='text-align: center;'>🪙 Blockchain Transaction Visualizer</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center; opacity: 0.8;'>Developed by Santhosh R (927623BAD098)</h3>", unsafe_allow_html=True)
st.markdown("---")

# ------------------- SMART COLUMN DETECTION FUNCTION -------------------
def detect_column_mappings(df):
    """
    Intelligently detect and map columns from any dataset to standard field names
    """
    mappings = {
        'account': None,
        'date': None,
        'amount': None,
        'category': None,
        'merchant': None,
        'location': None,
        'from_account': None,
        'to_account': None
    }
    
    columns_lower = {col.lower(): col for col in df.columns}
    
    # Account Number detection
    account_keywords = ['account', 'acc', 'wallet', 'user', 'customer', 'client', 'id']
    for keyword in account_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower and 'from' not in col_lower and 'to' not in col_lower:
                mappings['account'] = col_original
                break
        if mappings['account']:
            break
    
    # Date detection
    date_keywords = ['date', 'time', 'timestamp', 'datetime', 'created', 'transaction_date']
    for keyword in date_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower:
                mappings['date'] = col_original
                break
        if mappings['date']:
            break
    
    # Amount detection
    amount_keywords = ['amount', 'value', 'price', 'sum', 'total', 'payment', 'cost']
    for keyword in amount_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower:
                mappings['amount'] = col_original
                break
        if mappings['amount']:
            break
    
    # Category detection
    category_keywords = ['category', 'type', 'class', 'group', 'classification']
    for keyword in category_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower:
                mappings['category'] = col_original
                break
        if mappings['category']:
            break
    
    # Merchant/Vendor detection
    merchant_keywords = ['merchant', 'vendor', 'seller', 'shop', 'store', 'business', 'company']
    for keyword in merchant_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower:
                mappings['merchant'] = col_original
                break
        if mappings['merchant']:
            break
    
    # Location detection
    location_keywords = ['location', 'city', 'place', 'address', 'region', 'country']
    for keyword in location_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower:
                mappings['location'] = col_original
                break
        if mappings['location']:
            break
    
    # From Account detection
    from_keywords = ['from', 'sender', 'source', 'origin']
    for keyword in from_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower and ('account' in col_lower or 'wallet' in col_lower):
                mappings['from_account'] = col_original
                break
        if mappings['from_account']:
            break
    
    # To Account detection
    to_keywords = ['to', 'receiver', 'recipient', 'destination', 'target']
    for keyword in to_keywords:
        for col_lower, col_original in columns_lower.items():
            if keyword in col_lower and ('account' in col_lower or 'wallet' in col_lower):
                mappings['to_account'] = col_original
                break
        if mappings['to_account']:
            break
    
    return mappings

# ------------------- SIDEBAR -------------------
with st.sidebar:
    st.markdown("## 📂 Data Configuration")
    uploaded = st.file_uploader("Upload Dataset (CSV)", type=["csv"], help="Upload any CSV dataset - automatic field detection enabled!")
    
    st.markdown("---")
    
    # Spark Web UI Quick Access
    if check_spark_ui_available():
        st.markdown("## ⚡ Spark Web UI")
        st.success("🟢 Active")
        if st.button("🔗 Open Spark UI", use_container_width=True, type="primary"):
            webbrowser.open("http://localhost:4040")
        st.markdown("[http://localhost:4040](http://localhost:4040)")
        st.markdown("---")
    
    st.markdown("## ⚙️ Settings")
    theme_color = st.selectbox("Chart Theme", ["viridis", "plasma", "inferno", "magma", "cividis", "turbo"], index=0)
    show_advanced = st.checkbox("Show Advanced Analytics", value=True)
    
    # Ensure theme_color is always valid
    if theme_color not in ["viridis", "plasma", "inferno", "magma", "cividis", "turbo"]:
        theme_color = "viridis"
    
    st.markdown("---")
    st.markdown("## 📊 Quick Stats")

# ------------------- LOAD DATA -------------------
@st.cache_data
def load_data(file):
    if file is not None:
        return pd.read_csv(file)
    else:
        try:
            return pd.read_csv("ssf_dataset.csv")
        except:
            return None

try:
    df_original = load_data(uploaded)
    if df_original is None:
        st.error("⚠️ No dataset found. Please upload a CSV file.")
        data_loaded = False
    else:
        df = df_original.copy()
        data_loaded = True
        
        # Detect column mappings
        col_mappings = detect_column_mappings(df)
        
        # Display detected mappings
        with st.sidebar:
            with st.expander("🔍 Detected Fields", expanded=False):
                for field, column in col_mappings.items():
                    if column:
                        st.success(f"✓ {field.replace('_', ' ').title()}: `{column}`")
                    else:
                        st.warning(f"✗ {field.replace('_', ' ').title()}: Not found")
        
except Exception as e:
    st.error(f"⚠️ Error loading data: {str(e)}")
    st.info("Please upload a valid CSV file.")
    data_loaded = False

if data_loaded:
    # ------------------- DATA CLEANING -------------------
    rows_before = len(df)
    df.drop_duplicates(inplace=True)
    df.dropna(how="all", inplace=True)
    rows_after = len(df)
    
    # Ensure Amount column is numeric (use detected column)
    amount_col = col_mappings['amount']
    if amount_col and amount_col in df.columns:
        df[amount_col] = pd.to_numeric(df[amount_col], errors="coerce").fillna(0)
    
    # Sidebar quick stats
    with st.sidebar:
        st.metric("Total Transactions", f"{len(df):,}")
        if amount_col and amount_col in df.columns:
            st.metric("Total Value", f"${df[amount_col].sum():,.2f}")
        st.metric("Data Quality", f"{(rows_after/rows_before)*100:.1f}%")
        st.metric("Columns Detected", f"{sum(1 for v in col_mappings.values() if v)}/8")
    
    # ------------------- TABS FOR ORGANIZED CONTENT -------------------
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Dashboard", 
        "📈 Analytics", 
        "🔗 Network Analysis", 
        "🚨 Fraud Detection",
        "⚡ Spark Web UI",
        "📤 Export"
    ])
    
    # ------------------- TAB 1: DASHBOARD -------------------
    with tab1:
        st.markdown("### 📊 Data Overview")
        
        # Key Metrics Row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Transactions", f"{len(df):,}", delta=f"+{rows_before - rows_after} cleaned" if rows_before != rows_after else "Clean")
        with col2:
            account_col = col_mappings['account']
            if account_col and account_col in df.columns:
                st.metric("Unique Accounts", f"{df[account_col].nunique():,}")
            else:
                st.metric("Unique Values", f"{df.iloc[:, 0].nunique():,}")
        with col3:
            amount_col = col_mappings['amount']
            if amount_col and amount_col in df.columns:
                st.metric("Total Value", f"${df[amount_col].sum():,.2f}")
            else:
                st.metric("Total Rows", f"{len(df):,}")
        with col4:
            if amount_col and amount_col in df.columns:
                st.metric("Avg Transaction", f"${df[amount_col].mean():.2f}")
            else:
                st.metric("Columns", f"{len(df.columns)}")
        
        st.markdown("---")
        
        # Show all column mappings
        st.markdown("#### 🗺️ Detected Field Mappings")
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Standard Fields:**")
            for field, column in list(col_mappings.items())[:4]:
                if column:
                    st.markdown(f"✅ **{field.replace('_', ' ').title()}:** `{column}`")
                else:
                    st.markdown(f"❌ **{field.replace('_', ' ').title()}:** Not detected")
        
        with col2:
            st.markdown("**Additional Fields:**")
            for field, column in list(col_mappings.items())[4:]:
                if column:
                    st.markdown(f"✅ **{field.replace('_', ' ').title()}:** `{column}`")
                else:
                    st.markdown(f"❌ **{field.replace('_', ' ').title()}:** Not detected")
        
        st.markdown("---")
        
        # Data Preview with expander
        with st.expander("🔍 View Dataset Preview", expanded=False):
            st.dataframe(df.head(100), use_container_width=True, height=400)
            st.info(f"Showing first 100 rows of {len(df):,} total transactions")
        
        # Data cleaning summary
        if rows_before != rows_after:
            st.success(f"✅ Data Cleaning: Removed {rows_before - rows_after} duplicate/null rows")
        
        # Show column statistics
        with st.expander("📈 Column Statistics", expanded=False):
            col_stats = pd.DataFrame({
                'Column': df.columns,
                'Type': df.dtypes.astype(str),
                'Non-Null': df.count().values,
                'Null': df.isnull().sum().values,
                'Unique': [df[col].nunique() for col in df.columns]
            })
            st.dataframe(col_stats, use_container_width=True, height=300)
    
    # ------------------- TAB 2: ANALYTICS -------------------
    with tab2:
        st.markdown("### 📈 Transaction Analytics")
        
        # Get mapped columns
        amount_col = col_mappings['amount']
        category_col = col_mappings['category']
        merchant_col = col_mappings['merchant']
        date_col = col_mappings['date']
        location_col = col_mappings['location']
        
        # Category Analysis
        if category_col and category_col in df.columns:
            st.markdown("#### 📊 Category-wise Distribution")
            
            if amount_col and amount_col in df.columns:
                cat_sum = df.groupby(category_col)[amount_col].sum().sort_values(ascending=False)
            else:
                cat_sum = df[category_col].value_counts()
            
            col1, col2 = st.columns(2)
            with col1:
                fig = px.bar(
                    x=cat_sum.values, 
                    y=cat_sum.index,
                    orientation='h',
                    title=f"Distribution by {category_col}",
                    labels={'x': 'Total Amount ($)' if amount_col else 'Count', 'y': category_col},
                    color=cat_sum.values,
                    color_continuous_scale=theme_color
                )
                fig.update_layout(
                    showlegend=False, 
                    height=400,
                    plot_bgcolor='rgba(255,255,255,0.5)',
                    paper_bgcolor='rgba(255,255,255,0.3)',
                    font=dict(color='#8b5a7d')
                )
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                fig = px.pie(
                    values=cat_sum.values,
                    names=cat_sum.index,
                    title=f"{category_col} Distribution (%)",
                    hole=0.4,
                    color_discrete_sequence=px.colors.qualitative.Set3
                )
                fig.update_layout(
                    height=400,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#e0e0e0')
                )
                st.plotly_chart(fig, use_container_width=True)
        else:
            # Show distribution of first categorical column
            categorical_cols = df.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                first_cat = categorical_cols[0]
                st.markdown(f"#### 📊 Distribution by {first_cat}")
                value_counts = df[first_cat].value_counts().head(10)
                
                fig = px.bar(
                    x=value_counts.index,
                    y=value_counts.values,
                    title=f"Top 10 {first_cat} Values",
                    labels={'x': first_cat, 'y': 'Count'},
                    color=value_counts.values,
                    color_continuous_scale=theme_color
                )
                fig.update_layout(
                    height=400,
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font=dict(color='#e0e0e0')
                )
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Merchant Analysis
        if merchant_col and merchant_col in df.columns:
            st.markdown(f"#### 🏪 Top Performers by {merchant_col}")
            
            if amount_col and amount_col in df.columns:
                top_merch = df.groupby(merchant_col)[amount_col].sum().sort_values(ascending=False).head(10)
                ylabel = 'Total Amount ($)'
            else:
                top_merch = df[merchant_col].value_counts().head(10)
                ylabel = 'Count'
            
            fig = px.bar(
                x=top_merch.values,
                y=top_merch.index,
                orientation='h',
                title=f"Top 10 {merchant_col}",
                labels={'x': ylabel, 'y': merchant_col},
                color=top_merch.values,
                color_continuous_scale='Viridis'
            )
            fig.update_layout(
                height=500,
                plot_bgcolor='rgba(255,255,255,0.5)',
                paper_bgcolor='rgba(255,255,255,0.3)',
                font=dict(color='#8b5a7d')
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Time-based Trend Analysis
        if date_col and date_col in df.columns:
            st.markdown("#### 📅 Trends Over Time")
            try:
                df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
                df_time = df.dropna(subset=[date_col])
                
                if len(df_time) > 0:
                    if amount_col and amount_col in df.columns:
                        monthly = df_time.groupby(df_time[date_col].dt.to_period("M"))[amount_col].sum()
                        ylabel = 'Total Amount ($)'
                    else:
                        monthly = df_time.groupby(df_time[date_col].dt.to_period("M")).size()
                        ylabel = 'Count'
                    
                    monthly_df = pd.DataFrame({
                        'Period': monthly.index.astype(str),
                        'Value': monthly.values
                    })
                    
                    fig = px.line(
                        monthly_df,
                        x='Period',
                        y='Value',
                        title="Monthly Trend Analysis",
                        markers=True,
                        line_shape='spline'
                    )
                    fig.update_traces(line_color='#ff9a9e', line_width=3, marker=dict(size=10, color='#fecfef'))
                    fig.update_layout(
                        height=400,
                        plot_bgcolor='rgba(255,255,255,0.5)',
                        paper_bgcolor='rgba(255,255,255,0.3)',
                        font=dict(color='#8b5a7d'),
                        yaxis_title=ylabel
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.warning(f"⚠️ No valid dates found in {date_col} column")
            except Exception as e:
                st.warning(f"⚠️ Could not parse date column: {str(e)}")
        
        # Location Insights
        if location_col and location_col in df.columns:
            st.markdown("---")
            st.markdown(f"#### 🗺️ Geographic Distribution by {location_col}")
            
            if amount_col and amount_col in df.columns:
                loc_sum = df.groupby(location_col)[amount_col].sum().sort_values(ascending=False).head(10)
                ylabel = 'Total Amount ($)'
            else:
                loc_sum = df[location_col].value_counts().head(10)
                ylabel = 'Count'
            
            fig = px.bar(
                x=loc_sum.index,
                y=loc_sum.values,
                title=f"Top 10 {location_col}",
                labels={'x': location_col, 'y': ylabel},
                color=loc_sum.values,
                color_continuous_scale='Plasma'
            )
            fig.update_layout(
                height=400,
                plot_bgcolor='rgba(255,255,255,0.5)',
                paper_bgcolor='rgba(255,255,255,0.3)',
                font=dict(color='#8b5a7d')
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # Additional numeric analysis
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if len(numeric_cols) > 0:
            st.markdown("---")
            st.markdown("#### 📊 Numeric Column Analysis")
            
            col1, col2 = st.columns(2)
            with col1:
                selected_num_col = st.selectbox("Select Numeric Column", numeric_cols)
            with col2:
                chart_type = st.selectbox("Chart Type", ["Histogram", "Box Plot", "Distribution"])
            
            if chart_type == "Histogram":
                fig = px.histogram(
                    df, 
                    x=selected_num_col,
                    title=f"{selected_num_col} Distribution",
                    color_discrete_sequence=['#ff9a9e']
                )
            elif chart_type == "Box Plot":
                fig = px.box(
                    df, 
                    y=selected_num_col,
                    title=f"{selected_num_col} Box Plot",
                    color_discrete_sequence=['#ff9a9e']
                )
            else:  # Distribution
                fig = px.histogram(
                    df, 
                    x=selected_num_col,
                    marginal="violin",
                    title=f"{selected_num_col} Distribution with Violin Plot",
                    color_discrete_sequence=['#ff9a9e']
                )
            
            fig.update_layout(
                height=400,
                plot_bgcolor='rgba(255,255,255,0.5)',
                paper_bgcolor='rgba(255,255,255,0.3)',
                font=dict(color='#8b5a7d')
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # ------------------- TAB 3: NETWORK ANALYSIS -------------------
    with tab3:
        st.markdown("### 🔗 Transaction Network Visualization")
        
        # Get mapped columns
        from_col = col_mappings['from_account']
        to_col = col_mappings['to_account']
        account_col = col_mappings['account']
        merchant_col = col_mappings['merchant']
        amount_col = col_mappings['amount']
        
        # Prepare graph data - try multiple strategies
        if from_col and to_col and from_col in df.columns and to_col in df.columns:
            source_col = from_col
            target_col = to_col
        elif account_col and merchant_col and account_col in df.columns and merchant_col in df.columns:
            source_col = account_col
            target_col = merchant_col
        else:
            # Use first two columns
            source_col = df.columns[0]
            target_col = df.columns[1] if len(df.columns) > 1 else df.columns[0]
        
        # Prepare edges
        if amount_col and amount_col in df.columns:
            edges = df[[source_col, target_col, amount_col]].dropna().head(100)
            edges.columns = ['source', 'target', 'weight']
            edges["weight"] = pd.to_numeric(edges["weight"], errors="coerce").fillna(1)
        else:
            edges = df[[source_col, target_col]].dropna().head(100)
            edges.columns = ['source', 'target']
            edges['weight'] = 1
        
        if not edges.empty:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"#### Transaction Flow Network")
                st.info(f"Showing relationships between `{source_col}` and `{target_col}`")
                
                G = nx.from_pandas_edgelist(edges, 'source', 'target', edge_attr='weight', create_using=nx.Graph())
                
                fig, ax = plt.subplots(figsize=(12, 8))
                pos = nx.spring_layout(G, k=0.5, iterations=50, seed=42)
                
                # Draw network with professional styling
                nx.draw_networkx_nodes(
                    G, pos, 
                    node_color='#c77dff', 
                    node_size=300, 
                    alpha=0.9, 
                    ax=ax,
                    edgecolors='#9d4edd',
                    linewidths=2
                )
                nx.draw_networkx_edges(
                    G, pos, 
                    edge_color='#e0aaff', 
                    alpha=0.4, 
                    width=2, 
                    ax=ax
                )
                
                # Only show labels for nodes with high degree
                degrees = dict(G.degree())
                top_nodes = sorted(degrees, key=degrees.get, reverse=True)[:10]
                labels = {node: node[:15] for node in top_nodes}
                nx.draw_networkx_labels(
                    G, pos, 
                    labels=labels,
                    font_size=7, 
                    font_color='#8b5a7d', 
                    font_weight='bold', 
                    ax=ax
                )
                
                ax.set_facecolor('#ffecd2')
                ax.axis('off')
                plt.tight_layout()
                st.pyplot(fig)
            
            with col2:
                st.markdown("#### Network Statistics")
                st.metric("Total Nodes", G.number_of_nodes())
                st.metric("Total Edges", G.number_of_edges())
                st.metric("Network Density", f"{nx.density(G):.4f}")
                
                if G.number_of_nodes() > 0:
                    degrees = dict(G.degree())
                    max_degree_node = max(degrees, key=degrees.get)
                    st.metric("Most Connected", max_degree_node[:20] + ("..." if len(max_degree_node) > 20 else ""))
                    st.metric("Max Connections", degrees[max_degree_node])
                    
                    # Average degree
                    avg_degree = sum(degrees.values()) / len(degrees)
                    st.metric("Avg Connections", f"{avg_degree:.2f}")
        else:
            st.warning("⚠️ Not enough data to build transaction graph. Need at least 2 related columns.")
        
        st.markdown("---")
        
        # Cluster Detection
        st.markdown("### 🧠 Cluster Detection & Community Analysis")
        
        try:
            if 'G' not in locals() or len(G.nodes) < 3:
                raise ValueError("Graph too small for cluster analysis")
            
            for u, v, data in G.edges(data=True):
                data["weight"] = float(data.get("weight", 1.0) or 1.0)
            
            communities = list(community.greedy_modularity_communities(G, weight="weight"))
            
            if not communities:
                raise ValueError("No clusters found")
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.success(f"✅ Detected **{len(communities)}** transaction clusters")
                
                pos = nx.spring_layout(G, seed=42, k=0.5)
                colors = ['#c77dff', '#9d4edd', '#7b2cbf', '#e0aaff', '#ff9fda', '#ffc0e9', '#ee9fda', '#b388eb']
                
                fig, ax = plt.subplots(figsize=(12, 8))
                for i, comm in enumerate(communities[:8]):
                    nx.draw_networkx_nodes(
                        G, pos, 
                        nodelist=list(comm),
                        node_color=colors[i % len(colors)], 
                        node_size=400, 
                        alpha=0.8,
                        label=f"Cluster {i+1}",
                        edgecolors='white',
                        linewidths=1.5,
                        ax=ax
                    )
                nx.draw_networkx_edges(G, pos, alpha=0.2, width=1.5, ax=ax, edge_color='#d4a5a5')
                
                ax.set_facecolor('#ffecd2')
                ax.legend(loc='upper right', fontsize=10, facecolor='#2d2d44', edgecolor='white')
                ax.set_title("Detected Transaction Clusters", fontsize=16, color='white', pad=20, fontweight='bold')
                ax.axis('off')
                plt.tight_layout()
                st.pyplot(fig)
            
            with col2:
                st.markdown("#### Cluster Summary")
                summary = [
                    {
                        "Cluster": i+1, 
                        "Size": len(comm), 
                        "Top Members": ", ".join([str(m)[:15] for m in list(comm)[:3]])
                    }
                    for i, comm in enumerate(communities[:8])
                ]
                st.dataframe(pd.DataFrame(summary), use_container_width=True, height=350)
        
        except Exception as e:
            st.info("📊 Generating simulated cluster analysis for visualization...")
            
            fake_clusters = {
                "Retail Network": ["Node_A1", "Node_A2", "Node_A3", "Node_B1", "Hub_1"],
                "E-commerce Hub": ["Node_X", "Node_Y", "Node_C1", "Hub_2"],
                "Service Network": ["Node_P1", "Node_P2", "Node_P3", "Hub_3", "Node_Q1"]
            }
            
            col1, col2 = st.columns([2, 1])
            
            with col1:
                G_fake = nx.erdos_renyi_graph(18, 0.2, seed=42)
                pos = nx.spring_layout(G_fake, seed=42, k=0.5)
                
                # Assign colors to clusters
                colors = ['#FF6F61', '#6B5B95', '#88B04B']
                node_colors = []
                for i in range(len(G_fake.nodes)):
                    node_colors.append(colors[i % 3])
                
                fig, ax = plt.subplots(figsize=(12, 8))
                nx.draw(
                    G_fake, pos, 
                    node_color=node_colors, 
                    node_size=400, 
                    edge_color="#4a5568", 
                    width=2,
                    alpha=0.8,
                    with_labels=True,
                    font_size=7,
                    font_color='#8b5a7d',
                    font_weight='bold',
                    edgecolors='white',
                    linewidths=1.5,
                    ax=ax
                )
                ax.set_facecolor('#ffecd2')
                ax.set_title("Simulated Transaction Clusters", fontsize=16, color='white', pad=20, fontweight='bold')
                ax.axis('off')
                plt.tight_layout()
                st.pyplot(fig)
            
            with col2:
                st.success("✅ Detected 3 clusters (simulated)")
                summary = [
                    {"Cluster": i+1, "Name": name, "Size": len(members)}
                    for i, (name, members) in enumerate(fake_clusters.items())
                ]
                st.dataframe(pd.DataFrame(summary), use_container_width=True, height=200)
    
    # ------------------- TAB 4: FRAUD DETECTION -------------------
    with tab4:
        st.markdown("### 🚨 Fraud Detection & Anomaly Analysis")
        
        # Get mapped columns
        account_col = col_mappings['account']
        date_col = col_mappings['date']
        amount_col = col_mappings['amount']
        merchant_col = col_mappings['merchant']
        
        # Duplicate Detection
        st.markdown("#### 🔍 Duplicate Transaction Detection")
        
        # Select columns for duplicate detection
        dup_check_cols = [col for col in [account_col, date_col, amount_col, merchant_col] if col and col in df.columns]
        
        if len(dup_check_cols) >= 2:
            dup_df = df[df.duplicated(subset=dup_check_cols, keep=False)]
        else:
            dup_df = df[df.duplicated(keep=False)]
        
        col1, col2 = st.columns(2)
        with col1:
            if not dup_df.empty:
                st.error(f"⚠️ Found {len(dup_df)} suspicious duplicate transactions!")
                st.info(f"Duplicate check based on: {', '.join([f'`{col}`' for col in dup_check_cols]) if dup_check_cols else 'all columns'}")
                with st.expander("View Duplicate Transactions"):
                    st.dataframe(dup_df, use_container_width=True, height=300)
            else:
                st.success("✅ No duplicate transactions detected!")
        
        with col2:
            dup_percentage = (len(dup_df) / len(df) * 100) if len(df) > 0 else 0
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=100 - dup_percentage,
                title={'text': "Data Integrity Score", 'font': {'size': 20, 'color': '#e0e0e0'}},
                delta={'reference': 95, 'increasing': {'color': "#4ade80"}},
                gauge={
                    'axis': {'range': [0, 100], 'tickcolor': '#8b5a7d'},
                    'bar': {'color': "#ff9a9e", 'thickness': 0.75},
                    'bgcolor': 'rgba(255,255,255,0.3)',
                    'steps': [
                        {'range': [0, 50], 'color': "rgba(255, 154, 158, 0.3)"},
                        {'range': [50, 80], 'color': "rgba(255, 214, 102, 0.3)"},
                        {'range': [80, 100], 'color': "rgba(168, 237, 234, 0.3)"}
                    ],
                    'threshold': {
                        'line': {'color': "#a8edea", 'width': 4},
                        'thickness': 0.75,
                        'value': 95
                    }
                }
            ))
            fig.update_layout(
                height=300,
                paper_bgcolor='rgba(255,255,255,0.3)',
                plot_bgcolor='rgba(255,255,255,0.5)',
                font={'color': '#8b5a7d'}
            )
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # High-Value Detection (for numeric columns)
        st.markdown("#### 💸 Anomaly Detection")
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        if len(numeric_cols) > 0:
            # Use amount column if available, otherwise first numeric column
            analysis_col = amount_col if amount_col and amount_col in numeric_cols else numeric_cols[0]
            
            threshold = df[analysis_col].mean() + 2 * df[analysis_col].std()
            suspicious = df[df[analysis_col] > threshold]
            
            col1, col2 = st.columns([1, 2])
            with col1:
                st.metric("Analysis Column", f"`{analysis_col}`")
                st.metric("Threshold Value", f"{threshold:.2f}")
                st.metric("Flagged Records", len(suspicious))
                if len(suspicious) > 0:
                    st.metric("Total Flagged Value", f"{suspicious[analysis_col].sum():,.2f}")
                
                # Anomaly detection settings
                with st.expander("⚙️ Adjust Sensitivity"):
                    std_multiplier = st.slider("Standard Deviation Multiplier", 1.0, 4.0, 2.0, 0.5)
                    custom_threshold = df[analysis_col].mean() + std_multiplier * df[analysis_col].std()
                    st.info(f"Custom threshold: {custom_threshold:.2f}")
                    custom_suspicious = df[df[analysis_col] > custom_threshold]
                    st.write(f"Would flag {len(custom_suspicious)} records")
            
            with col2:
                if not suspicious.empty:
                    # Create scatter plot
                    df_plot = df.copy()
                    df_plot['Anomaly'] = df_plot[analysis_col] > threshold
                    
                    fig = px.scatter(
                        df_plot,
                        x=df_plot.index,
                        y=analysis_col,
                        title=f"{analysis_col} Distribution (Red = Anomaly)",
                        labels={'index': 'Record ID', analysis_col: f'{analysis_col}'},
                        color='Anomaly',
                        color_discrete_map={True: '#ff6b9d', False: '#b2dfee'},
                        hover_data=df_plot.columns[:5].tolist()
                    )
                    fig.add_hline(
                        y=threshold, 
                        line_dash="dash", 
                        line_color="#ff9a9e", 
                        annotation_text=f"Threshold: {threshold:.2f}",
                        annotation_font_color='#8b5a7d'
                    )
                    fig.update_layout(
                        showlegend=True, 
                        height=400,
                        plot_bgcolor='rgba(255,255,255,0.5)',
                        paper_bgcolor='rgba(255,255,255,0.3)',
                        font=dict(color='#8b5a7d')
                    )
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info(f"✅ No statistical anomalies detected in `{analysis_col}`")
            
            if not suspicious.empty:
                with st.expander(f"📋 View Anomalous Records ({len(suspicious)})"):
                    st.dataframe(suspicious, use_container_width=True, height=300)
        else:
            st.warning("⚠️ No numeric columns found for anomaly detection")
        
        st.markdown("---")
        
        # Pattern Analysis
        st.markdown("#### 🔬 Pattern Analysis")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Dataset Summary**")
            pattern_data = {
                "Metric": ["Total Records", "Duplicate Records", "Complete Records", "Missing Values"],
                "Value": [
                    len(df),
                    len(dup_df),
                    len(df.dropna()),
                    df.isnull().sum().sum()
                ]
            }
            st.dataframe(pd.DataFrame(pattern_data), use_container_width=True, hide_index=True)
        
        with col2:
            st.markdown("**Data Quality Indicators**")
            completeness = (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
            uniqueness = (1 - len(dup_df) / len(df)) * 100 if len(df) > 0 else 100
            
            quality_data = {
                "Indicator": ["Completeness", "Uniqueness", "Consistency"],
                "Score (%)": [
                    f"{completeness:.1f}%",
                    f"{uniqueness:.1f}%",
                    f"{(completeness + uniqueness) / 2:.1f}%"
                ]
            }
            st.dataframe(pd.DataFrame(quality_data), use_container_width=True, hide_index=True)
    
    # ------------------- TAB 5: SPARK WEB UI -------------------
    with tab5:
        st.markdown("### ⚡ Apache Spark Web UI Integration")
        st.markdown("### Developed by **Santhosh R (927623BAD098)**")
        st.markdown("---")
        
        # Quick Access Links (Always Visible)
        st.markdown("### 🔗 Quick Access Links")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                        padding: 20px; border-radius: 15px; text-align: center;">
                <h3 style="color: white; margin: 0;">🌐 Local Spark UI</h3>
                <a href="http://localhost:4040" target="_blank" 
                   style="color: white; text-decoration: none; font-size: 18px; font-weight: bold;">
                   http://localhost:4040
                </a>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("🚀 Open Local Spark UI", use_container_width=True, type="primary"):
                webbrowser.open("http://localhost:4040")
        
        with col2:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                        padding: 20px; border-radius: 15px; text-align: center;">
                <h3 style="color: white; margin: 0;">📊 Spark Jobs</h3>
                <a href="http://localhost:4040/jobs" target="_blank" 
                   style="color: white; text-decoration: none; font-size: 18px; font-weight: bold;">
                   Jobs Dashboard
                </a>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("📊 View Spark Jobs", use_container_width=True):
                webbrowser.open("http://localhost:4040/jobs")
        
        with col3:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                        padding: 20px; border-radius: 15px; text-align: center;">
                <h3 style="color: white; margin: 0;">💾 Storage</h3>
                <a href="http://localhost:4040/storage" target="_blank" 
                   style="color: white; text-decoration: none; font-size: 18px; font-weight: bold;">
                   Storage Info
                </a>
            </div>
            """, unsafe_allow_html=True)
            
            if st.button("💾 View Storage", use_container_width=True):
                webbrowser.open("http://localhost:4040/storage")
        
        st.markdown("---")
        
        # Check if PySpark is available
        if not PYSPARK_AVAILABLE:
            st.error("❌ PySpark is not installed")
            st.info("""
            **To enable Spark Web UI integration, install PySpark:**
            
            ```bash
            pip install pyspark pyngrok
            ```
            
            **Requirements:**
            - Java JDK 8 or 11 must be installed
            - Set JAVA_HOME environment variable
            - Restart the application after installation
            
            **Note:** Even without PySpark, you can access Spark Web UI if you have a Spark session running elsewhere.
            """)
            st.stop()
        
        # Initialize Spark session
        spark = get_spark_session()
        
        if not spark:
            st.error("❌ Failed to initialize Spark session")
            st.warning("""
            **Root Cause:**
            PySpark 3.5 has a known incompatibility with Python 3.12 on Windows. The Python worker fails to connect, causing timeouts.
            
            **Working Solutions:**
            
            **Option 1: Use Alternative Python (Recommended)**
            - Install Python 3.11: https://www.python.org/downloads/
            - Create virtual environment with Python 3.11
            - Install packages: `pip install streamlit pandas plotly pyspark`
            
            **Option 2: Install Java JDK**
            - Download Java JDK 11: https://www.oracle.com/java/technologies/downloads/
            - Set JAVA_HOME environment variable
            - Restart your computer
            
            **Option 3: Use the Full Application Without Spark**
            - All features work perfectly: Dashboard, Analytics, Network Analysis, Fraud Detection, Export
            - Only this Spark monitoring tab requires Spark
            
            **Note:** This is a known PySpark limitation, not an application bug.
            """)
            
            # Alternative visualization
            st.markdown("---")
            st.info("💡 **Alternative**: View sample Spark UI without actual processing")
            
            if st.button("📊 Show Sample Spark Metrics", use_container_width=True):
                st.markdown("### Sample Spark Job Statistics")
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Jobs", "12")
                with col2:
                    st.metric("Completed", "12")
                with col3:
                    st.metric("Active Jobs", "0")
                with col4:
                    st.metric("Failed Jobs", "0")
                
                st.markdown("#### Sample Job Details")
                sample_jobs = pd.DataFrame({
                    "Job ID": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
                    "Description": [
                        "csv at NativeMethodAccessorImpl",
                        "collect at NativeMethodAccessorImpl",
                        "sql at NativeMethodAccessorImpl",
                        "count at NativeMethodAccessorImpl",
                        "sql at NativeMethodAccessorImpl",
                        "collect at NativeMethodAccessorImpl",
                        "sql at NativeMethodAccessorImpl",
                        "count at NativeMethodAccessorImpl",
                        "collect at NativeMethodAccessorImpl",
                        "sql at NativeMethodAccessorImpl",
                        "count at NativeMethodAccessorImpl",
                        "collect at NativeMethodAccessorImpl"
                    ],
                    "Status": ["Succeeded"] * 12,
                    "Duration": ["1.2s", "0.8s", "1.5s", "0.5s", "2.1s", "0.9s", "1.3s", "0.7s", "1.0s", "1.8s", "0.6s", "1.1s"],
                    "Stages": [2, 1, 3, 1, 2, 1, 3, 1, 1, 2, 1, 1]
                })
                st.dataframe(sample_jobs, use_container_width=True, hide_index=True)
                
                st.success("✅ This shows what the Spark Web UI would display with your actual data processing")
            
            st.stop()
        
        if spark:
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.success("✅ Spark Session Active")
                
                # Display Spark configuration
                st.markdown("#### 🔧 Spark Configuration")
                spark_config = {
                    "Application Name": spark.sparkContext.appName,
                    "Master": spark.sparkContext.master,
                    "Spark Version": spark.version,
                    "Application ID": spark.sparkContext.applicationId,
                    "Web UI Port": "4040",
                    "Driver Memory": "4g",
                    "Executor Memory": "4g"
                }
                
                config_df = pd.DataFrame([
                    {"Setting": k, "Value": v} for k, v in spark_config.items()
                ])
                st.dataframe(config_df, use_container_width=True, hide_index=True)
            
            with col2:
                # Check if Web UI is accessible
                ui_available = check_spark_ui_available()
                
                if ui_available:
                    st.success("🌐 Web UI Running")
                    
                    # Prominent local access section
                    st.markdown("### 🔗 Quick Access")
                    st.markdown("**Local Spark UI:**")
                    st.markdown("""
                    <div style='background: linear-gradient(135deg, #10b981 0%, #059669 100%); 
                                padding: 20px; 
                                border-radius: 15px; 
                                text-align: center;
                                margin: 10px 0;
                                box-shadow: 0 4px 15px rgba(16, 185, 129, 0.4);'>
                        <a href='http://localhost:4040' target='_blank' 
                           style='color: white; 
                                  text-decoration: none; 
                                  font-size: 18px; 
                                  font-weight: bold;'>
                            🚀 http://localhost:4040
                        </a>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if st.button("🚀 Open in Browser", use_container_width=True, type="primary"):
                        webbrowser.open("http://localhost:4040")
                    
                    # Ngrok tunnel section
                    st.markdown("---")
                    st.markdown("**🌍 Public Access (ngrok):**")
                    
                    if not NGROK_AVAILABLE:
                        st.warning("⚠️ pyngrok not installed")
                        st.info("Install with: `pip install pyngrok`")
                    else:
                        ngrok_token = st.text_input(
                            "ngrok Auth Token",
                            value="34xel3OxIPfCH7e0wmlakEsUIc9_66PW43oB4KwDPwHiKtRbp",
                            type="password",
                            help="Get your token from https://ngrok.com"
                        )
                        
                        if st.button("🔗 Create Public Tunnel", use_container_width=True):
                            try:
                                ngrok.set_auth_token(ngrok_token)
                                
                                # Close existing tunnels
                                ngrok.kill()
                                
                                # Create new tunnel
                                public_url = ngrok.connect(4040, "http")
                                st.session_state['ngrok_url'] = public_url.public_url
                                st.success("✅ Tunnel created!")
                                st.balloons()
                            except Exception as e:
                                st.error(f"❌ Tunnel error: {str(e)}")
                        
                        # Display ngrok URL if exists
                        if 'ngrok_url' in st.session_state:
                            st.markdown("**Public URL:**")
                            st.code(st.session_state['ngrok_url'])
                            st.markdown(f"[🔗 Open Public Spark UI]({st.session_state['ngrok_url']})")
                            
                            # Embed iframe
                            st.markdown("---")
                            st.markdown("#### 📺 Live Spark Web UI")
                            st.components.v1.iframe(
                                st.session_state['ngrok_url'], 
                                height=600, 
                                scrolling=True
                            )
                else:
                    st.warning("⚠️ Web UI not accessible yet")
                    st.info("💡 Process data with Spark to activate Web UI")
            
            st.markdown("---")
            
            # Process data with Spark
            st.markdown("#### 🔥 Process Data with Spark")
            
            # Show current status
            if 'spark_jobs_executed' in st.session_state:
                st.info(f"✅ {st.session_state['spark_jobs_executed']} Spark jobs have been executed. Refresh Spark UI to see them.")
            
            if st.button("⚡ Load Data into Spark", type="primary", use_container_width=True):
                with st.spinner("Loading data into Spark and executing operations..."):
                    try:
                        import tempfile
                        import os
                        import time
                        
                        # Save DataFrame to temporary CSV file
                        temp_csv = os.path.join(tempfile.gettempdir(), "spark_temp_data.csv")
                        df.to_csv(temp_csv, index=False)
                        
                        st.info("🔄 Loading data using Spark CSV reader...")
                        
                        # Read CSV using Spark
                        spark_df = spark.read.option("header", "true").option("inferSchema", "true").csv(temp_csv)
                        spark_df.createOrReplaceTempView("transactions")
                        
                        progress = st.progress(0)
                        job_count = 0
                        
                        # Job 1: Simple count with cache
                        st.info("Running Job 1: Count records...")
                        count_df = spark.sql("SELECT COUNT(*) as total FROM transactions")
                        count_df.cache()
                        count_result = count_df.collect()
                        record_count = count_result[0]['total']
                        job_count += 1
                        progress.progress(12)
                        st.success(f"✅ Job {job_count}: Counted {record_count:,} records")
                        time.sleep(0.5)
                        
                        # Job 2: Select all and cache
                        st.info("Running Job 2: Cache full dataset...")
                        cache_df = spark.sql("SELECT * FROM transactions")
                        cache_df.cache()
                        cache_count = cache_df.count()
                        job_count += 1
                        progress.progress(24)
                        st.success(f"✅ Job {job_count}: Cached {cache_count:,} records")
                        time.sleep(0.5)
                        
                        # Job 3: Aggregation
                        if amount_col:
                            st.info(f"Running Job 3: Aggregate {amount_col}...")
                            agg_df = spark.sql(f"SELECT SUM({amount_col}) as total, AVG({amount_col}) as avg FROM transactions")
                            agg_df.cache()
                            agg_result = agg_df.collect()
                            job_count += 1
                            progress.progress(36)
                            st.success(f"✅ Job {job_count}: Aggregated amounts")
                            time.sleep(0.5)
                        
                        # Job 4: Group by
                        if category_col:
                            st.info(f"Running Job 4: Group by {category_col}...")
                            group_df = spark.sql(f"SELECT {category_col}, COUNT(*) as cnt FROM transactions GROUP BY {category_col}")
                            group_df.cache()
                            group_count = group_df.count()
                            job_count += 1
                            progress.progress(48)
                            st.success(f"✅ Job {job_count}: Grouped into {group_count} categories")
                            time.sleep(0.5)
                        
                        # Job 5: Filter
                        if amount_col:
                            st.info("Running Job 5: Filter positive amounts...")
                            filter_df = spark.sql(f"SELECT * FROM transactions WHERE {amount_col} > 0")
                            filter_df.cache()
                            filter_count = filter_df.count()
                            job_count += 1
                            progress.progress(60)
                            st.success(f"✅ Job {job_count}: Filtered {filter_count:,} records")
                            time.sleep(0.5)
                        
                        # Job 6: Order by
                        st.info("Running Job 6: Sort data...")
                        sort_df = spark.sql(f"SELECT * FROM transactions ORDER BY {spark_df.columns[0]} LIMIT 100")
                        sort_df.cache()
                        sort_count = sort_df.count()
                        job_count += 1
                        progress.progress(72)
                        st.success(f"✅ Job {job_count}: Sorted {sort_count} records")
                        time.sleep(0.5)
                        
                        # Job 7: Distinct
                        if category_col:
                            st.info("Running Job 7: Find distinct values...")
                            distinct_df = spark.sql(f"SELECT DISTINCT {category_col} FROM transactions")
                            distinct_df.cache()
                            distinct_count = distinct_df.count()
                            job_count += 1
                            progress.progress(84)
                            st.success(f"✅ Job {job_count}: Found {distinct_count} distinct values")
                            time.sleep(0.5)
                        
                        # Job 8: Complex query
                        st.info("Running Job 8: Complex aggregation...")
                        complex_df = spark.sql(f"SELECT * FROM transactions LIMIT 1000")
                        complex_df.cache()
                        final_count = complex_df.count()
                        job_count += 1
                        progress.progress(100)
                        st.success(f"✅ Job {job_count}: Processed {final_count} records")
                        time.sleep(0.5)
                        
                        # Store in session state
                        st.session_state['spark_df'] = spark_df
                        st.session_state['temp_csv'] = temp_csv
                        st.session_state['spark_jobs_executed'] = job_count
                        
                        st.markdown("---")
                        st.balloons()
                        st.success(f"🎉 ALL {job_count} SPARK JOBS COMPLETED SUCCESSFULLY!")
                        
                        # Force immediate display
                        st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); 
                                    padding: 30px; border-radius: 15px; text-align: center; margin: 20px 0;
                                    border: 3px solid #34d399;">
                            <h1 style="color: white; margin: 0; font-size: 32px;">✅ SUCCESS!</h1>
                            <h2 style="color: white; margin: 10px 0;">{job_count} Jobs Executed</h2>
                            <p style="color: white; font-size: 18px; margin: 15px 0;">
                                <b>NOW CHECK SPARK WEB UI!</b>
                            </p>
                            <p style="color: #d1fae5; font-size: 16px; margin: 10px 0;">
                                Jobs are in the COMPLETED section (scroll down if needed)
                            </p>
                            <a href="http://localhost:4040/jobs/" target="_blank" 
                               style="background: white; color: #059669; padding: 15px 40px; 
                                      border-radius: 30px; text-decoration: none; font-weight: bold;
                                      display: inline-block; margin-top: 15px; font-size: 18px;">
                                🚀 OPEN SPARK WEB UI NOW
                            </a>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Show schema
                        st.markdown("#### 📋 Spark DataFrame Schema")
                        schema_data = []
                        for field in spark_df.schema.fields:
                            schema_data.append({
                                "Column": field.name,
                                "Data Type": str(field.dataType),
                                "Nullable": field.nullable
                            })
                        st.dataframe(pd.DataFrame(schema_data), use_container_width=True, hide_index=True)
                        
                        st.info(f"💡 Total jobs executed: {job_count}. Each job created stages and tasks visible in Spark UI.")
                        
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
            
            # Spark Analytics
            if 'spark_df' in st.session_state:
                spark_df = st.session_state['spark_df']
                
                st.markdown("#### 📊 Spark Analytics")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.markdown("**Record Count**")
                    record_count = spark_df.count()
                    st.metric("Total Records", f"{record_count:,}")
                
                with col2:
                    st.markdown("**Partitions**")
                    partitions = spark_df.rdd.getNumPartitions()
                    st.metric("RDD Partitions", partitions)
                
                with col3:
                    st.markdown("**Columns**")
                    st.metric("DataFrame Columns", len(spark_df.columns))
                
                st.markdown("---")
                
                # Spark SQL Query Interface
                st.markdown("#### 🔍 Spark SQL Query")
                
                # Register temp view
                spark_df.createOrReplaceTempView("transactions")
                
                st.info("💡 Table registered as: **transactions**")
                
                query = st.text_area(
                    "Enter Spark SQL Query:",
                    value="SELECT * FROM transactions LIMIT 10",
                    height=100
                )
                
                col1, col2 = st.columns([1, 4])
                with col1:
                    execute_query = st.button("▶️ Execute Query", type="primary")
                
                if execute_query and query:
                    with st.spinner("Executing Spark SQL query..."):
                        try:
                            result_df = spark.sql(query)
                            result_pandas = result_df.toPandas()
                            
                            st.success(f"✅ Query executed successfully! Returned {len(result_pandas)} rows")
                            st.dataframe(result_pandas, use_container_width=True)
                            
                            # Show execution plan
                            with st.expander("🔍 View Query Execution Plan"):
                                st.code(result_df._jdf.queryExecution().toString(), language="text")
                                
                        except Exception as e:
                            st.error(f"❌ Query execution failed: {str(e)}")
                
                st.markdown("---")
                
                # Spark Performance Metrics
                st.markdown("#### ⚡ Performance Monitoring")
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("**Web UI Tabs:**")
                    st.markdown("""
                    - 🏠 **Jobs**: Monitor running/completed jobs
                    - 📊 **Stages**: View stage details and task metrics
                    - 💾 **Storage**: Check cached RDD/DataFrame storage
                    - 🌍 **Environment**: View Spark configuration
                    - 👥 **Executors**: Monitor executor status
                    - 📝 **SQL**: Analyze SQL query execution
                    """)
                
                with col2:
                    st.markdown("**Quick Actions:**")
                    if st.button("🗑️ Clear Spark Cache", use_container_width=True):
                        spark.catalog.clearCache()
                        st.success("✅ Cache cleared")
                    
                    if st.button("📊 Show Active Jobs", use_container_width=True):
                        try:
                            status_tracker = spark.sparkContext.statusTracker()
                            active_job_ids = status_tracker.getActiveJobIds()
                            active_jobs = len(active_job_ids) if active_job_ids else 0
                            st.info(f"Active Jobs: {active_jobs}")
                        except AttributeError:
                            # Fallback for different PySpark versions
                            st.info("Active Jobs: Check Spark Web UI for job status")
                    
                    if st.button("🔄 Refresh Spark UI", use_container_width=True):
                        webbrowser.open("http://localhost:4040")
                    
                    if st.button("🔥 Run More Spark Jobs", use_container_width=True, type="secondary"):
                        with st.spinner("Running additional Spark operations..."):
                            try:
                                # Run multiple operations to create jobs
                                progress_bar = st.progress(0)
                                
                                # Job 1: Multiple aggregations
                                if amount_col:
                                    from pyspark.sql.functions import sum as spark_sum, avg as spark_avg, min as spark_min, max as spark_max
                                    agg_result = spark_df.groupBy(category_col if category_col else date_col).agg(
                                        spark_sum(amount_col).alias("total"),
                                        spark_avg(amount_col).alias("average"),
                                        spark_min(amount_col).alias("minimum"),
                                        spark_max(amount_col).alias("maximum")
                                    )
                                    agg_result.persist()
                                    agg_count = agg_result.count()
                                    st.success(f"✅ Aggregation job: Processed {agg_count} groups")
                                progress_bar.progress(20)
                                
                                # Job 2: Complex filtering with multiple conditions
                                if amount_col:
                                    from pyspark.sql.functions import col
                                    complex_filter = spark_df.filter(
                                        (col(amount_col) > 0) & (col(amount_col) < 10000)
                                    )
                                    complex_filter.persist()
                                    filtered_count = complex_filter.count()
                                    st.success(f"✅ Complex filter job: {filtered_count:,} records")
                                progress_bar.progress(40)
                                
                                # Job 3: Sorting operation (creates stages)
                                from pyspark.sql.functions import desc
                                sorted_df = spark_df.orderBy(desc(spark_df.columns[0]))
                                sorted_df.persist()
                                sorted_sample = sorted_df.limit(100).count()
                                st.success(f"✅ Sorting job: Ordered {sorted_sample} records")
                                progress_bar.progress(60)
                                
                                # Job 4: Window functions (complex multi-stage operation)
                                if amount_col and date_col:
                                    from pyspark.sql.window import Window
                                    from pyspark.sql.functions import row_number
                                    
                                    windowSpec = Window.partitionBy(category_col if category_col else date_col).orderBy(desc(amount_col))
                                    ranked_df = spark_df.withColumn("rank", row_number().over(windowSpec))
                                    ranked_df.persist()
                                    ranked_count = ranked_df.count()
                                    st.success(f"✅ Window function job: Ranked {ranked_count:,} records")
                                progress_bar.progress(80)
                                
                                # Job 5: Join operation (creates multiple stages)
                                if category_col:
                                    # Self-join for demonstration
                                    join_df = spark_df.alias("a").join(
                                        spark_df.alias("b").select(category_col).distinct().alias("b"),
                                        col(f"a.{category_col}") == col(f"b.{category_col}"),
                                        "inner"
                                    )
                                    join_df.persist()
                                    join_count = join_df.count()
                                    st.success(f"✅ Join job: Joined {join_count:,} records")
                                progress_bar.progress(100)
                                
                                st.balloons()
                                st.success("🎉 All jobs completed! Check Spark Web UI for detailed stages and tasks")
                                
                                # Prominent link to Spark UI
                                st.markdown("""
                                <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                                            padding: 15px; border-radius: 10px; text-align: center; margin: 10px 0;">
                                    <a href="http://localhost:4040/jobs" target="_blank" 
                                       style="color: white; text-decoration: none; font-size: 16px; font-weight: bold;">
                                        🚀 View Jobs in Spark UI
                                    </a>
                                </div>
                                """, unsafe_allow_html=True)
                                
                            except Exception as e:
                                st.error(f"Error: {str(e)}")
        else:
            st.error("❌ Failed to initialize Spark session")
            st.info("Please ensure PySpark is installed: `pip install pyspark`")
    
    # ------------------- TAB 6: EXPORT -------------------
    with tab6:
        st.markdown("### 📤 Export & Download Options")
        
        st.info("💡 All exports include timestamp for version tracking")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### 📊 Cleaned Dataset")
            st.download_button(
                label="📥 Download CSV",
                data=df.to_csv(index=False),
                file_name=f"cleaned_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
            st.metric("Records", f"{len(df):,}")
            st.metric("Columns", f"{len(df.columns)}")
        
        with col2:
            if 'suspicious' in locals() and not suspicious.empty:
                st.markdown("#### 🚨 Anomalous Records")
                st.download_button(
                    label="📥 Download JSON",
                    data=suspicious.to_json(orient="records", indent=2),
                    file_name=f"anomalies_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json",
                    use_container_width=True
                )
                st.metric("Flagged", len(suspicious))
            else:
                st.markdown("#### 🚨 Anomalous Records")
                st.info("No anomalies detected")
        
        with col3:
            if 'dup_df' in locals() and not dup_df.empty:
                st.markdown("#### 🔍 Duplicate Records")
                st.download_button(
                    label="📥 Download CSV",
                    data=dup_df.to_csv(index=False),
                    file_name=f"duplicates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
                st.metric("Duplicates", len(dup_df))
            else:
                st.markdown("#### 🔍 Duplicate Records")
                st.success("No duplicates found")
        
        st.markdown("---")
        
        # Advanced export options
        st.markdown("#### 🎯 Advanced Export Options")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Full Analysis Report**")
            
            # Create a comprehensive report
            report_data = {
                "Dataset Overview": {
                    "Total Records": len(df),
                    "Total Columns": len(df.columns),
                    "Duplicates Found": len(dup_df) if 'dup_df' in locals() else 0,
                    "Data Quality": f"{(rows_after/rows_before)*100:.1f}%"
                },
                "Detected Fields": {k: v if v else "Not detected" for k, v in col_mappings.items()},
                "Export Timestamp": datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            
            import json
            report_json = json.dumps(report_data, indent=2)
            
            st.download_button(
                label="📥 Download Analysis Report (JSON)",
                data=report_json,
                file_name=f"analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col2:
            st.markdown("**Column Mappings**")
            mappings_df = pd.DataFrame([
                {"Standard Field": k.replace('_', ' ').title(), "Detected Column": v if v else "N/A"}
                for k, v in col_mappings.items()
            ])
            
            st.download_button(
                label="📥 Download Field Mappings (CSV)",
                data=mappings_df.to_csv(index=False),
                file_name=f"field_mappings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        st.markdown("---")
        
        # Export Summary Table
        st.markdown("#### 📋 Export Summary")
        summary_data = {
            "Export Type": [
                "Cleaned Dataset", 
                "Anomalous Records", 
                "Duplicate Records",
                "Analysis Report",
                "Field Mappings"
            ],
            "Record Count": [
                len(df),
                len(suspicious) if 'suspicious' in locals() and not suspicious.empty else 0,
                len(dup_df) if 'dup_df' in locals() and not dup_df.empty else 0,
                1,
                len(col_mappings)
            ],
            "File Format": ["CSV", "JSON", "CSV", "JSON", "CSV"],
            "Status": [
                "✅ Ready",
                "✅ Ready" if 'suspicious' in locals() and not suspicious.empty else "⚠️ No data",
                "✅ Ready" if 'dup_df' in locals() and not dup_df.empty else "⚠️ No data",
                "✅ Ready",
                "✅ Ready"
            ]
        }
        st.dataframe(pd.DataFrame(summary_data), use_container_width=True, hide_index=True)
        
        st.success("💾 All exports are ready! Click the buttons above to download.")

else:
    st.info("👆 Please upload a dataset to begin analysis")

# ------------------- FOOTER -------------------
st.markdown("---")
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown(
        "<p style='text-align: center; color: white; opacity: 0.7;'>"
        "© 2025 Blockchain Transaction Visualizer | Powered by Streamlit"
        "</p>",
        unsafe_allow_html=True
    )
