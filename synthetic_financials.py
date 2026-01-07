"""
synthetic_financials.py

Generate synthetic monthly financials for a set of startups and render a Plotly dashboard
showing revenue, expenses, net profit trends and a cash runway calculation.

Usage example:
    from synthetic_financials import generate_synthetic_data, render_startup_financial_dashboard
    df, meta = generate_synthetic_data(5, months=12, seed=42)
    fig = render_startup_financial_dashboard(df, "Astra Robotics", save_html="astra_dashboard.html")

"""

import pandas as pd
import numpy as np
from datetime import datetime
from plotly.subplots import make_subplots
import plotly.graph_objects as go
import random


def generate_synthetic_data(num_startups=5, months=12, seed: int = 42):
    """Generate synthetic monthly Revenue, Expenses and Net Profit for `num_startups`.

    Returns
    -------
    df : pd.DataFrame
        Columns: ['startup', 'date', 'revenue', 'expenses', 'net_profit', 'cash']
    meta : dict
        Mapping startup -> metadata (initial_cash)
    """
    random.seed(seed)
    np.random.seed(seed)

    # basic startup names (expandable)
    base_names = [
        "Astra Robotics",
        "EcoFoods",
        "Quantum Health",
        "GreenGrid",
        "Nova AI",
        "Blue Ocean",
        "SolarEdge",
        "MediLink",
    ]
    names = base_names[:num_startups]

    # monthly dates: last `months` month-ends
    dates = pd.date_range(end=pd.Timestamp.today(), periods=months, freq='M')

    rows = []
    meta = {}

    for name in names:
        # initial cash between $80k and $2M
        initial_cash = int(random.uniform(80_000, 2_000_000))

        # base revenue and growth trend
        base = random.uniform(20_000, 300_000)
        growth_rate = random.uniform(-0.02, 0.08)  # monthly growth
        margin = random.uniform(0.05, 0.35)  # profit margin target

        cumulative_cash = initial_cash

        for i, d in enumerate(dates):
            # seasonal / cyclical factor
            season = 1 + 0.05 * np.sin(2 * np.pi * (i % 12) / 12)
            trend = (1 + growth_rate) ** i

            revenue = base * trend * season * (1 + np.random.normal(0, 0.08))
            # expenses generally follow revenue but with different noise and some fixed costs
            fixed_cost = random.uniform(5_000, 40_000)
            variable = revenue * (1 - margin) * (1 + np.random.normal(0, 0.12))
            expenses = max(0.0, fixed_cost + variable)

            net = revenue - expenses
            cumulative_cash += net

            rows.append({
                'startup': name,
                'date': d.to_pydatetime(),
                'revenue': float(round(revenue, 2)),
                'expenses': float(round(expenses, 2)),
                'net_profit': float(round(net, 2)),
                'cash': float(round(cumulative_cash, 2)),
            })

        meta[name] = {'initial_cash': initial_cash, 'final_cash': float(round(cumulative_cash, 2))}

    df = pd.DataFrame(rows)
    df.sort_values(['startup', 'date'], inplace=True)
    df.reset_index(drop=True, inplace=True)
    return df, meta


def render_startup_financial_dashboard(df: pd.DataFrame, startup_name: str, trailing_months: int = 3, save_html: str = None):
    """Create and return a Plotly dashboard (Figure) for the given startup.

    Parameters
    ----------
    df : pd.DataFrame
        Dataframe produced by generate_synthetic_data.
    startup_name : str
        Name of startup to display.
    trailing_months : int
        Use trailing N months to compute average monthly net (for runway calc).
    save_html : str or None
        If provided, the figure will be saved to the given HTML path.

    Returns
    -------
    fig : plotly.graph_objs.Figure
        Plotly figure with subplots (revenue/expenses/net, net bars, indicators)
    summary : dict
        Calculated summary values (latest revenue, expenses, net, cash, runway_months)
    """
    # filter
    sdf = df[df['startup'] == startup_name].sort_values('date')
    if sdf.empty:
        raise ValueError(f"Startup '{startup_name}' not found in DataFrame")

    # compute trailing average net (last trailing_months)
    trailing = sdf.tail(trailing_months)
    avg_monthly_net = trailing['net_profit'].mean()

    latest = sdf.iloc[-1]
    cash_now = latest['cash']
    latest_rev = latest['revenue']
    latest_exp = latest['expenses']
    latest_net = latest['net_profit']

    # runway calculation: if avg_monthly_net >= 0 => not burning
    if avg_monthly_net >= 0:
        runway_months = float('inf')
    else:
        runway_months = cash_now / (-avg_monthly_net)

    # build subplots
    # Use a 'domain' spec for the indicator row so Indicator traces are allowed
    fig = make_subplots(rows=3, cols=1, row_heights=[0.45, 0.30, 0.25], vertical_spacing=0.08,
                        specs=[[{"type": "xy"}], [{"type": "xy"}], [{"type": "domain"}]])

    # Row 1: revenue and expenses line (neon glassmorphism colors)
    fig.add_trace(go.Scatter(x=sdf['date'], y=sdf['revenue'], mode='lines+markers', name='Revenue',
                             line=dict(color='#00D4FF', width=2),
                             marker=dict(color='#00D4FF')), row=1, col=1)
    fig.add_trace(go.Scatter(x=sdf['date'], y=sdf['expenses'], mode='lines+markers', name='Expenses',
                             line=dict(color='#7F9BA6', dash='dash', width=1.5),
                             marker=dict(color='#7F9BA6')), row=1, col=1)
    fig.update_yaxes(title_text='USD', row=1, col=1)

    # Row 2: net profit bar (emerald for positive, neon red for negative)
    colors = ['#2ECC71' if v >= 0 else '#FF6B6B' for v in sdf['net_profit']]
    fig.add_trace(go.Bar(x=sdf['date'], y=sdf['net_profit'], name='Net Profit', marker_color=colors), row=2, col=1)
    fig.update_yaxes(title_text='Net (USD)', row=2, col=1)

    # Row 3: an Indicator (domain) showing Cash + delta (styled)
    delta_ref = sdf['cash'].iloc[-2] if len(sdf) > 1 else 0

    fig.add_trace(go.Indicator(mode='number+delta', value=cash_now,
                               number={'prefix': '$', 'valueformat': ',.0f', 'font': {'color': '#E6EEF8'}},
                               title={'text': f"<b>Cash (latest)</b><br>{startup_name}", 'font': {'color': '#E6EEF8'}},
                               delta={'reference': delta_ref, 'relative': False, 'increasing': {'color': '#2ECC71'}, 'decreasing': {'color': '#FF6B6B'}},
                               domain={'x': [0.02, 0.55], 'y': [0, 1]}), row=3, col=1)

    # Runway shown as a separate annotation on the same row
    runway_text = 'Growing (no burn)' if runway_months == float('inf') else f"{runway_months:.1f} months"
    fig.add_annotation(text=f"Runway (est.) — <b>{runway_text}</b>", xref='paper', yref='paper', x=0.82, y=0.12, showarrow=False, font=dict(size=13, color='#E6EEF8'), align='right')

    fig.update_layout(title_text=f"Financials: {startup_name}", template='plotly_dark', showlegend=True, height=900,
                      font=dict(color='#E6EEF8'),
                      plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                      margin=dict(t=60, b=40, l=40, r=40))

    summary = {
        'latest_revenue': latest_rev,
        'latest_expenses': latest_exp,
        'latest_net': latest_net,
        'cash_now': cash_now,
        'avg_monthly_net': avg_monthly_net,
        'runway_months': runway_months,
    }

    if save_html:
        fig.write_html(save_html, include_plotlyjs='cdn')

    # Also return fig and summary
    return fig, summary


if __name__ == '__main__':
    df, meta = generate_synthetic_data(5, months=12, seed=123)
    # pick the first startup and create a sample dashboard HTML
    startup = df['startup'].unique()[0]
    fig, summary = render_startup_financial_dashboard(df, startup, save_html=f"sample_{startup.replace(' ','_')}_dashboard.html")
    print(f"Generated sample dashboard for {startup} — summary:\n", summary)
