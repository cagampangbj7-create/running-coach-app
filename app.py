import streamlit as st
import pandas as pd
import random
import requests

# 1. Page Setup
st.set_page_config(page_title="RunMigo", page_icon="🏃‍♂️", layout="centered")

# 2. Duolingo-Inspired Green & Bold Small-Caps UI Styling
st.markdown("""
    <style>
    @import url('https://googleapis.com');

    /* Global Bold Small-Caps Font (Excluding Streamlit Material Icons) */
    html, body, p, h1, h2, h3, label, button, div[data-testid="stMarkdownContainer"] {
        font-family: 'Nunito', sans-serif !important;
        font-weight: 800 !important;
        font-variant: small-caps !important;
        letter-spacing: 0.4px;
    }

    /* Protect Streamlit built-in icons from font overrides */
    span[data-testid="stIconMaterial"], .material-symbols-rounded, i {
        font-family: 'Material Symbols Rounded' !important;
        font-variant: normal !important;
        font-weight: normal !important;
        letter-spacing: normal !important;
    }

    /* Keep text inputs & AI coach paragraphs easy to read */
    .stTextInput input, .stNumberInput input, .stAlert p, .stAlert li {
        font-variant: normal !important;
        font-weight: 700 !important;
    }

    /* Duolingo Feather Green Header Card */
    .brand-header {
        background-color: #58CC02;
        border: 2px solid #46A302;
        border-bottom: 6px solid #46A302;
        padding: 1.4rem 1.5rem;
        border-radius: 20px;
        color: #FFFFFF;
        margin-bottom: 1.2rem;
    }
    .brand-header h1 {
        margin: 0;
        font-size: 2.2rem;
        font-weight: 900 !important;
        font-variant: small-caps !important;
        letter-spacing: 0.8px;
    }
    .brand-header p {
        margin: 0.3rem 0 0 0;
        font-size: 1rem;
        opacity: 0.95;
    }

    /* Duolingo Quest / Motivation Card */
    .quote-box {
        background-color: #FFFFFF;
        border: 2px solid #E5E5E5;
        border-bottom: 5px solid #E5E5E5;
        border-radius: 18px;
        padding: 1rem 1.2rem;
        color: #3C3C3C;
        font-size: 1rem;
        margin-bottom: 1.3rem;
    }

    /* Chunky Metric Cards */
    div[data-testid="metric-container"] {
        background-color: #FFFFFF;
        border: 2px solid #E5E5E5;
        border-bottom: 5px solid #58CC02;
        padding: 14px 16px;
        border-radius: 18px;
    }
    div[data-testid="stMetricValue"] {
        color: #58CC02 !important;
        font-weight: 900 !important;
    }

    /* Duolingo 3D Tactile Primary Buttons */
    div.stButton > button[kind="primary"],
    div[data-testid="stFormSubmitButton"] > button {
        background-color: #58CC02 !important;
        color: #FFFFFF !important;
        border: 2px solid #46A302 !important;
        border-bottom: 5px solid #46A302 !important;
        border-radius: 16px !important;
        font-weight: 900 !important;
        font-variant: small-caps !important;
        font-size: 1.05rem !important;
        padding: 0.6rem 1.2rem !important;
    }

    /* Duolingo 3D Secondary Buttons */
    div.stButton > button[kind="secondary"] {
        background-color: #FFFFFF !important;
        color: #1CB0F6 !important;
        border: 2px solid #E5E5E5 !important;
        border-bottom: 5px solid #CECECE !important;
        border-radius: 16px !important;
        font-weight: 900 !important;
        font-variant: small-caps !important;
        font-size: 1.05rem !important;
    }

    /* Rounded Input Boxes & Selectors */
    div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div {
        border-radius: 14px !important;
        border: 2px solid #E5E5E5 !important;
        background-color: #F7F7F7 !important;
    }    /* Duolingo-Style Sidebar Rectangular Menu Pills */
    section[data-testid="stSidebar"] div[role="radiogroup"] {
        gap: 8px !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        background-color: #FFFFFF !important;
        border: 2px solid #E5E5E5 !important;
        border-bottom: 4px solid #E5E5E5 !important;
        border-radius: 14px !important;
        padding: 10px 14px !important;
        width: 100% !important;
        cursor: pointer !important;
        transition: all 0.1s ease !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
        display: none !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
        background-color: #E6F9D8 !important;
        border: 2px solid #58CC02 !important;
        border-bottom: 4px solid #46A302 !important;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
        color: #46A302 !important;
        font-weight: 900 !important;
    }

    </style>
""", unsafe_allow_html=True)

# 3. Direct Gemini API Helper (Supports new AQ. keys)
def ask_gemini(prompt_text):
    api_key = st.secrets.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "⚠️ Missing GEMINI_API_KEY in Streamlit Secrets."
    
    base =  "https://generativelanguage.googleapis.com"
    endpoint = f"{base}/v1beta/models/gemini-3.5-flash-lite:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt_text}]}]
    }
    response = requests.post(endpoint, json=payload, timeout=30)
    if response.status_code == 200:
        data = response.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]
    else:
        return f"⚠️ API Error ({response.status_code}): {response.text}"

# 4. Initialize Saved Data in Session State
def verify_shoe(shoe_name):
    api_key = st.secrets.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return True, shoe_name  # Skip check if API key isn't set
    
    prompt = f"""
    Is "{shoe_name}" a real running shoe brand/model (including global or Chinese running brands like Nike, Adidas, Asics, Hoka, Anta, 361, Qiaodan, Xtep, Li-Ning)?
    Reply ONLY in this exact format:
    YES | Official Clean Name
    or
    NO | Short friendly reason
    """
    reply = ask_gemini(prompt).strip()
    if reply.upper().startswith("YES"):
        clean_name = reply.split("|", 1)[1].strip() if "|" in reply else shoe_name
        return True, clean_name
    else:
        reason = reply.split("|", 1)[1].strip() if "|" in reply else "That doesn't look like a real running shoe."
        return False, reason
# --- AUTO CLOUD STORAGE (SUPABASE) ---
def get_sb_headers():
    key = st.secrets.get("SUPABASE_KEY", "").strip()
    return {
        "apikey": key,
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json"
    }

def load_cloud_runs():
    url = st.secrets.get("SUPABASE_URL", "").strip()
    if not url:
        return []
    res = requests.get(f"{url}/rest/v1/runs?select=*&order=id.asc", headers=get_sb_headers(), timeout=10)
    if res.status_code == 200:
        return [{
            "Day": r["day"], "Type": r["run_type"], "Distance (km)": r["distance"],
            "Time (min)": r["time_min"], "Pace (min/km)": r["pace"], "Shoe": r["shoe"]
        } for r in res.json()]
    return []

def save_cloud_run(day, run_type, distance, time_min, pace, shoe):
    url = st.secrets.get("SUPABASE_URL", "").strip()
    if url:
        requests.post(f"{url}/rest/v1/runs", headers=get_sb_headers(), timeout=10, json={
            "day": day, "run_type": run_type, "distance": distance,
            "time_min": time_min, "pace": round(pace, 2), "shoe": shoe
        })

def load_cloud_shoes():
    url = st.secrets.get("SUPABASE_URL", "").strip()
    if not url:
        return []
    res = requests.get(f"{url}/rest/v1/shoes?select=name&order=id.desc", headers=get_sb_headers(), timeout=10)
    return [r["name"] for r in res.json()] if res.status_code == 200 else []

def save_cloud_shoe(shoe_name):
    url = st.secrets.get("SUPABASE_URL", "").strip()
    if url:
        requests.post(f"{url}/rest/v1/shoes", headers=get_sb_headers(), timeout=10, json={"name": shoe_name})

if "runs" not in st.session_state:
    st.session_state.runs = load_cloud_runs()

if "shoe_list" not in st.session_state:
    default_shoes = [
        "361° Flame 4.5",
        "Qiaodan Feiying PB 4.0",
        "Anta G9 2",
        "Adizero 4 UA",
        "Asics Novablast / Gel",
        "Nike Pegasus 41",
        "Nike Vaporfly / Alphafly",
        "Adidas Adios Pro 3 / Boston 12",
        "Hoka Clifton / Mach 6",
        "New Balance Rebel v4",
        "Xtep 160X Series",
        "Li-Ning Feidian / Red Hare"
    ]
    st.session_state.shoe_list = list(dict.fromkeys(load_cloud_shoes() + default_shoes))


if "sleep_hours" not in st.session_state:
    st.session_state.sleep_hours = 0.0
if "hydration_glasses" not in st.session_state:
    st.session_state.hydration_glasses = 0
if "protein_meals" not in st.session_state:
    st.session_state.protein_meals = 0
if "ai_advice" not in st.session_state:
    st.session_state.ai_advice = ""

# 5. Top Brand Header & Daily Motivation
st.markdown("""
    <div class="brand-header">
        <h1>🏃‍♂️ RunMigo AI</h1>
        <p>Powered by Gemini • Smart Running Coach & Shoe Rotation Tracker</p>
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

# 6. Mobile-Friendly Navigation & Quick Shoe Adder in Sidebar
page = st.sidebar.radio(
    "Menu", ["coach migo", "⏱️ Log Run", "📈 Progress", "😴 Sleep", "🍚 Fuel"]
)

st.sidebar.divider()
with st.sidebar.expander("👟 Manage Shoe Rotation"):
    sidebar_new_shoe = st.text_input("Add a new shoe:", placeholder="e.g., Anta C202 5 GT")
    if st.button("➕ Add to Rotation", use_container_width=True):
        clean_name = sidebar_new_shoe.strip()
        if clean_name:
            with st.spinner("Checking shoe model..."):
                is_real, result = verify_shoe(clean_name)
            if not is_real:
                st.error(f"❌ Invalid shoe: {result}")
            elif result not in st.session_state.shoe_list:
                st.session_state.shoe_list.insert(0, result)
                save_cloud_shoe(result)
                st.success(f"✅ Verified & added **{result}**!")
            else:
                st.info("Already in your list!")

# --- TAB 1: LIVE GEMINI AI COACH ---
if page == "coach migo":
    st.subheader("Current Stats & Gemini Coaching")
    
    if len(st.session_state.runs) == 0:
        total_km, avg_pace, fastest_pace = 0.0, 0.0, 0.0
        df = pd.DataFrame(columns=["Day", "Type", "Distance (km)", "Time (min)", "Pace (min/km)", "Shoe"])
    else:
        df = pd.DataFrame(st.session_state.runs)
        total_km = df["Distance (km)"].sum()
        avg_pace = df["Pace (min/km)"].mean()
        fastest_pace = df["Pace (min/km)"].min()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Distance", f"{total_km:.1f} km")
    col2.metric("Average Pace", f"{avg_pace:.2f} /km")
    col3.metric("Fastest Pace", f"{fastest_pace:.2f} /km")

    st.divider()
    st.subheader("🧠 Ask Coach Migo")

    if "GEMINI_API_KEY" not in st.secrets:
        st.warning("⚠️ Add `GEMINI_API_KEY` in Streamlit App Settings → Secrets to turn on live AI coaching!")
    else:
        shoe_summary = df.groupby("Shoe")["Distance (km)"].sum().to_dict()
        athlete_context = f"""
        You are Coach Migo, an encouraging, practical running coach for a student-athlete training on roads and tracks.
        Current logged runs: {st.session_state.runs}
        Total distance: {total_km:.1f} km | Average pace: {avg_pace:.2f} min/km | Fastest pace: {fastest_pace:.2f} min/km
        Shoe mileage so far: {shoe_summary}
        Sleep last night: {st.session_state.sleep_hours} hrs | Hydration: {st.session_state.hydration_glasses} glasses | Balanced meals: {st.session_state.protein_meals}
        Keep advice concise, actionable, and easy to read on a phone screen using short bullet points.
        """

        if st.button("✨ Analyze My Stats & Plan Next Workout", use_container_width=True, type="primary"):
            with st.spinner("Analyzing your runs, shoes, and recovery..."):
                st.session_state.ai_advice = ask_gemini(
                    athlete_context + "\nAnalyze my recent runs, shoe rotation, sleep, and hydration, then give me my exact next workout and recovery tip."
                )

        user_question = st.text_input("Or ask your coach anything (e.g., pacing, shoes, recovery, or Python tips):")
        if st.button("Ask Coach", use_container_width=True):
            if user_question.strip():
                with st.spinner("Thinking..."):
                    st.session_state.ai_advice = ask_gemini(
                        athlete_context + f"\nAthlete question: {user_question}"
                    )

        if st.session_state.ai_advice:
            st.markdown(f"""
                <div class="ai-card">
                    <strong>🤖 Coach says:</strong><br><br>
                    {st.session_state.ai_advice}
                </div>
            """, unsafe_allow_html=True)

# --- TAB 2: LOG RUN & TIME ---
elif page == "⏱️ Log Run":
    st.subheader("⏱️ log a new run")
    
    # Users can type to SEARCH existing shoes, or pick "➕ add new shoe..."
    shoe_options = st.session_state.shoe_list + ["➕ add new shoe..."]
    selected_shoe = st.selectbox("running shoe (search list or pick 'add new shoe')", shoe_options)
    
    custom_shoe_name = ""
    if selected_shoe == "➕ add new shoe...":
        custom_shoe_name = st.text_input("enter your shoe brand & model:", placeholder="e.g., Anta C202 5 GT")

    with st.form("run_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        day = c1.selectbox("day of week", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
        run_type = c2.selectbox("workout type", ["Easy", "Tempo", "Intervals", "Long Run", "Race"])
        
        c3, c4 = st.columns(2)
        distance = c3.number_input("distance (km)", min_value=0.5, max_value=42.2, value=5.0, step=0.1)
        time_min = c4.number_input("total time (minutes)", min_value=1.0, max_value=300.0, value=30.0, step=0.5)

        submitted = st.form_submit_button("save run & analyze", use_container_width=True, type="primary")

    if submitted:
        raw_shoe = custom_shoe_name.strip() if selected_shoe == "➕ add new shoe..." else selected_shoe.strip()
        
        if not raw_shoe:
            st.error("⚠️ Please enter a running shoe name first!")
            st.stop()

        # Verify with Gemini if the shoe is not already in our verified list
        if raw_shoe not in st.session_state.shoe_list:
            with st.spinner("Checking if that running shoe exists..."):
                is_real, result = verify_shoe(raw_shoe)
            if not is_real:
                st.error(f"❌ Couldn't save run: {result}")
                st.stop()
            final_shoe = result
            st.session_state.shoe_list.insert(0, final_shoe)
            save_cloud_shoe(final_shoe)
        else:
            final_shoe = raw_shoe

        pace = time_min / distance
        st.session_state.runs.append({
            "Day": day,
            "Type": run_type,
            "Distance (km)": distance,
            "Time (min)": time_min,
            "Pace (min/km)": round(pace, 2),
            "Shoe": final_shoe
        })
        save_cloud_run(day, run_type, distance, time_min, pace, final_shoe)
        st.success(f"✅ Saved {distance} km ({run_type}) at **{pace:.2f} min/km** in your **{final_shoe}**!")

# --- TAB 3: PROGRESS TRACKER ---
elif page == "📈 Progress":
    st.subheader("📈 Distance & Shoe Mileage")
    
    if len(st.session_state.runs) == 0:
        st.info("🏃‍♂️ No runs logged yet! Go to **⏱️ Log Run** or upload a backup CSV below.")
        df = pd.DataFrame(columns=["Day", "Type", "Distance (km)", "Time (min)", "Pace (min/km)", "Shoe"])
    else:
        df = pd.DataFrame(st.session_state.runs)
        st.markdown("**Run History**")
        st.dataframe(df, use_container_width=True)
        
        st.markdown("**Distance per Session (km)**")
        st.bar_chart(df.set_index("Day")["Distance (km)"], color="#58CC02")
        
        st.markdown("**Shoe Mileage Tracker (km)**")
        shoe_mileage = df.groupby("Shoe")["Distance (km)"].sum()
        st.bar_chart(shoe_mileage, color="#46A302")

    st.subheader("💾 Backup & Restore Runs")
    
    # Download current runs as CSV
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="⬇️ Download Runs Backup (CSV)",
        data=csv_data,
        file_name="runmigo_logs.csv",
        mime="text/csv",
        use_container_width=True
    )

    # Upload saved CSV to restore runs
    uploaded_file = st.file_uploader("⬆️ Restore Runs from CSV", type=["csv"])
    if uploaded_file is not None:
        restored_df = pd.read_csv(uploaded_file)
        st.session_state.runs = restored_df.to_dict(orient="records")
        st.success("✅ Runs restored! Refreshing stats...")
        st.rerun()

# --- TAB 4: SLEEP & RECOVERY ---
elif page == "😴 Sleep":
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
elif page == "🍚 Fuel":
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
