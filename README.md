# TensorHub Dashboard (Streamlit)

A minimal Python frontend dashboard implemented with Streamlit. It includes the pages: `HOME`, `CHAT`, `MESSAGE`, `CALENDAR`, `POST`, `EXIT` and uses a clean, neutral theme.

## Quick start

1. Create and activate your Python environment (recommended).
2. Install dependencies: `pip install -r requirements.txt`
3. Run the app: `streamlit run app.py`
4. Open the displayed local URL in your browser (usually http://localhost:8501)

## Notes
- All data is stored locally in the Streamlit session state (no database).
- `EXIT` clears local session state.
- If you want authentication, data persistence, or custom CSS refinements, tell me and I can add them.

## Startup-Investor Connect Prototype
A full prototype `startup_investor_connect.py` has been added. Features:
- Sidebar: `Startup Discovery`, `Investor Dashboard`, `Meeting Calendar`, `Networking`.
- Startup Discovery: search, industry & stage filters, inspect startups and view Profit/Loss charts (Plotly).
- Meeting Calendar: interactive date picker with available slots and "Request Meeting" actions.
- Networking: startups can post collaboration requests for others to see and respond to.
- UI improvements: improved layout, card-style lists, and refined neutral styling for better readability.
- `synthetic_financials.py`: script to generate synthetic monthly Revenue/Expenses/Net Profit for startups and a `render_startup_financial_dashboard` function that produces a Plotly dashboard and cash runway calculation. Example usage included in the file.

Quick start: `pip install -r requirements.txt` and `streamlit run startup_investor_connect.py`.
