import streamlit as st
import pandas as pd
from datetime import datetime
from synthetic_financials import generate_synthetic_data, render_startup_financial_dashboard

st.set_page_config(page_title="TENSOR-HUB", layout="wide")

# Dark Glassmorphism theme + Neon accents
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');
    :root { --bg: #0E1117; --glass: rgba(26,28,35,0.55); --glass-strong: rgba(26,28,35,0.72); --electric: #00D4FF; --emerald: #50C878; --danger: #FF6B6B; --muted: #9AA4B2; }

    /* Brand header */
    .brand-header {font-size:28px; font-weight:800; letter-spacing:2px; text-transform:uppercase; color:#E6EEF8; margin-bottom:8px}
    [data-testid="stSidebar"] h1 {font-weight:800; letter-spacing:1px;}
    [data-testid="stSidebar"] .css-1d391kg {font-weight:800;}


    /* base */
    html, body, .stApp {background: var(--bg); color: #E6EEF8; font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial}
    .block-container {max-width: 1200px; padding: 1.25rem 2rem}

    /* sidebar - glass */
    [data-testid="stSidebar"] {background: rgba(26,28,35,0.5); color: #E6EEF8; padding:1rem; border-radius:12px; backdrop-filter: blur(10px); border:1px solid rgba(80,200,120,0.06); box-shadow: 0 8px 30px rgba(0,0,0,0.35)}
    [data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {color:#fff}
    /* Active nav - glowing emerald circle */
    [data-testid="stSidebar"] label[role="option"] {position: relative; padding-left: 34px; margin: 6px 0; display: inline-block}
    [data-testid="stSidebar"] label[role="option"]::before {content: ''; position: absolute; left: 8px; top: 50%; transform: translateY(-50%); width: 14px; height: 14px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.08); background: transparent; transition: all 0.18s ease}
    [data-testid="stSidebar"] label[aria-checked="true"]::before {background: var(--emerald); box-shadow: 0 0 12px rgba(80,200,120,0.36); transform: scale(1.08); border-color: rgba(80,200,120,0.2)}
    /* keep a subtle selected background for readability */
    [data-testid="stSidebar"] label[aria-checked="true"] {background: rgba(80,200,120,0.06); color:#E6EEF8; border-radius:8px; padding:6px 8px}

    /* buttons - electric accent */
    button, .stButton>button {background: var(--emerald); color:#021012; border-radius:10px; padding:0.5rem 0.9rem; border:none; box-shadow: 0 6px 20px rgba(80,200,120,0.08)}
    button:hover, .stButton>button:hover {transform: translateY(-1px); box-shadow: 0 10px 30px rgba(80,200,120,0.12)}

    /* inputs */
    input, textarea, .stTextInput>div>input {background: rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.06); color: #E6EEF8; border-radius:8px; padding:8px}

    /* headings */
    h1,h2,h3,h4{color:#E6EEF8}

    /* Cards - glass style */
    .card-grid {display: grid; gap: 18px; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); margin-top: 8px}
    .card {background: rgba(26,28,35,0.45); border:1px solid rgba(80,200,120,0.06); padding:14px; border-radius:12px; backdrop-filter: blur(10px); color: #E6EEF8; box-shadow: 0 6px 18px rgba(2,6,9,0.45)}
    .card .title {font-weight:700; font-size:16px}
    .card .meta {color:var(--muted); font-size:13px}
    .card .big {font-weight:800; font-size:18px; margin-top:8px}
    .tag {display:inline-block; padding:6px 10px; border-radius:999px; background: rgba(255,255,255,0.02); color:var(--muted); font-size:12px}

    /* Profit / loss badges */
    .profit {color: var(--emerald); font-weight:700}
    .loss {color: var(--danger); font-weight:700}

    /* muted text */
    .muted{color:var(--muted)}

    /* chat/message tweaks */
    .message-card {background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01)); border-radius:10px; padding:12px}

    /* Success metrics */
    .stAlert { border-left: 4px solid var(--emerald); padding-left:12px; }
    .stAlert div[role='status'] { color: #E6EEF8; background: rgba(80,200,120,0.02); }

    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar navigation
st.sidebar.title("TENSOR-HUB")
page = st.sidebar.radio("Navigation", ["HOME", "CHAT", "MESSAGE", "CALENDAR", "POST", "EXIT"])

# Initialize session state stores
if "chat" not in st.session_state:
    st.session_state.chat = []
if "posts" not in st.session_state:
    st.session_state.posts = []
if "events" not in st.session_state:
    st.session_state.events = []
if "tasks" not in st.session_state:
    st.session_state.tasks = {
        "HOME": [{"title": "Welcome to HOME", "done": False}, {"title": "Set up profile", "done": False}],
        "CHAT": [{"title": "Say hi in CHAT", "done": False}],
        "MESSAGE": [{"title": "Send a demo message", "done": False}],
        "CALENDAR": [{"title": "Add an event", "done": False}],
        "POST": [{"title": "Create a post", "done": False}],
    }

# Helper: safe rerun for Streamlit versions without `experimental_rerun`

def safe_rerun():
    try:
        st.experimental_rerun()
    except Exception:
        # fallback: toggle a small session-state flag to trigger re-run behavior
        st.session_state['_rerun_flag'] = not st.session_state.get('_rerun_flag', False)




# Helper to render tasks for a page
def render_tasks(page_name: str):
    st.subheader("Tasks")
    tasks = st.session_state.tasks.get(page_name, [])

    for i, t in enumerate(tasks):
        col1, col2 = st.columns([0.05, 0.95])
        with col1:
            checked = st.checkbox(f"task-{page_name}-{i}", value=t["done"], key=f"{page_name}_task_{i}", label_visibility='collapsed')
            st.session_state.tasks[page_name][i]["done"] = checked
        with col2:
            if checked:
                st.markdown(f"<span style='text-decoration:line-through;color:#777'>{t['title']}</span>", unsafe_allow_html=True)
            else:
                st.markdown(t["title"])

    new_task = st.text_input("Add task", key=f"{page_name}_newtask")
    if st.button("Add task", key=f"{page_name}_addtask") and new_task:
        st.session_state.tasks.setdefault(page_name, []).append({"title": new_task, "done": False})
        safe_rerun()


# Pages
# Global brand header
st.markdown("<div class='brand-header'>TENSOR-HUB</div>", unsafe_allow_html=True)
if page == "HOME":

    st.title("HOME — Synthetic Financials")
    st.write("Generate and inspect a synthetic dataset for multiple startups (monthly Revenue, Expenses, Net Profit for the last 12 months).")

    # Controls
    col1, col2, col3 = st.columns([1,1,1])
    with col1:
        n = st.number_input("Number of startups", min_value=1, max_value=8, value=5, step=1)
    with col2:
        seed = st.number_input("Random seed", value=123, step=1)
    with col3:
        if st.button("Generate synthetic data"):
            df, meta = generate_synthetic_data(num_startups=n, months=12, seed=int(seed))
            st.session_state['synthetic_df'] = df
            st.session_state['synthetic_meta'] = meta
            safe_rerun()

    # Auto-generate on first load
    if 'synthetic_df' not in st.session_state:
        df, meta = generate_synthetic_data(num_startups=n, months=12, seed=int(seed))
        st.session_state['synthetic_df'] = df
        st.session_state['synthetic_meta'] = meta

    df = st.session_state['synthetic_df']

    # Startups (card grid)
    st.subheader("Startups")
    latest = df.sort_values(['startup', 'date']).groupby('startup').last().reset_index()

    cols_per_row = 3
    n = len(latest)
    if n == 0:
        st.write("No data available")
    else:
        # render cards in rows
        for i in range(0, n, cols_per_row):
            row = st.columns(cols_per_row)
            subset = latest.iloc[i:i+cols_per_row]
            for j, rec in enumerate(subset.to_dict('records')):
                with row[j]:
                    name = rec['startup']
                    # compute runway from last 3 months
                    srows = df[df['startup'] == name].sort_values('date')
                    avg_net = srows['net_profit'].tail(3).mean()
                    cash_now = srows['cash'].iloc[-1]
                    if avg_net >= 0:
                        runway_text = 'Growing (no burn)'
                    else:
                        runway_text = f"{cash_now/(-avg_net):.1f} months"

                    # prepare HTML-safe net display to avoid nested f-strings/backslashes
                    if rec['net_profit'] >= 0:
                        net_html = f"${rec['net_profit']:,.0f}"
                    else:
                        net_html = f"<span class='loss'>${rec['net_profit']:,.0f}</span>"

                    card = f"""
                    <div class='card'>
                        <div style='display:flex;justify-content:space-between;align-items:center'>
                            <div class='title'>{name}</div>
                            <div class='meta'>{pd.to_datetime(rec['date']).strftime('%Y-%m')}</div>
                        </div>
                        <div class='big'>${rec['revenue']:,.0f}</div>
                        <div class='meta'>Net: <span class='profit'>{net_html}</span> • Cash: ${rec['cash']:,.0f}</div>
                        <div style='margin-top:10px; display:flex; justify-content:space-between; align-items:center;'>
                            <div class='tag'>Runway: {runway_text}</div>
                            <div></div>
                        </div>
                    </div>
                    """
                    st.markdown(card, unsafe_allow_html=True)
                    col_inspect, col_connect = st.columns([1,1])
                    with col_inspect:
                        if st.button("Inspect", key=f"inspect_card_{name}"):
                            st.session_state['synthetic_inspect'] = name
                            safe_rerun()
                    with col_connect:
                        if st.button("Connect", key=f"connect_{name}"):
                            st.success(f"Connection request sent to {name}")
                            st.session_state.setdefault('connections', []).append(name)
                            safe_rerun()

    # show inspector (below cards)
    selected = st.session_state.get('synthetic_inspect', None)
    if selected:
        st.markdown("---")
        st.subheader(f"Inspect: {selected}")
        fig, ssummary = render_startup_financial_dashboard(df, selected)
        st.plotly_chart(fig, use_container_width=True)
        st.markdown("**Summary:**")
        st.json(ssummary)


elif page == "CHAT":
    st.title("CHAT")
    st.write("Type messages below (this is a simple local mock chat).")

    for msg in st.session_state.chat:
        st.markdown(f"**{msg['who']}**: {msg['text']}")

    with st.form("chat_form", clear_on_submit=True):
        name = st.text_input("Name", value="User", key="chat_name")
        text = st.text_input("Message", key="chat_text")
        submitted = st.form_submit_button("Send")
        if submitted and text:
            st.session_state.chat.append({"who": name, "text": text, "time": datetime.now()})
            safe_rerun()

    render_tasks("CHAT")

elif page == "MESSAGE":
    st.title("MESSAGE")
    st.write("Simple message composer and task list.")

    contact = st.text_input("To (contact)", key="msg_to")
    body = st.text_area("Message body", key="msg_body")

    if st.button("Send Message", key="send_msg") and contact and body:
        st.success(f"Message sent to {contact}")
    render_tasks("MESSAGE")

elif page == "CALENDAR":
    st.title("CALENDAR")
    st.write("Add events to the simple calendar (local storage).")

    date = st.date_input("Event date")
    desc = st.text_input("Event description")
    if st.button("Add Event", key="add_event") and desc:
        st.session_state.events.append({"date": str(date), "desc": desc})
        st.success("Event added")

    st.subheader("Events")
    for e in st.session_state.events:
        st.markdown(f"- **{e['date']}**: {e['desc']}")

    render_tasks("CALENDAR")

elif page == "POST":
    st.title("POST")
    st.write("Write a short post and publish it locally.")

    content = st.text_area("Post content", key="post_content")
    if st.button("Post", key="do_post") and content:
        st.session_state.posts.insert(0, {"content": content, "time": datetime.now()})
        st.success("Posted")

    st.subheader("Recent Posts")
    for p in st.session_state.posts:
        st.markdown(f"**{p['time'].strftime('%Y-%m-%d %H:%M:%S')}** — {p['content']}")

    render_tasks("POST")

elif page == "EXIT":
    st.title("EXIT")
    st.warning("This will clear the session (local app state).")
    if st.button("Confirm Exit / Clear session"):
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        safe_rerun()

    st.markdown("If you want a graceful sign-out integration (with auth), I can add that next.")


# Footer
st.markdown("---")
st.caption("TENSOR-HUB Dashboard — Python / Streamlit demo")
