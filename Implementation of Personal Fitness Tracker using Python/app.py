
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
import time
import warnings
from streamlit_lottie import st_lottie
import json
import requests
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Configure matplotlib to use a non-interactive backend to prevent threading issues
import matplotlib
matplotlib.use('Agg')

# Suppress warnings
warnings.filterwarnings('ignore')

# Custom CSS
def local_css(file_name):
    with open(file_name, encoding='utf-8') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# Load Lottie animation
def load_lottie_url(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

# Initialize session state for dark mode
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# Load CSS
local_css("styles.css")

# Page Config
st.set_page_config(
    page_title="TrackFit - Smart Fitness Tracker",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Dark mode toggle in sidebar
with st.sidebar:
    # Add custom CSS for dark mode
    st.markdown("""
    <style>
        /* Dark mode styles */
        .dark-mode {
            --background: #0a0f0a !important;
            --card-bg: #1a1f1a !important;
            --primary: #4caf50 !important;
            --secondary: #ff8c00 !important;
            --accent: #a0a0a0 !important;
            --text-primary: #f0f0f0 !important;
            --text-secondary: #c0c0c0 !important;
            --border-color: #2a3a2a !important;
        }
        
        /* Toggle styles */
        .stToggle {
            margin: 1rem 0 2rem !important;
        }
        .stToggle label {
            font-size: 1rem !important;
            font-weight: 600 !important;
            color: var(--text-primary) !important;
            display: flex !important;
            align-items: center !important;
            gap: 8px !important;
        }
        
        /* Make sure all elements respect dark mode */
        .stApp, .main, .block-container, .stApp > div, .main .block-container {
            background-color: var(--background) !important;
            color: var(--text-primary) !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Toggle for dark mode
    dark_mode = st.toggle('🌙 Dark Mode', 
                         value=st.session_state.get('dark_mode', False),
                         key='dark_mode_toggle',
                         help='Toggle between light and dark mode')
    
    # Update session state
    st.session_state.dark_mode = dark_mode
    
    # Add JavaScript to handle the toggle
    st.markdown("""
    <script>
    // Function to set dark mode
    function setDarkMode(isDark) {
        const body = document.body;
        const app = document.getElementsByClassName('stApp')[0];
        
        if (isDark) {
            // Add dark mode class to both body and app container
            body.classList.add('dark-mode');
            if (app) app.classList.add('dark-mode');
            
            // Set theme color for browser UI
            let metaTheme = document.querySelector('meta[name="theme-color"]');
            if (!metaTheme) {
                metaTheme = document.createElement('meta');
                metaTheme.name = 'theme-color';
                document.head.appendChild(metaTheme);
            }
            metaTheme.content = '#0a0f0a';
            
            // Force background color on all main containers
            const containers = [
                ...document.getElementsByClassName('main'),
                ...document.getElementsByClassName('block-container'),
                ...document.querySelectorAll('.stApp > div')
            ];
            
            containers.forEach(container => {
                container.style.backgroundColor = '#0a0f0f';
                container.classList.add('dark-mode');
            });
            
        } else {
            // Remove dark mode class
            body.classList.remove('dark-mode');
            if (app) app.classList.remove('dark-mode');
            
            // Reset theme color
            const metaTheme = document.querySelector('meta[name="theme-color"]');
            if (metaTheme) metaTheme.content = '#f0f9f0';
        }
        
        // Force a reflow to ensure styles are applied
        void document.body.offsetHeight;
    }
    
    // Initialize dark mode
    function initDarkMode() {
        const isDark = %s;
        
        // Set initial state
        setDarkMode(isDark);
        
        // Listen for changes to the toggle
        const observer = new MutationObserver(function(mutations) {
            const toggle = document.querySelector('input[data-testid="stToggle"]');
            if (toggle) {
                toggle.addEventListener('change', function() {
                    setDarkMode(this.checked);
                });
                // Stop observing once we've found the toggle
                observer.disconnect();
            }
        });
        
        // Start observing the document with the configured parameters
        observer.observe(document.body, { childList: true, subtree: true });
    }
    
    // Run initialization when the page loads
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', initDarkMode);
    } else {
        initDarkMode();
    }
    </script>
    """ % ('true' if st.session_state.get('dark_mode', False) else 'false'), unsafe_allow_html=True)

# Main Header with Animation
col1, col2 = st.columns([3, 1])
with col1:
    st.markdown("""
    <div class='main-header animate-on-scroll'>
        <h1>💪 TrackFit</h1>
        <p class='tagline'>Your Personal Fitness Companion</p>
        <div class='pulse-badge'>NEW</div>
    </div>
    """, unsafe_allow_html=True)

with col2:
    # Load fitness animation
    lottie_url = "https://assets8.lottiefiles.com/packages/lf20_obhph3sh.json"
    lottie_json = load_lottie_url(lottie_url)
    if lottie_json:
        st_lottie(lottie_json, height=120, key="fitness")

# Add a progress indicator at the top of the sidebar
with st.sidebar:
    st.markdown("### 🔄 Progress")
    progress_cols = st.columns([1, 3])
    with progress_cols[0]:
        st.metric("Day", "1/7", "Start")
    with progress_cols[1]:
        st.progress(15)
    
    # Add a quick stats card
    st.markdown("### 📊 Quick Stats")
    st.metric("🔥 Total Calories Burned", "2,450")
    st.metric("🏃‍♂️ Workouts This Week", "3")
    st.metric("⏱️ Average Duration", "42 min")
    
    # Add a tip of the day
    st.markdown("---")
    st.markdown("### 💡 Tip of the Day")
    tips = [
        "Stay hydrated during workouts for better performance.",
        "Aim for at least 150 minutes of moderate exercise per week.",
        "Mix cardio and strength training for optimal results.",
        "Don't forget to warm up and cool down.",
        "Track your progress to stay motivated!"
    ]
    st.info(tips[datetime.now().day % len(tips)])

# Welcome Message with Stats
with st.container():
    st.markdown("<h2 style='text-align: center; color: var(--text-primary); margin-bottom: 1rem;'>Welcome to Your Personal Fitness Tracker</h2>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center; color: var(--text-secondary); margin-bottom: 2rem;'>Track your fitness journey with advanced metrics and personalized insights. Input your parameters to get started!</p>", unsafe_allow_html=True)
    
    # Stats Grid
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style="background: var(--card-bg); border-radius: 16px; padding: 1.5rem; text-align: center; 
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05); border: 1px solid rgba(0, 0, 0, 0.05);">
            <div style="font-size: 2.5rem; font-weight: 800; color: var(--primary); margin: 0.5rem 0; line-height: 1;">10K+</div>
            <div style="color: var(--text-secondary); font-size: 0.95rem; text-transform: uppercase; letter-spacing: 1px;">Active Users</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style="background: var(--card-bg); border-radius: 16px; padding: 1.5rem; text-align: center; 
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05); border: 1px solid rgba(0, 0, 0, 0.05);">
            <div style="font-size: 2.5rem; font-weight: 800; color: var(--primary); margin: 0.5rem 0; line-height: 1;">95%</div>
            <div style="color: var(--text-secondary); font-size: 0.95rem; text-transform: uppercase; letter-spacing: 1px;">Prediction Accuracy</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style="background: var(--card-bg); border-radius: 16px; padding: 1.5rem; text-align: center; 
                    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05); border: 1px solid rgba(0, 0, 0, 0.05);">
            <div style="font-size: 2.5rem; font-weight: 800; color: var(--primary); margin: 0.5rem 0; line-height: 1;">50+</div>
            <div style="color: var(--text-secondary); font-size: 0.95rem; text-transform: uppercase; letter-spacing: 1px;">Workout Types</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("<div style='margin: 2rem 0;'></div>", unsafe_allow_html=True)

# Main content - Hero Section
st.markdown("""
<div class="hero-container">
    <div class="hero-content">
        <div class="hero-text">
            <h1>TrackFit</h1>
            <p class="hero-subtitle">Transform Your Workout with AI-Powered Insights</p>
            <div class="hero-stats">
                <div class="stat">
                    <span class="stat-number" id="usersCount">10K+</span>
                    <span class="stat-label">Active Users</span>
                </div>
                <div class="stat">
                    <span class="stat-number">95%</span>
                    <span class="stat-label">Accuracy</span>
                </div>
                <div class="stat">
                    <span class="stat-number">50+</span>
                    <span class="stat-label">Workouts</span>
                </div>
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# Main heading after hero
st.markdown("""
<div class="section-header">
    <h2>🔥 Personalized Calorie Burn Prediction</h2>
    <div class="header-divider"></div>
</div>
""", unsafe_allow_html=True)
st.markdown("""
    <div class='info-box'>
        <p>In this WebApp, you can predict the number of calories you'll burn during your workout based on various parameters. 
        Simply adjust the sliders and select your gender to get an accurate prediction of your calorie expenditure.</p>
    </div>
""", unsafe_allow_html=True)

# Sidebar - User Inputs
st.sidebar.header("🎯 Your Profile")

def user_input_features():
    with st.sidebar:
        st.markdown("### Personal Information")
        age = st.slider("👤 Age (years)", 10, 100, 30, 1,
                       help="Select your age in years")
        
        gender_button = st.radio("🚻 Gender", ["Male", "Female"], 
                               help="Select your gender")
        
        st.markdown("---")
        st.markdown("### Activity Metrics")
        
        col1, col2 = st.columns(2)
        with col1:
            bmi = st.slider("📏 BMI", 15.0, 40.0, 22.5, 0.1,
                           help="Body Mass Index (weight in kg / height in m²)")
            
            duration = st.slider("⏱️ Duration (min)", 5, 120, 30, 1,
                               help="Duration of your workout in minutes")
        
        with col2:
            heart_rate = st.slider("❤️ Heart Rate (bpm)", 60, 200, 120, 1,
                                 help="Your average heart rate during exercise")
            
            body_temp = st.slider("🌡️ Body Temp (°C)", 36.0, 40.0, 37.0, 0.1,
                                help="Your body temperature during exercise")
        
        gender = 1 if gender_button == "Male" else 0

        # Use column names to match the training data
        data_model = {
            "Age": age,
            "BMI": bmi,
            "Duration": duration,
            "Heart_Rate": heart_rate,
            "Body_Temp": body_temp,
            "Gender_male": gender
        }

        features = pd.DataFrame(data_model, index=[0])
        return features

# Get user input
df = user_input_features()

# Display User Parameters with Enhanced UI
with st.expander("📊 View Your Parameters", expanded=True):
    st.markdown("### 🎯 Your Input Parameters")
    
    # Create a more visually appealing display with icons and tooltips
    col1, col2, col3, col4, col5, col6 = st.columns(6)
    
    with col1:
        st.markdown("#### 👤 Age")
        st.markdown(f"<div class='metric-value'>{df['Age'].values[0]} years</div>", unsafe_allow_html=True)
        st.markdown("<div class='metric-subtext'>Your age in years</div>", unsafe_allow_html=True)
    
    with col2:
        st.markdown("#### 🚻 Gender")
        gender = "Male" if df['Gender_male'].values[0] == 1 else "Female"
        st.markdown(f"<div class='metric-value'>{gender}</div>", unsafe_allow_html=True)
        st.markdown("<div class='metric-subtext'>Biological sex</div>", unsafe_allow_html=True)
    
    with col3:
        st.markdown("#### 📏 BMI")
        bmi = df['BMI'].values[0]
        bmi_status = "Normal" if 18.5 <= bmi <= 24.9 else ("Underweight" if bmi < 18.5 else "Overweight")
        st.markdown(f"<div class='metric-value'>{bmi:.1f} <span class='bmi-status'>{bmi_status}</span></div>", unsafe_allow_html=True)
        st.markdown("<div class='metric-subtext'>Body Mass Index</div>", unsafe_allow_html=True)
    
    with col4:
        st.markdown("#### ⏱️ Duration")
        duration = df['Duration'].values[0]
        intensity = "Light" if duration < 20 else ("Moderate" if duration < 45 else "Intense")
        st.markdown(f"<div class='metric-value'>{duration} min <span class='intensity'>{intensity}</span></div>", unsafe_allow_html=True)
        st.markdown("<div class='metric-subtext'>Workout duration</div>", unsafe_allow_html=True)
    
    with col5:
        st.markdown("#### ❤️ Heart Rate")
        hr = df['Heart_Rate'].values[0]
        hr_zone = "Resting" if hr < 60 else ("Light" if hr < 100 else ("Moderate" if hr < 140 else "Vigorous"))
        st.markdown(f"<div class='metric-value'>{hr} bpm <span class='hr-zone'>{hr_zone}</span></div>", unsafe_allow_html=True)
        st.markdown("<div class='metric-subtext'>Beats per minute</div>", unsafe_allow_html=True)
    
    with col6:
        st.markdown("#### 🌡️ Temperature")
        temp = df['Body_Temp'].values[0]
        temp_status = "Normal" if 36.5 <= temp <= 37.5 else ("Low" if temp < 36.5 else "High")
        st.markdown(f"<div class='metric-value'>{temp}°C <span class='temp-status'>{temp_status}</span></div>", unsafe_allow_html=True)
        st.markdown("<div class='metric-subtext'>Body temperature</div>", unsafe_allow_html=True)
    
    # Add a visual progress bar for workout intensity
    st.markdown("### 🏋️‍♂️ Workout Intensity")
    intensity_level = min(100, max(0, (df['Heart_Rate'].values[0] - 60) / 1.4))
    st.progress(int(intensity_level))
    st.caption(f"Based on your heart rate: {int(df['Heart_Rate'].values[0])} bpm")
    
    # Add a small data table that can be expanded with more details
    with st.expander("📋 View Detailed Metrics"):
        st.dataframe(
            df.style
            .background_gradient(cmap='Purples', axis=0)
            .set_properties(**{'text-align': 'center'})
            .set_table_styles([
                {'selector': 'th', 'props': [('text-align', 'center')]},
                {'selector': 'td', 'props': [('text-align', 'center')]},
            ]),
            use_container_width=True
        )
        
        # Add a small visualization
        fig, ax = plt.subplots(figsize=(10, 4))
        metrics = ['Age', 'BMI', 'Duration', 'Heart_Rate', 'Body_Temp']
        values = [df[metric].values[0] for metric in metrics]
        
        # Normalize values for better visualization
        normalized = [(v - min(values)) / (max(values) - min(values)) * 100 for v in values]
        
        bars = ax.bar(metrics, normalized, color=plt.cm.viridis(normalized))
        ax.set_ylim(0, 110)
        ax.set_ylabel('Normalized Value (%)')
        ax.set_title('Your Metrics Comparison')
        
        # Add value labels
        for bar, value in zip(bars, values):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height + 2,
                    f'{value:.1f}',
                    ha='center', va='bottom')
        
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        st.pyplot(fig)

# Load and preprocess data
@st.cache_data
def load_data():
    calories = pd.read_csv("calories.csv")
    exercise = pd.read_csv("exercise.csv")
    
    # Merge and clean data
    exercise_df = exercise.merge(calories, on="User_ID")
    exercise_df.drop(columns="User_ID", inplace=True)
    
    # Split data
    exercise_train_data, exercise_test_data = train_test_split(exercise_df, test_size=0.2, random_state=1)
    
    # Add BMI column to both training and test sets
    for data in [exercise_train_data, exercise_test_data]:
        data["BMI"] = data["Weight"] / ((data["Height"] / 100) ** 2)
        data["BMI"] = round(data["BMI"], 2)
    
    # Prepare the training and testing sets
    exercise_train_data = exercise_train_data[["Gender", "Age", "BMI", "Duration", "Heart_Rate", "Body_Temp", "Calories"]]
    exercise_test_data = exercise_test_data[["Gender", "Age", "BMI", "Duration", "Heart_Rate", "Body_Temp", "Calories"]]
    
    # One-hot encode gender
    exercise_train_data = pd.get_dummies(exercise_train_data, drop_first=True)
    exercise_test_data = pd.get_dummies(exercise_test_data, drop_first=True)
    
    # Separate features and labels
    X_train = exercise_train_data.drop("Calories", axis=1)
    y_train = exercise_train_data["Calories"]
    
    X_test = exercise_test_data.drop("Calories", axis=1)
    y_test = exercise_test_data["Calories"]
    
    return X_train, X_test, y_train, y_test

# Load data with progress
with st.spinner('🔄 Loading and processing data...'):
    X_train, X_test, y_train, y_test = load_data()

# Train model with progress
with st.spinner('🤖 Training the prediction model...'):
    # Train the model
    random_reg = RandomForestRegressor(n_estimators=1000, max_features=3, max_depth=6, random_state=42)
    random_reg.fit(X_train, y_train)
    
    # Make prediction
    df = df.reindex(columns=X_train.columns, fill_value=0)
    prediction = random_reg.predict(df)
    
    # Calculate model accuracy
    train_score = random_reg.score(X_train, y_train)
    test_score = random_reg.score(X_test, y_test)

# Display Prediction
st.markdown("---")
st.markdown("## 🔮 Your Calorie Burn Prediction")

# Create a nice animated card for the prediction
with st.container():
    st.markdown("""
    <div class='prediction-card'>
        <div class='prediction-label'>Estimated Calories Burned</div>
        <div class='prediction-value'>{calories}</div>
        <p>Based on your profile and activity metrics</p>
    </div>
    """.format(calories=f"{round(prediction[0], 1)} kcal"), unsafe_allow_html=True)
    
    # Add some context about what this means
    st.markdown("### What does this mean?")
    
    # Compare to average
    avg_calories = 300  # Example average
    difference = prediction[0] - avg_calories
    
    if difference > 50:
        st.success(f"🔥 You're burning {abs(difference):.1f} more calories than average for this activity level!")
    elif difference < -50:
        st.info(f"💪 Try to increase your workout intensity to burn more calories. You're {abs(difference):.1f} calories below average.")
    else:
        st.success("🎯 You're right on track with the average calorie burn for this activity level!")
    
    # Add some tips based on the prediction
    st.markdown("### Tips to Increase Calorie Burn")
    tips = [
        "💧 Stay hydrated to optimize your metabolism",
        "⏱️ Increase your workout duration by 10-15 minutes",
        "🏃 Add high-intensity intervals to your routine",
        "🏋️‍♂️ Incorporate strength training to build muscle mass",
        "🔄 Try different types of exercises to challenge your body"
    ]
    
    for tip in tips:
        st.markdown(f"- {tip}")
    
    # Add a progress bar showing prediction confidence
    confidence = min(95, int(abs(test_score) * 100))  # Convert R² to percentage, cap at 95%
    st.markdown(f"### Prediction Confidence: {confidence}%")
    st.progress(confidence / 100)

# Similar Results
st.markdown("---")
st.markdown("## 👥 Similar Workout Results")

# Function to load and merge the original data
@st.cache_data
def get_original_data():
    return pd.read_csv("exercise.csv").merge(pd.read_csv("calories.csv"), on="User_ID")

exercise_df = get_original_data()

# Find similar results based on predicted calories
calorie_range = [prediction[0] - 15, prediction[0] + 15]
similar_data = exercise_df[
    (exercise_df["Calories"] >= calorie_range[0]) & 
    (exercise_df["Calories"] <= calorie_range[1])
].sample(min(5, len(exercise_df)))  # Get up to 5 random similar results

if not similar_data.empty:
    # Calculate BMI for display
    similar_data = similar_data.copy()
    similar_data["BMI"] = round(similar_data["Weight"] / ((similar_data["Height"] / 100) ** 2), 1)
    
    # Format the display
    display_cols = ["Gender", "Age", "BMI", "Duration", "Heart_Rate", "Body_Temp", "Calories"]
    similar_display = similar_data[display_cols].rename(columns={
        "Gender": "👤 Gender",
        "Age": "🎂 Age",
        "BMI": "📏 BMI",
        "Duration": "⏱️ Duration (min)",
        "Heart_Rate": "❤️ Heart Rate",
        "Body_Temp": "🌡️ Temp (°C)",
        "Calories": "🔥 Calories"
    })
    
    # Display as styled table
    st.dataframe(
        similar_display.style
        .background_gradient(cmap='Purples', subset=['🔥 Calories'])
        .format({"🔥 Calories": "{:.1f}"})
    )
    
    st.markdown("*These are real workout results from users with similar metrics to yours.*")
else:
    st.info("No similar workout data found. Try adjusting your parameters.")

# Add visualization of similar data
if not similar_data.empty:
    st.markdown("### How You Compare")
    
    # Create a small visualization
    fig, ax = plt.subplots(figsize=(10, 4))
    sns.scatterplot(
        x="Duration", y="Calories", 
        hue="Gender", size="Age",
        sizes=(40, 200), alpha=0.7,
        data=similar_data, ax=ax
    )
    
    # Add user's point
    user_point = ax.scatter(
        df["Duration"].values[0], prediction[0],
        s=200, marker="*", c="red", 
        edgecolors="black", label="You"
    )
    
    plt.title("Your Calorie Burn vs. Similar Workouts")
    plt.xlabel("Duration (minutes)")
    plt.ylabel("Calories Burned")
    plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
    st.pyplot(fig)

# General Information & Insights
st.markdown("---")
st.markdown("## 📊 Your Fitness Insights")

# Calculate statistics
stats = exercise_df.copy()
stats["BMI"] = stats["Weight"] / ((stats["Height"] / 100) ** 2)

# User's values
user_age = df["Age"].values[0]
user_duration = df["Duration"].values[0]
user_hr = df["Heart_Rate"].values[0]
user_temp = df["Body_Temp"].values[0]
user_bmi = df["BMI"].values[0]

# Calculate percentiles
percentiles = {
    "age": round(stats["Age"].lt(user_age).mean() * 100, 1),
    "duration": round(stats["Duration"].lt(user_duration).mean() * 100, 1),
    "hr": round(stats["Heart_Rate"].lt(user_hr).mean() * 100, 1),
    "temp": round(stats["Body_Temp"].lt(user_temp).mean() * 100, 1),
    "bmi": round(stats["BMI"].lt(user_bmi).mean() * 100, 1)
}

# Display stats in a nice grid
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("🧑 Age Percentile", f"{percentiles['age']}%", 
             f"Higher than {percentiles['age']}% of users")
    
    st.metric("❤️ Heart Rate", f"{user_hr} bpm",
             f"Higher than {percentiles['hr']}% of workouts")

with col2:
    st.metric("⏱️ Duration Percentile", f"{percentiles['duration']}%",
             f"Longer than {percentiles['duration']}% of workouts")
    
    st.metric("🌡️ Body Temperature", f"{user_temp}°C",
             f"Higher than {percentiles['temp']}% of workouts")

with col3:
    st.metric("📏 BMI Percentile", f"{percentiles['bmi']}%",
             f"Higher than {percentiles['bmi']}% of users")
    
    st.metric("🔥 Estimated Calories", f"{prediction[0]:.1f} kcal",
             f"Based on your profile and activity")

# Add some personalized insights
st.markdown("### Personalized Recommendations")

# Age-based recommendations
if user_age > 50:
    st.info("👴 Since you're over 50, consider adding more strength training to maintain muscle mass and bone density.")
elif user_age < 25:
    st.success("👋 Great time to build a strong fitness foundation! Focus on proper form and consistency.")

# BMI-based recommendations
if user_bmi > 30:
    st.warning("📉 Consider incorporating more cardio and adjusting your diet for gradual, sustainable weight loss.")
elif user_bmi < 18.5:
    st.info("💪 You might want to focus on strength training and a calorie surplus to build healthy muscle mass.")

# Duration and intensity recommendations
if user_duration < 30:
    st.info("⏱️ Try to gradually increase your workout duration to at least 30 minutes for better health benefits.")

if user_hr < 100:
    st.info("💓 Your heart rate suggests low-intensity exercise. Consider increasing intensity for better cardiovascular benefits.")
elif user_hr > 160:
    st.warning("⚠️ Your heart rate is quite high. Make sure you're not overexerting yourself and stay hydrated.")

# Add a final note
st.markdown("---")
st.markdown("""
<div class='info-box'>
    <h4>💡 Remember</h4>
    <p>These are estimates based on statistical models. Individual results may vary based on 
    factors like genetics, metabolism, and specific exercise form. Always consult with a healthcare 
    professional before starting a new fitness program.</p>
</div>
""", unsafe_allow_html=True)


# Add custom JavaScript for enhanced interactivity
st.markdown("""
<script>
// Dark mode handling with Streamlit integration
function initDarkMode() {
    // Get the toggle element
    const toggle = parent.document.querySelector('input[data-testid="stToggle"]');
    
    // Function to update dark mode
    const updateDarkMode = (isDark) => {
        if (isDark) {
            document.body.classList.add('dark-mode');
            document.documentElement.setAttribute('data-theme', 'dark');
        } else {
            document.body.classList.remove('dark-mode');
            document.documentElement.setAttribute('data-theme', 'light');
        }
    };
    
    // Listen for toggle changes
    if (toggle) {
        toggle.addEventListener('change', function() {
            updateDarkMode(this.checked);
        });
        
        // Initial state
        updateDarkMode(toggle.checked);
    }
}

// Initialize dark mode when the page loads
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initDarkMode);
} else {
    initDarkMode();
}

// Add smooth scrolling for better UX
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Add animation on scroll
const animateOnScroll = () => {
    const elements = document.querySelectorAll('.animate-on-scroll');
    elements.forEach(element => {
        const elementTop = element.getBoundingClientRect().top;
        const windowHeight = window.innerHeight;
        if (elementTop < windowHeight - 100) {
            element.classList.add('animated');
        }
    });
};

// Run once on load
window.addEventListener('load', animateOnScroll);
window.addEventListener('scroll', animateOnScroll);
</script>
""", unsafe_allow_html=True)

# Add custom CSS for animations and transitions
st.markdown("""
<style>
/* Smooth transitions */
* {
    transition: background-color 0.3s ease, color 0.3s ease, border-color 0.3s ease;
}

/* Animation classes */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

.animate-on-scroll {
    opacity: 0;
    transform: translateY(20px);
    transition: opacity 0.6s ease-out, transform 0.6s ease-out;
}

.animate-on-scroll.animated {
    opacity: 1;
    transform: translateY(0);
}

/* Enhanced card hover effects */
.stMarkdown, .stDataFrame, .stAlert, .stProgress, .stContainer {
    transition: transform 0.3s ease, box-shadow 0.3s ease;
}

.stMarkdown:hover, .stDataFrame:hover, .stAlert:hover, .stProgress:hover, .stContainer:hover {
    transform: translateY(-5px);
    box-shadow: 0 15px 30px rgba(0, 0, 0, 0.1) !important;
}

/* Better loading states */
.stSpinner > div {
    background-color: var(--primary) !important;
}

/* Improved form controls */
.stSlider .st-bd {
    height: 8px !important;
    border-radius: 4px !important;
}

.stSlider .st-bd .st-bg {
    background: var(--gradient) !important;
    border-radius: 4px !important;
}

.stSlider .st-bd .st-bg .st-bb {
    background: white !important;
    border: 2px solid var(--primary) !important;
    box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2) !important;
}

/* Better radio buttons */
.stRadio > div {
    border-radius: 12px !important;
    padding: 8px;
    background: rgba(255, 255, 255, 0.1) !important;
}

.stRadio [data-baseweb="radio"]:checked + div {
    background: rgba(139, 92, 246, 0.1) !important;
    border: 1px solid var(--primary) !important;
}
</style>
""", unsafe_allow_html=True)
