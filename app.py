import streamlit as st
import pandas as pd
import random

# 1. Page Setup
st.set_page_config(page_title="RunMigo", page_icon="🏃‍♂️", layout="centered")

# 2. Custom White & Green Athletic UI Styling
st.markdown("""
    <style>
    /* Header Banner */
    .brand-header {
        background: linear-gradient(135deg, #16A34A 0%, #15803D 100%);
        padding: 1.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1rem;
        box-shadow: 0 4px 12px rgba(22, 163, 74, 0.15);
    }
    .brand-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 800;
        letter-spacing: -0.5px;
    }
    .brand-header p {
        margin: 0.25rem 0 0 0;
        opacity: 0.95;
        font-size: 0.95rem;
    }

    /* Metric Stat Cards */
    div[data-testid="metric-container"] {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 5px solid #16A34A;
        padding: 12px 16px;
        border-radius: 12px;
    }

    /* Motivation Pill */
    .quote-box {
        background-color: #F0FDF4;
        border: 1px solid #BBF7D0;
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        color: #14532D;
        font-size: 0.95rem;
        margin-bottom: 1.2rem;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Initialize Saved Data in Session State
if "runs" not in st.session_state:
    st.session_state.runs = [
        {"Day": "Tuesday", "Type": "Tempo", "Distance (km)": 5.0, "Time (min)": 26.5, "Pace (min/km)": 5.30, "Shoe": "Qiaodan Feiying PB 4.0"},
        {"Day": "Wednesday", "Type": "Easy", "Distance (km)": 5.7, "Time (min)": 34.0, "Pace (min/km)": 5.96, "Shoe": "361° Flame 4.5"},
    ]
if "sleep_hours" not in st.session_state:
    st.session_state.sleep_hours = 7.5
if "hydration_glasses" not in st.session_state:
    st.session_state.hydration_glasses = 6
if "protein_meals" not in st.session_state:
    st.session_state.protein_meals = 2

# 4. Top Brand Header & Daily Motivation
st.markdown("""
    <div class="brand-header">
        <h1>🏃‍♂️ RunMigo</h1>
        <p>Your AI Running Coach & Shoe Rotation Tracker</p>
    </div>
""", unsafe_allow_html=True)

quotes = [
    "Every easy kilometer builds the engine for your sub-20 5K. 加油 (Jiāyóu)!",
    "Discipline beats talent when talent takes a break. Stay consistent!",
    "Slow down your easy runs today so you can fly on race day.",
    "From Surigao roads to international tracks—one step at a time!"
]
st.markdown(f"""
    <div class="quote-box">
        💡 <strong>Daily Motivation:</strong> {random.choice(quotes)}
    </div>
""", unsafe_allow_html=True)

# 5. Mobile-Friendly Navigation Tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Coach", 
    "⏱️ Log Run", 
    "📈 Progress", 
    "😴 Sleep", 
    "🍚 Fuel"
])

# --- TAB 1: STATS & COACH SUGGESTIONS ---
with tab1:
    st.subheader("Current Stats & Smart Coaching")
    
    df = pd.DataFrame(st.session_state.runs)
    total_km = df["Distance (km)"].sum()
    avg_pace = df["Pace (min/km)"].mean()
    fastest_pace = df["Pace (min/km)"].min()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Distance", f"{total_km:.1f} km")
    col2.metric("Average Pace", f"{avg_pace:.2f} /km")
    col3.metric("Fastest Pace", f"{fastest_pace:.2f} /km")

    st.divider()
    st.subheader("🧠 Coach's Next Move")
    
    last_run = st.session_state.runs[-1]
    if last_run["Type"] in ["Tempo", "Intervals"] and last_run["Pace (min/km)"] < 5.5:
        st.warning("⚡ **Recovery Alert:** Your last run was high intensity! Make your next run strictly **Easy (6:00–6:45/km)** or take a rest day so your legs absorb the training.")
    elif total_km < 15:
        st.success("📈 **Base Building Move:** Your weekly volume is still light. Safely add **+1 km** to your next easy run to build aerobic endurance toward your 10 km goal.")
    else:
        st.success("🔥 **Speed Sharpening Move:** Your aerobic base is looking solid! Add **4x100m relaxed strides** after your next easy run to sharpen your finishing kick.")

    if st.session_state.sleep_hours < 7.0:
        st.error(f"😴 **Sleep Warning:** You only logged {st.session_state.sleep_hours} hrs of sleep. Aim for **7.5–9 hours** tonight—muscles rebuild while you sleep!")
    if st.session_state.hydration_glasses < 8:
        st.info(f"💧 **Hydration Tip:** You're at {st.session_state.hydration_glasses}/8 glasses of water. Drink 2 more glasses before your next run in the heat!")

# --- TAB 2: LOG RUN & TIME ---
with tab2:
    st.subheader("⏱️ Log a New Run")
    
    with st.form("run_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        day = c1.selectbox("Day of Week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        run_type = c2.selectbox("Workout Type", ["Easy", "Tempo", "Intervals", "Long Run", "Race"])
        
        shoe = st.selectbox("Running Shoe", ["361° Flame 4.5", "Qiaodan Feiying PB 4.0", "Anta G9 2", "Adizero 4 UA", "Asics"])
        
        c3, c4 = st.columns(2)
        distance = c3.number_input("Distance (km)", min_value=0.5, max_value=42.2, value=5.0, step=0.1)
        time_min = c4.number_input("Total Time (minutes)", min_value=1.0, max_value=300.0, value=30.0, step=0.5)

        submitted = st.form_submit_button("Save Run & Analyze", use_container_width=True, type="primary")

    if submitted:
        pace = time_min / distance
        st.session_state.runs.append({
            "Day": day,
            "Type": run_type,
            "Distance (km)": distance,
            "Time (min)": time_min,
            "Pace (min/km)": round(pace, 2),
            "Shoe": shoe
        })
        st.success(f"✅ Saved {distance} km ({run_type}) at **{pace:.2f} min/km** in your {shoe}!")
        
        if run_type == "Easy" and pace < 6.0:
            st.warning("⚠️ That was a bit fast for an Easy run! Try slowing down to **6:00–6:45/km** next time to stay in your true aerobic zone.")

# --- TAB 3: PROGRESS TRACKER ---
with tab3:
    st.subheader("📈 Distance & Shoe Mileage")
    df = pd.DataFrame(st.session_state.runs)
    
    st.markdown("**Run History**")
    st.dataframe(df, use_container_width=True)
    
    st.markdown("**Distance per Session (km)**")
    st.bar_chart(df.set_index("Day")["Distance (km)"], color="#16A34A")
    
    st.markdown("**Shoe Mileage Tracker (km)**")
    shoe_mileage = df.groupby("Shoe")["Distance (km)"].sum()
    st.bar_chart(shoe_mileage, color="#15803D")

# --- TAB 4: SLEEP & RECOVERY ---
with tab4:
    st.subheader("😴 Sleep & Recovery Log")
    sleep = st.slider("Hours of sleep last night:", min_value=3.0, max_value=12.0, value=st.session_state.sleep_hours, step=0.5)
    soreness = st.select_slider("Leg Soreness Level:", options=["Fresh", "Slightly Tight", "Heavy", "Sore"])
    
    if st.button("Update Sleep", use_container_width=True, type="primary"):
        st.session_state.sleep_hours = sleep
        if sleep >= 8.0 and soreness == "Fresh":
            st.success("🔋 **Fully Charged!** You are ready for a quality workout today.")
        elif soreness in ["Heavy", "Sore"]:
            st.warning("🧊 **Recovery Mode:** Stick to a slow recovery jog or full rest + stretching today.")
        else:
            st.info("👍 **Good to Go:** Keep your effort controlled today.")

# --- TAB 5: EAT & HYDRATION ---
with tab5:
    st.subheader("🍚 Nutrition & Hydration")
    water = st.number_input("Glasses of water today:", min_value=0, max_value=20, value=st.session_state.hydration_glasses)
    meals = st.number_input("Balanced meals (carbs + protein like rice & eggs):", min_value=0, max_value=6, value=st.session_state.protein_meals)
    
    if st.button("Save Nutrition", use_container_width=True, type="primary"):
        st.session_state.hydration_glasses = water
        st.session_state.protein_meals = meals
        st.success("✅ Nutrition updated!")
        if water < 8:
            st.warning("💧 Drink at least 8 glasses of water today—especially if you don't bring water on runs!")
        if meals >= 3:
            st.success("🍗 **Great Fueling!** Getting 3+ balanced meals helps your muscles repair faster.")
        else:
            st.info("🥚 Aim for at least 3 balanced meals with carbs and protein to keep your energy up.")
