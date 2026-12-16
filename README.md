import streamlit as st
import pandas as pd
import random

# Page setup
st.set_page_config(page_title="Mingo's Running Coach", page_icon="🏃‍♂️", layout="centered")

# Initialize saved data in session state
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

# --- MOTIVATIONAL INTRO ---
quotes = [
    "Every easy kilometer builds the engine for your sub-20 5K. 加油 (Jiāyóu)!",
    "Discipline beats talent when talent takes a break. Stay consistent!",
    "Slow down your easy runs today so you can fly on race day.",
    "From Surigao roads to international tracks—one step at a time!"
]
st.title("🏃‍♂️ Mingo's AI Running Coach")
st.info(f"💡 **Daily Motivation:** {random.choice(quotes)}")

# --- NAVIGATION MENU ---
menu = st.sidebar.radio(
    "📋 Menu",
    ["📊 Stats & Coach Suggestions", "⏱️ Log Run & Time", "📈 Progress Tracker", "😴 Sleep & Recovery", "🍚 Eat & Hydration"]
)

# --- 1. STATS & COACH SUGGESTIONS ---
if menu == "📊 Stats & Coach Suggestions":
    st.header("📊 Current Stats & Smart Coaching")
    
    df = pd.DataFrame(st.session_state.runs)
    total_km = df["Distance (km)"].sum()
    avg_pace = df["Pace (min/km)"].mean()
    fastest_pace = df["Pace (min/km)"].min()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Distance", f"{total_km:.1f} km")
    col2.metric("Average Pace", f"{avg_pace:.2f} /km")
    col3.metric("Fastest Pace", f"{fastest_pace:.2f} /km")

    st.subheader("🧠 Coach's Next Move to Improve")
    
    # Smart rule-based coaching logic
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

# --- 2. LOG RUN & TIME ---
elif menu == "⏱️ Log Run & Time":
    st.header("⏱️ Log a New Run")
    
    day = st.selectbox("Day of Week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    run_type = st.selectbox("Workout Type", ["Easy", "Tempo", "Intervals", "Long Run", "Race"])
    shoe = st.selectbox("Running Shoe", ["361° Flame 4.5", "Qiaodan Feiying PB 4.0", "Anta G9 2", "Adizero 4 UA", "Asics"])
    distance = st.number_input("Distance (km)", min_value=0.5, max_value=42.2, value=5.0, step=0.1)
    time_min = st.number_input("Total Time (minutes)", min_value=1.0, max_value=300.0, value=30.0, step=0.5)

    if st.button("Save Run & Analyze"):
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

# --- 3. PROGRESS TRACKER ---
elif menu == "📈 Progress Tracker":
    st.header("📈 Distance & Pace Progress")
    df = pd.DataFrame(st.session_state.runs)
    
    st.subheader("Run History")
    st.dataframe(df, use_container_width=True)
    
    st.subheader("Distance per Session (km)")
    st.bar_chart(df.set_index("Day")["Distance (km)"])
    
    st.subheader("Shoe Mileage Tracker")
    shoe_mileage = df.groupby("Shoe")["Distance (km)"].sum()
    st.bar_chart(shoe_mileage)

# --- 4. SLEEP & RECOVERY ---
elif menu == "😴 Sleep & Recovery":
    st.header("😴 Sleep & Recovery Log")
    sleep = st.slider("Hours of sleep last night:", min_value=3.0, max_value=12.0, value=st.session_state.sleep_hours, step=0.5)
    soreness = st.select_slider("Leg Soreness Level:", options=["Fresh", "Slightly Tight", "Heavy", "Sore"])
    
    if st.button("Update Sleep"):
        st.session_state.sleep_hours = sleep
        if sleep >= 8.0 and soreness == "Fresh":
            st.success("🔋 **Fully Charged!** You are ready for a quality workout today.")
        elif soreness in ["Heavy", "Sore"]:
            st.warning("🧊 **Recovery Mode:** Stick to a slow recovery jog or full rest + stretching today.")
        else:
            st.info("👍 **Good to Go:** Keep your effort controlled today.")

# --- 5. EAT & HYDRATION ---
elif menu == "🍚 Eat & Hydration":
    st.header("🍚 Nutrition & Hydration")
    water = st.number_input("Glasses of water today:", min_value=0, max_value=20, value=st.session_state.hydration_glasses)
    meals = st.number_input("Balanced meals (carbs + protein like rice & eggs):", min_value=0, max_value=6, value=st.session_state.protein_meals)
    
    if st.button("Save Nutrition"):
        st.session_state.hydration_glasses = water
        st.session_state.protein_meals = meals
        st.success("✅ Nutrition updated!")
        if water < 8:
            st.warning("💧 Drink at least 8 glasses of water today—especially if you don't bring water on runs!")
        if meals >= 3:
            st.success("🍳 Great fueling! Carbs + protein will help your muscles recover faster.")
# running-coach-app
Coaches running and tracks your progress (prototype)
