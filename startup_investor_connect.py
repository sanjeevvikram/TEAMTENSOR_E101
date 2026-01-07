import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta, datetime
import random

st.set_page_config(page_title="Startup-Investor Connect", layout="wide")

# --- Improved styling (monochrome-friendly, card layout) ---
st.markdown(
    """
    <style>
    :root{--b:#000;--w:#fff;--muted:#666}
    /* page */
    .stApp {background: var(--w)}
    .block-container {max-width: 1200px; padding: 1.25rem 2rem}
    /* sidebar */
    [data-testid="stSidebar"]{background:var(--b); color:var(--w); padding:1rem}
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {color:var(--w)}
    /* buttons */
    button, .stButton>button {background:var(--b); color:var(--w); border:1px solid var(--b); padding:0.5rem 0.75rem; border-radius:6px}
    button:hover, .stButton>button:hover{opacity:0.9}
    /* card */
    .card {border:1px solid #000; padding:12px; border-radius:8px; margin-bottom:12px; background:#fff}
    .card .title {font-weight:700; margin-bottom:6px}
    .card .meta {color:var(--muted); font-size:13px}
    /* collaboration card */
    .collab {border:1px dashed #000; padding:12px; border-radius:8px; margin-bottom:12px; background:#fff}
    /* small helpers */
    .muted {color:var(--muted); font-size:13px}
    </style>
    """,
    unsafe_allow_html=True,
)

# --- Sample data ---
STARTUPS = [
    {
        "id": "s1",
        "name": "Astra Robotics",
        "industry": "Robotics",
        "stage": "Series A",
        "location": "Berlin",
        "revenue_history": {2019: -120, 2020: -40, 2021: 20, 2022: 80, 2023: 150},
    },
    {
        "id": "s2",
        "name": "EcoFoods",
        "industry": "FoodTech",
        "stage": "Seed",
        "location": "Nairobi",
        "revenue_history": {2019: -50, 2020: -10, 2021: 5, 2022: 30, 2023: 60},
    },
    {
        "id": "s3",
        "name": "Quantum Health",
        "industry": "HealthTech",
        "stage": "Series B",
        "location": "San Francisco",
        "revenue_history": {2019: -200, 2020: -100, 2021: 10, 2022: 60, 2023: 130},
    },
    {
        "id": "s4",
        "name": "GreenGrid",
        "industry": "Energy",
        "stage": "Series A",
        "location": "London",
        "revenue_history": {2019: -10, 2020: -5, 2021: 10, 2022: 40, 2023: 120},
    },
]

INDUSTRIES = sorted(list({s["industry"] for s in STARTUPS}))
STAGES = sorted(list({s["stage"] for s in STARTUPS}))

# --- Session state initialization ---
if "meetings" not in st.session_state:
    st.session_state.meetings = []  # list of dicts {investor, startup_id, date, slot}
if "collab_requests" not in st.session_state:
    st.session_state.collab_requests = []  # list of dicts {startup, title, desc, industry}
if "watched" not in st.session_state:
    st.session_state.watched = []  # list of startup ids


# Helper: safe rerun for Streamlit versions without `experimental_rerun`

def safe_rerun():
    try:
        st.experimental_rerun()
    except Exception:
        st.session_state['_rerun_flag'] = not st.session_state.get('_rerun_flag', False)

# --- Helper functions ---

def startup_df():
    df = pd.DataFrame(STARTUPS)
    df = df[["id", "name", "industry", "stage", "location"]]
    return df


def show_financials(startup):
    rev = startup["revenue_history"]
    years = sorted(rev.keys())
    vals = [rev[y] for y in years]
    df = pd.DataFrame({"year": years, "profit": vals})
    fig = px.line(df, x="year", y="profit", markers=True, title=f"Profit/Loss — {startup['name']}")
    fig.update_traces(line_color='black', marker=dict(color='black'))
    fig.update_layout(yaxis_title="Profit / Loss (k USD)", template='plotly_white', font_color='black', height=360, margin=dict(t=40,b=10))
    st.plotly_chart(fig, use_container_width=True)


# --- Sidebar navigation ---
st.sidebar.title("Startup-Investor Connect")
page = st.sidebar.radio("Navigation", ["Startup Discovery", "Investor Dashboard", "Meeting Calendar", "Networking"]) 

# --- Startup Discovery ---
if page == "Startup Discovery":
    st.title("Startup Discovery")
    st.write("Search and filter startups. Use the cards to inspect and watch startups.")

    left, main = st.columns([1, 3])
    with left:
        st.header("Filters")
        q = st.text_input("Search by name or location")
        inds = st.multiselect("Industry", INDUSTRIES, key="f_inds")
        stages = st.multiselect("Stage", STAGES, key="f_stages")
        st.markdown("---")
        st.subheader("Quick actions")
        if st.button("Clear filters"):
            # clear keys and rerun
            st.session_state.pop("f_inds", None)
            st.session_state.pop("f_stages", None)
            safe_rerun()
        st.write("Watched:", len(st.session_state.watched))

    with main:
        st.header("Startups")
        df = startup_df()
        if q:
            df = df[df["name"].str.contains(q, case=False) | df["location"].str.contains(q, case=False)]
        if inds:
            df = df[df["industry"].isin(inds)]
        if stages:
            df = df[df["stage"].isin(stages)]

        # card-style list
        for s in STARTUPS:
            if s["id"] not in df["id"].values:
                continue
            c = f"""
            <div class="card">
                <div class="title">{s["name"]}</div>
                <div class="meta">{s["industry"]} • {s["stage"]} • {s["location"]}</div>
            </div>
            """
            st.markdown(c, unsafe_allow_html=True)
            cols = st.columns([3,1])
            with cols[0]:
                if st.button("Inspect", key=f"inspect_{s['id']}"):
                    st.session_state._inspect = s["id"]
                    safe_rerun()
            with cols[1]:
                if s["id"] in st.session_state.watched:
                    if st.button("Unwatch", key=f"unwatch_{s['id']}"):
                        st.session_state.watched.remove(s["id"])
                        safe_rerun()
                else:
                    if st.button("Watch", key=f"watch_{s['id']}"):
                        st.session_state.watched.append(s["id"])
                        safe_rerun()

        st.markdown("---")
        st.subheader("Inspect Startup")
        sel_id = st.session_state.get("_inspect", None)
        if sel_id:
            startup = next(s for s in STARTUPS if s["id"] == sel_id)
            st.markdown(f"**{startup['name']}** — {startup['industry']} • {startup['stage']} • {startup['location']}")
            show_financials(startup)
        else:
            sel = st.selectbox("Choose startup", options=[(s["id"], s["name"]) for s in STARTUPS], format_func=lambda t: t[1])
            if sel:
                startup = next(s for s in STARTUPS if s["id"] == sel[0])
                st.markdown(f"**{startup['name']}** — {startup['industry']} • {startup['stage']} • {startup['location']}")
                show_financials(startup)

# --- Investor Dashboard ---
elif page == "Investor Dashboard":
    st.title("Investor Dashboard")
    investor_name = st.text_input("Investor name", value="Investor Alpha")
    st.metric("Watched Startups", len(st.session_state.watched))

    st.markdown("---")
    st.subheader("Watched Startups")
    if st.session_state.watched:
        for sid in st.session_state.watched:
            s = next(x for x in STARTUPS if x["id"] == sid)
            with st.expander(f"{s['name']} — {s['industry']}"):
                st.write(f"Stage: {s['stage']} — Location: {s['location']}")
                show_financials(s)
                if st.button("Request Meeting with this startup", key=f"req_{sid}"):
                    # pre-fill a meeting request for today
                    slot_time = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d 10:00")
                    st.session_state.meetings.append({"investor": investor_name, "startup_id": sid, "date": str(date.today() + timedelta(days=1)), "slot": slot_time})
                    st.success("Meeting requested — check Meeting Calendar")
    else:
        st.info("No startups on your watchlist yet. Go to Startup Discovery to add.")

    st.markdown("---")
    st.subheader("Recent Meeting Requests")
    if st.session_state.meetings:
        for m in st.session_state.meetings:
            sname = next(x['name'] for x in STARTUPS if x['id'] == m['startup_id'])
            st.markdown(f"- **{m['date']} {m['slot']}** — {sname} (requested by {m['investor']})")
    else:
        st.write("No meeting requests yet.")

# --- Meeting Calendar ---
elif page == "Meeting Calendar":
    st.title("Meeting Calendar")
    st.write("See available pitch slots and request meetings.")

    # prepare slots for next 14 days
    start = date.today()
    dates = [start + timedelta(days=i) for i in range(0, 14)]

    chosen_date = st.date_input("Select date", value=start, min_value=start, max_value=start + timedelta(days=365))

    # create some sample slots for chosen_date
    def generate_slots(d):
        base = ["09:00", "10:00", "11:00", "14:00", "15:00"]
        random.seed(int(d.strftime("%Y%m%d")))
        available = [t for t in base if random.random() > 0.25]
        return available

    slots = generate_slots(chosen_date)
    st.write(f"Available slots on **{chosen_date.strftime('%Y-%m-%d')}**:")
    inv = st.text_input("Your name for request", value="Investor", key="calendar_inv")
    if not slots:
        st.write("No slots available for this date.")
    else:
        slot_cols = st.columns(len(slots))
        for idx, s in enumerate(slots):
            with slot_cols[idx]:
                if st.button(f"{s}", key=f"slot_{chosen_date}_{s}"):
                    st.session_state.meetings.append({"investor": inv or "Investor", "startup_id": random.choice(STARTUPS)["id"], "date": str(chosen_date), "slot": s})
                    st.success(f"Requested {s} on {chosen_date.strftime('%Y-%m-%d')}")
                    safe_rerun()

    st.markdown("---")
    st.subheader("Your Upcoming Meetings")
    if st.session_state.meetings:
        for m in st.session_state.meetings:
            sname = next(x['name'] for x in STARTUPS if x['id'] == m['startup_id'])
            st.markdown(f"- **{m['date']} {m['slot']}** — {sname} (requested by {m['investor']})")
    else:
        st.write("You have no meetings scheduled.")

# --- Networking ---
elif page == "Networking":
    st.title("Networking — Collaboration Requests")
    st.write("Startups can post requests to find partners or collaborators.")

    with st.form("collab_form"):
        company = st.selectbox("Your startup", options=[s['name'] for s in STARTUPS])
        title = st.text_input("Request title")
        desc = st.text_area("Description")
        industry = st.selectbox("Industry", options=INDUSTRIES)
        submitted = st.form_submit_button("Post Collaboration Request")
        if submitted and title and desc:
            st.session_state.collab_requests.insert(0, {"startup": company, "title": title, "desc": desc, "industry": industry, "time": datetime.now().strftime('%Y-%m-%d %H:%M:%S')})
            st.success("Collaboration request posted")
            safe_rerun()

    st.markdown("---")
    st.subheader("Recent Requests")
    if st.session_state.collab_requests:
        for r in st.session_state.collab_requests:
            card = f'''
            <div class="collab">
              <div style="display:flex; justify-content:space-between; align-items:center;">
                <div><strong>{r['title']}</strong> <span class="muted">• {r['industry']}</span></div>
                <div class="muted">{r['time']}</div>
              </div>
              <div style="margin-top:8px;"><em>{r['startup']}</em></div>
              <div style="margin-top:10px;">{r['desc']}</div>
            </div>
            '''
            st.markdown(card, unsafe_allow_html=True)
    else:
        st.write("No collaboration requests yet.")

# --- Footer ---
st.markdown("---")
st.caption("Prototype: Startup-Investor Connect — Demo only (session-local data)")


# --- Quick run note ---
if __name__ == '__main__':
    st.write('Open this file with `streamlit run startup_investor_connect.py`)')
