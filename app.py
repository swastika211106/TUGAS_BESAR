import streamlit as st
import pandas as pd
from utils import load, init_data

# Initialize DB
init_data()

st.set_page_config(page_title="Inventory Management", layout="wide", initial_sidebar_state="expanded")

def inject_custom_css():
    css = """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@300;400;500;600;700;800;900&display=swap');
    @import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css');
    
    html, body {
        overflow-x: hidden !important;
        max-width: 100%;
    }
    
    html, body, [class*="css"] {
        font-family: 'Montserrat', sans-serif;
    }
    
    h1, h2, h3 {
        letter-spacing: 1px !important;
    }
    
    /* Transparent Top Header (shows hamburger menu) */
    header[data-testid="stHeader"] {
        background: transparent !important;
    }
    
    /* Make the hamburger menu icon black so it's visible on the light background */
    header[data-testid="stHeader"] button {
        color: #000000 !important;
    }
    
    /* Global text color for light background */
    .stApp, .stApp p, .stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6, .stApp span, .stApp div {
        color: #333333;
    }
    
    /* Background Base - Zalora Luxury Light Aesthetic with Aurora Effect */
    .stApp {
        background: #ffffff !important;
        overflow: hidden;
    }
    
    @keyframes gradientBG {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Glowing orb behind content - Fixed exactly at bottom center edge */
    .stApp::before {
        content: "";
        position: fixed;
        bottom: 0;
        left: 50%;
        width: 100vw;
        height: 100vw;
        background: radial-gradient(circle, rgba(0,0,0,0.03) 0%, transparent 60%);
        border-radius: 50%;
        z-index: 0;
        pointer-events: none;
        animation: pulseOrb 12s infinite alternate ease-in-out;
    }
    
    @keyframes pulseOrb {
        0% { transform: translate(-50%, 50%) scale(1); opacity: 0.3; }
        100% { transform: translate(-50%, 50%) scale(1.1); opacity: 1; }
    }
    
    /* Floating Background Animation (Subtle Bright Icons) */
    .bg-animated {
        position: fixed; top: 0; left: 0; width: 100%; height: 100vh;
        z-index: 0; overflow: hidden; pointer-events: none;
    }
    
    .bg-item {
        position: absolute;
        color: rgba(0, 0, 0, 0.05); /* very subtle dark */
        font-weight: 800;
        font-family: monospace;
        animation: floatUp 15s linear infinite; /* Add default duration */
        bottom: -200px; /* Start deep below the screen */
        display: flex; align-items: center; justify-content: center;
        opacity: 0;
        text-shadow: 0 4px 10px rgba(0, 0, 0, 0.05);
    }
    
    @keyframes floatUp {
        0% { transform: translateY(0) rotate(0deg) scale(0.8); opacity: 0; }
        5% { opacity: 0.8; } /* Fades in before entering the screen */
        75% { opacity: 0.8; } /* Stays visible for most of the screen */
        95% { opacity: 0; } /* Fades out gently near the very top */
        100% { transform: translateY(-100vh) rotate(360deg) scale(1.2); opacity: 0; }
    }
    
    /* Start floating icons more clustered in the middle */
    .bg-item:nth-child(1) { left: 20%; animation-duration: 12s; animation-delay: 0s; font-size: 40px; }
    .bg-item:nth-child(2) { left: 30%; animation-duration: 16s; animation-delay: 2s; font-size: 60px; }
    .bg-item:nth-child(3) { left: 40%; animation-duration: 11s; animation-delay: 5s; font-size: 30px; }
    .bg-item:nth-child(4) { left: 50%; animation-duration: 14s; animation-delay: 1s; font-size: 45px; }
    .bg-item:nth-child(5) { left: 55%; animation-duration: 10s; animation-delay: 3s; font-size: 55px; }
    .bg-item:nth-child(6) { left: 60%; animation-duration: 13s; animation-delay: 6s; font-size: 35px; }
    .bg-item:nth-child(7) { left: 70%; animation-duration: 15s; animation-delay: 0s; font-size: 50px; }
    .bg-item:nth-child(8) { left: 80%; animation-duration: 18s; animation-delay: 4s; font-size: 65px; }
    .bg-item:nth-child(9) { left: 45%; animation-duration: 12s; animation-delay: 2s; font-size: 40px; }
    .bg-item:nth-child(10) { left: 65%; animation-duration: 14s; animation-delay: 7s; font-size: 55px; }
    .bg-item:nth-child(11) { left: 25%; animation-duration: 13s; animation-delay: 1s; font-size: 42px; }
    .bg-item:nth-child(12) { left: 35%; animation-duration: 17s; animation-delay: 3s; font-size: 58px; }
    .bg-item:nth-child(13) { left: 48%; animation-duration: 10s; animation-delay: 6s; font-size: 33px; }
    .bg-item:nth-child(14) { left: 52%; animation-duration: 15s; animation-delay: 2s; font-size: 48px; }
    .bg-item:nth-child(15) { left: 62%; animation-duration: 11s; animation-delay: 4s; font-size: 53px; }
    .bg-item:nth-child(16) { left: 75%; animation-duration: 14s; animation-delay: 7s; font-size: 38px; }
    .bg-item:nth-child(17) { left: 38%; animation-duration: 16s; animation-delay: 1s; font-size: 49px; }
    .bg-item:nth-child(18) { left: 68%; animation-duration: 19s; animation-delay: 5s; font-size: 63px; }
    .bg-item:nth-child(19) { left: 58%; animation-duration: 12s; animation-delay: 3s; font-size: 44px; }
    .bg-item:nth-child(20) { left: 42%; animation-duration: 15s; animation-delay: 8s; font-size: 52px; }
    
    /* Main Content Container */
    .block-container {
        animation: fadeSlideUp 0.8s ease-out;
        z-index: 2; position: relative;
        padding-top: 1rem !important; /* Move content up */
    }
    
    /* Dashboard Metric Cards */
    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.9) !important;
        border-radius: 12px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.05);
        padding: 20px;
        transition: transform 0.3s ease;
        text-align: center;
        border: 1px solid rgba(0, 0, 0, 0.05);
    }
    
    div[data-testid="metric-container"]:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 20px rgba(0,0,0,0.1);
        border: 1px solid rgba(0, 0, 0, 0.15);
    }
    
    div[data-testid="stMetricLabel"] {
        color: #64748b !important;
        font-weight: 600 !important;
        font-size: 14px !important;
        justify-content: center;
    }
    
    div[data-testid="stMetricValue"] {
        color: #000000 !important;
        font-weight: 800 !important;
        font-size: 28px !important;
    }
    
    /* Form Login & Cards */
    div[data-testid="stForm"] {
        background: rgba(255, 255, 255, 0.95);
        backdrop-filter: blur(15px);
        border-radius: 12px;
        border: 1px solid rgba(0, 0, 0, 0.1);
        box-shadow: 0 10px 30px rgba(0,0,0,.1);
        padding: 10px;
    }
    
    /* Make text inside Forms, DataFrames, and Metrics bright for light mode */
    div[data-testid="stForm"] *, [data-testid="stDataFrame"] *, div[data-testid="metric-container"] * {
        color: #333333 !important;
    }
    
    /* Sidebar Styling to match Web Reference */
    section[data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.95) !important; /* Light glass */
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(0, 0, 0, 0.05);
        z-index: 3;
        box-shadow: 2px 0 15px rgba(0,0,0,0.05);
    }
    
    /* Aggressively Remove empty space at the top of the sidebar */
    section[data-testid="stSidebar"] > div:first-child {
        padding-top: 0 !important;
        margin-top: 0 !important;
    }
    
    section[data-testid="stSidebar"] .block-container {
        padding-top: 0 !important;
    }
    
    /* Default text color for light sidebar */
    section[data-testid="stSidebar"] * {
        color: #333333 !important;
    }
    
    /* Wiggle Pulse Animation for Sidebar Menus */
    @keyframes wigglePulse {
        0% { transform: scale(1) rotate(0deg); }
        25% { transform: scale(1.02) rotate(-1deg); }
        50% { transform: scale(1.04) rotate(1deg); }
        75% { transform: scale(1.02) rotate(-1deg); }
        100% { transform: scale(1) rotate(0deg); }
    }
    
    @keyframes shineEffect {
        0% { left: -100%; }
        100% { left: 200%; }
    }
    
    div[role="radiogroup"] > label:hover p {
        animation: wigglePulse 0.8s infinite ease-in-out;
        display: inline-block;
        transform-origin: left center;
    }
    
    div[role="radiogroup"] > label[data-checked="true"] p {
        animation: wigglePulse 2s infinite ease-in-out;
        display: inline-block;
        transform-origin: left center;
    }
    
    div[role="radiogroup"] > label {
        width: 100%; /* Make width equal for all */
        position: relative; overflow: hidden;
        padding: 12px 16px; border-radius: 8px; margin-bottom: 12px;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275); cursor: pointer; 
        background: rgba(245, 245, 245, 0.8); /* Light base for items */
        box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
        border: 1px solid rgba(0, 0, 0, 0.05);
    }
    
    /* Shine Animation overlay for sidebar */
    div[role="radiogroup"] > label::after {
        content: ""; position: absolute; top: 0; left: -100%; width: 50%; height: 100%;
        background: linear-gradient(90deg, transparent, rgba(0,0,0,0.05), transparent);
        animation: shineEffect 3s infinite linear;
        pointer-events: none;
    }
    
    div[role="radiogroup"] > label:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
        border: 1px solid rgba(0, 0, 0, 0.1);
    }
    
    div[role="radiogroup"] > label[data-checked="true"] {
        /* Luxury Black for Active Sidebar */
        background: #000000 !important;
        font-weight: 700; box-shadow: 0 8px 20px rgba(0, 0, 0, 0.2);
        border: none;
    }
    
    /* Ensure text inside the active radio button is white for high contrast */
    div[role="radiogroup"] > label[data-checked="true"] * {
        color: #ffffff !important;
    }
    
    div[role="radiogroup"] > label > div:first-child { display: none !important; }
    
    /* Modern Buttons (Login & Form Submits) - Black Luxury */
    div[data-testid="stFormSubmitButton"]>button {
        background: #ffffff !important; /* White */
        color: #000000 !important; border: none !important; border-radius: 8px !important;
        font-weight: 900 !important; padding: 14px !important; transition: all .3s !important;
        width: 100% !important; box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2) !important;
        letter-spacing: 0.5px;
    }
    
    div[data-testid="stFormSubmitButton"]>button:hover {
        transform: translateY(-3px) scale(1.02) !important; color: #000000 !important;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3) !important;
    }
    
    /* Secondary Buttons (Batalkan / Hapus) */
    button[data-testid="baseButton-secondary"] {
        background: #ffffff !important;
        color: #333333 !important;
        box-shadow: none !important;
        border: 1px solid rgba(0, 0, 0, 0.2) !important;
        padding: 8px 16px !important;
        font-size: 14px !important;
        border-radius: 8px !important;
        transition: all 0.3s ease !important;
    }
    
    button[data-testid="baseButton-secondary"]:hover {
        background: rgba(0, 0, 0, 0.05) !important;
        transform: translateY(-2px) !important;
    }
    
    /* Light Luxury Theme for Metric Cards (Primary Buttons) */
    button[kind="primary"] {
        background: #ffffff !important;
        color: #000000 !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05) !important;
        padding: 25px 15px !important;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275) !important;
        border: 1px solid rgba(0, 0, 0, 0.1) !important;
        height: auto !important;
        position: relative;
        overflow: hidden;
        width: 100% !important;
    }
    
    /* Make the metric value huge and the label smaller */
    button[kind="primary"] p {
        color: #000000 !important;
        margin: 0 !important;
        font-size: 34px !important; /* Huge size for the number */
        font-weight: 900 !important;
        line-height: 1.2 !important;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    
    button[kind="primary"] p strong {
        display: block; /* Forces it to be its own line */
        font-size: 18px !important; /* PROPORTIONALLY LARGER size for the label */
        font-weight: 900 !important;
        color: #333333 !important; /* Distinct dark color */
        opacity: 1 !important; /* No transparency */
        margin-bottom: 0px !important; /* Remove bottom margin completely */
        line-height: 1.2 !important;
        letter-spacing: 0.5px;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }
    
    /* Hide the <br> tag that Streamlit generates so there is no extra gap */
    button[kind="primary"] p br {
        display: none !important;
    }
    
    /* Shine Animation overlay */
    button[kind="primary"]::after {
        content: ""; position: absolute; top: 0; left: -100%; width: 50%; height: 100%;
        background: linear-gradient(90deg, transparent, rgba(0,0,0,0.05), transparent);
        animation: shineEffect 4s infinite linear;
        pointer-events: none;
    }
    
    button[kind="primary"]:hover {
        transform: translateY(-8px) scale(1.03) !important;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1) !important;
        border: 1px solid rgba(0, 0, 0, 0.3) !important;
    }
    
    /* Fast Pop-Up Animation */
    @keyframes popUp {
        0% { transform: scale(0.85); opacity: 0; }
        100% { transform: scale(1); opacity: 1; }
    }
    
    /* Apply fast pop up animation to main content */
    .block-container {
        animation: popUp 0.3s ease-out forwards;
        z-index: 2; position: relative;
        padding-top: 1rem !important;
    }
    
    /* Light Glassmorphism for Dataframes, Tables, Popups, Forms, and Charts */
    [data-testid="stDataFrame"], [data-testid="stForm"], [data-testid="stArrowVegaLiteChart"] {
        background: rgba(255, 255, 255, 0.95) !important; /* Light with transparency */
        backdrop-filter: blur(20px) !important;
        border-radius: 12px !important; 
        padding: 25px !important; 
        box-shadow: 0 10px 30px rgba(0,0,0,0.05) !important;
        border: 1px solid rgba(0, 0, 0, 0.1) !important;
        animation: popUp 0.6s cubic-bezier(0.175, 0.885, 0.32, 1.275) forwards;
        transform: translateY(30px) scale(0.9);
        opacity: 0;
    }
    
    [data-testid="stArrowVegaLiteChart"]:hover {
        transform: translateY(-5px) scale(1.02) !important;
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.1) !important;
        transition: all 0.4s ease;
    }

    /* Specifically control the Dialog Pop-up so it's not too big and positioned slightly upwards */
    [data-testid="stDialog"] > div {
        background: rgba(255, 255, 255, 0.98) !important; /* Light background */
        backdrop-filter: blur(20px) !important;
        border-radius: 12px !important; 
        padding: 15px 20px !important; /* Reduced padding */
        box-shadow: 0 15px 40px rgba(0, 0, 0, 0.15) !important; /* Soft shadow */
        border: 1px solid rgba(0, 0, 0, 0.1) !important;
        animation: popUp 0.3s ease-out forwards;
        margin-bottom: 15vh !important; /* Push slightly upwards from center */
    }
    
    /* Ensure text inside the light cards is dark and readable */
    [data-testid="stForm"] *, [data-testid="stDialog"] * {
        color: #333333 !important;
        text-shadow: none !important;
    }
    
    /* Tempat Mengetik (Input Fields) - Elegan Terang */
    .stTextInput label, .stNumberInput label, .stSelectbox label, [data-testid="stForm"] label {
        color: #000000 !important; /* Distinct black */
        font-weight: 800 !important;
        opacity: 1 !important;
    }
    
    .stTextInput input, .stTextInput div[data-baseweb="baseInput"], .stTextInput div[data-baseweb="input"],
    .stNumberInput input, .stNumberInput div[data-baseweb="baseInput"], .stNumberInput div[data-baseweb="input"],
    .stSelectbox div[data-baseweb="select"], .stSelectbox div {
        background: #ffffff !important;
        background-color: #ffffff !important;
        color: #333333 !important;
        -webkit-text-fill-color: #333333 !important;
    }
    
    div[data-baseweb="input"], 
    div[data-baseweb="baseInput"], 
    .stSelectbox>div>div>div {
        background: #ffffff !important;
        background-color: #ffffff !important;
        border: 1px solid rgba(0, 0, 0, 0.2) !important;
        border-radius: 8px !important; 
        transition: all .2s !important;
    }
    
    div[data-baseweb="input"] input, .stSelectbox>div>div>div {
        color: #333333 !important; /* Dark text for inputted text */
        background-color: #ffffff !important;
        -webkit-text-fill-color: #333333 !important;
    }
    
    /* Make sure password icons and placeholders are visible */
    input::placeholder {
        color: #999999 !important;
        -webkit-text-fill-color: #999999 !important;
    }
    
    div[data-baseweb="input"]:focus-within, .stSelectbox>div>div>div:focus-within {
        border-color: #000000 !important; /* Focus ring black */
        box-shadow: 0 0 0 1px #000000 !important;
        background: #ffffff !important;
        background-color: #ffffff !important;
    }
    
    /* Ensure text readability on light animated background for outer text ONLY */
    .block-container > div > div > h1, .block-container > div > div > h2, .block-container > div > div > h3 {
        color: #000000 !important;
        text-shadow: none;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    
    /* Interactive Page Title Banner */
    div[data-testid="stHeadingWithActionElements"] h1 {
        background: rgba(255, 255, 255, 0.9) !important;
        backdrop-filter: blur(15px);
        border: 1px solid rgba(0, 0, 0, 0.1);
        padding: 20px 30px !important;
        border-radius: 12px !important;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.05);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        cursor: pointer;
        position: relative;
        overflow: hidden;
        margin-bottom: 30px;
        color: #000000 !important;
        display: flex;
        justify-content: center;
        align-items: center;
        width: 100%;
        font-weight: 900 !important;
    }
    
    /* Remove the glowing gradient for Zalora Luxury, use solid black */
    div[data-testid="stHeadingWithActionElements"] h1 span {
        background: none;
        -webkit-text-fill-color: #000000;
        filter: none;
    }

    div[data-testid="stHeadingWithActionElements"] h1:hover {
        transform: translateY(-8px) scale(1.02);
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        background: #ffffff !important;
        border-color: #000000;
    }

    /* Shine effect for Page Title Banner */
    div[data-testid="stHeadingWithActionElements"] h1::after {
        content: ""; position: absolute; top: 0; left: -100%; width: 50%; height: 100%;
        background: linear-gradient(90deg, transparent, rgba(0,0,0,0.05), transparent);
        animation: shineEffect 3s infinite linear;
        pointer-events: none;
    }
    </style>
    
    <!-- BG ANIMATION FROM REFERENCE -->
    <div class="bg-animated">
         <div class="bg-item"><i class="fas fa-code"></i></div>
         <div class="bg-item"><i class="fas fa-box"></i></div>
         <div class="bg-item"><i class="fas fa-server"></i></div>
         <div class="bg-item"><i class="fas fa-chart-line"></i></div>
         <div class="bg-item"><span>{ }</span></div>
         <div class="bg-item"><i class="fas fa-boxes-stacked"></i></div>
         <div class="bg-item"><i class="fas fa-microchip"></i></div>
         <div class="bg-item"><span>&lt;/&gt;</span></div>
         <div class="bg-item"><i class="fas fa-database"></i></div>
         <div class="bg-item"><i class="fas fa-network-wired"></i></div>
         <div class="bg-item"><i class="fas fa-cube"></i></div>
         <div class="bg-item"><i class="fas fa-laptop-code"></i></div>
         <div class="bg-item"><i class="fas fa-shield-halved"></i></div>
         <div class="bg-item"><i class="fas fa-memory"></i></div>
         <div class="bg-item"><span>()</span></div>
         <div class="bg-item"><i class="fas fa-wifi"></i></div>
         <div class="bg-item"><i class="fas fa-cloud"></i></div>
         <div class="bg-item"><i class="fas fa-folder-open"></i></div>
         <div class="bg-item"><i class="fas fa-gears"></i></div>
         <div class="bg-item"><span>[ ]</span></div>
    </div>
    """
    st.markdown(css, unsafe_allow_html=True)

inject_custom_css()

if "user" not in st.session_state:
    st.session_state["user"] = None

def login():
    # Reduce vertical spacing (move login form higher)
    st.write("")
    st.write("")
    
    col1, col2, col3 = st.columns([1, 1.2, 1])
    with col2:
        with st.form("login_form"):
            st.markdown("<h1 style='text-align: center; font-size: 32px; margin-bottom: 5px; color: #000000;'>Login System</h1>", unsafe_allow_html=True)
            st.markdown("<p style='text-align: center; color: #666666; font-weight: 500; margin-bottom: 25px;'>Please enter your credentials to access the inventory.</p>", unsafe_allow_html=True)
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            st.write("")
            submit = st.form_submit_button("Login")
            
            if submit:
                users = load('users')
                user = next((u for u in users if u['username'] == username and u['password'] == password), None)
                if user:
                    st.session_state["user"] = user
                    st.success("Login berhasil!")
                    st.rerun()
                else:
                    st.error("Username atau password salah!")

if st.session_state["user"] is None:
    login()
else:
    # Sidebar Navigation Header with Icon
    st.sidebar.markdown(
        """
        <style>
        /* Force remove margin/padding from the radio button container */
        div[data-testid="stRadio"] { margin-top: -15px !important; }
        </style>
        <div style='text-align: center; padding-top: 0; margin-top: -80px; margin-bottom: 0px;'>
            <div style='font-size: 80px; margin-bottom: -15px; filter: drop-shadow(0 4px 10px rgba(0, 0, 0, 0.1));'>🍸</div>
            <h2 style='font-weight: 900; color: #000000; margin-bottom: 0; letter-spacing: -0.5px;'>Inventory System</h2>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    role = st.session_state['user']['role'].lower()
    
    pages = [
        "📊 Dashboard", 
        "📦 Master Barang", 
        "🏷️ Kategori Barang", 
        "📥 Barang Masuk", 
        "📤 Barang Keluar", 
        "🏢 Supplier"
    ]
    
    if role in ['admin', 'manajemen']:
        pages.append("📜 Log Audit")
        
    if role == 'admin':
        pages.append("👤 User")
        
    pages.append("🚪 Logout")
    
    st.sidebar.markdown("<style>div[role='radiogroup'] > label { margin-top: 0px !important; }</style>", unsafe_allow_html=True)
    selection = st.sidebar.radio("Navigasi", pages, label_visibility="collapsed")
    
    # User Profile attached to the bottom left of the sidebar, scrolls natively with content
    st.sidebar.markdown(
        f"""
        <div style='margin-top: 50px; margin-left: 5px; margin-bottom: 20px;'>
            <div style='display: flex; align-items: center; gap: 10px;'>
                <div style='font-size: 26px; color: #000000;'>👤</div>
                <div style='display: flex; flex-direction: column; line-height: 1.2;'>
                    <div style='font-weight: 900; color: #000000; font-size: 14px;'>{st.session_state['user']['fullName']}</div>
                    <div style='font-size: 12px; font-weight: 800; color: #666666;'>🛡️ {st.session_state['user']['role'].upper()}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    if selection == "📊 Dashboard":
        from views_st import dashboard
        dashboard.show()
    elif selection == "📦 Master Barang":
        from views_st import master_barang
        master_barang.show()
    elif selection == "🏷️ Kategori Barang":
        from views_st import kategori_barang
        kategori_barang.show()
    elif selection == "📥 Barang Masuk":
        from views_st import barang_masuk
        barang_masuk.show()
    elif selection == "📤 Barang Keluar":
        from views_st import barang_keluar
        barang_keluar.show()
    elif selection == "🏢 Supplier":
        from views_st import supplier
        supplier.show()
    elif selection == "👤 User" and role == 'admin':
        from views_st import user
        user.show()
    elif selection == "📜 Log Audit" and role in ['admin', 'manajemen']:
        from views_st import audit_log
        audit_log.show()
    elif selection == "🚪 Logout":
        st.session_state["user"] = None
        st.rerun()

    # ================= DOWNLOAD SECTION =================
    if selection != "🚪 Logout":
        st.sidebar.markdown("<hr style='margin-top: 10px; margin-bottom: 10px; border-color: rgba(0,0,0,0.1);'>", unsafe_allow_html=True)
        st.sidebar.markdown("<div style='color: #000000; font-weight: 800; font-size: 13px; margin-bottom: 10px; text-transform: uppercase; letter-spacing: 0.5px;'>📥 Unduh Data Halaman Ini</div>", unsafe_allow_html=True)
        
        import utils
        import utils_export
        import datetime
        
        title, dfs_dict = utils_export.get_current_page_data(selection, utils)
        
        if title and dfs_dict:
            col_ex, col_pdf = st.sidebar.columns(2)
            
            # EXCEL Download
            excel_bytes = utils_export.to_excel(dfs_dict)
            date_str = datetime.datetime.now().strftime("%Y%m%d")
            
            with col_ex:
                st.download_button(
                    label="📊 Excel",
                    data=excel_bytes,
                    file_name=f"{title.replace(' ', '_')}_{date_str}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
                
            # PDF Download
            try:
                pdf_bytes = utils_export.to_pdf(title, dfs_dict)
                with col_pdf:
                    st.download_button(
                        label="📄 PDF",
                        data=pdf_bytes,
                        file_name=f"{title.replace(' ', '_')}_{date_str}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
            except Exception as e:
                # Fallback if PDF generation fails due to missing fonts or encoding issues
                st.sidebar.error("Gagal memuat PDF.")
                print(f"PDF Error: {e}")
                

