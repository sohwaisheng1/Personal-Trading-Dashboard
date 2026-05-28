import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date
import os

st.set_page_config(
    page_title="Trading Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Google Font ── */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* ── Root palette ── */
:root {
    --bg-base:    #0d0f14;
    --bg-card:    #151820;
    --bg-input:   #1c2030;
    --border:     #252a3a;
    --accent:     #3b82f6;
    --accent-dim: #1d3a6e;
    --green:      #22c55e;
    --green-dim:  #14532d;
    --red:        #ef4444;
    --red-dim:    #7f1d1d;
    --gold:       #f59e0b;
    --text-1:     #f1f5f9;
    --text-2:     #94a3b8;
    --text-3:     #475569;
    --radius:     10px;
}

/* ── Global resets ── */
html, body, [class*="css"], .stApp {
    font-family: 'DM Sans', sans-serif !important;
    background-color: var(--bg-base) !important;
    color: var(--text-1) !important;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg-card) !important;
    border-right: 1px solid var(--border) !important;
}
[data-testid="stSidebar"] * { color: var(--text-1) !important; }
[data-testid="stSidebar"] .stRadio > label { color: var(--text-2) !important; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; }
[data-testid="stSidebar"] .stRadio div[data-testid="stMarkdownContainer"] p { font-weight: 500; }
[data-testid="stSidebar"] [data-testid="stRadio"] > div { gap: 2px; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: var(--radius) !important;
    padding: 8px 14px !important;
    transition: background 0.15s;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover { background: var(--bg-input) !important; }

/* ── Main content area ── */
.main .block-container { padding: 2rem 2.5rem 3rem !important; max-width: 1400px; }

/* ── Headings ── */
h1 { font-size: 1.6rem !important; font-weight: 700 !important; letter-spacing: -0.02em; }
h2, h3 { font-size: 1.1rem !important; font-weight: 600 !important; color: var(--text-1) !important; }
p, li { color: var(--text-2) !important; }

/* ── Metric cards ── */
[data-testid="stMetric"] {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    padding: 18px 20px !important;
}
[data-testid="stMetricLabel"] { font-size: 0.72rem !important; font-weight: 500; text-transform: uppercase; letter-spacing: 0.07em; color: var(--text-2) !important; }
[data-testid="stMetricValue"] { font-size: 1.5rem !important; font-weight: 700; color: var(--text-1) !important; font-family: 'JetBrains Mono', monospace !important; }
[data-testid="stMetricDelta"] { font-size: 0.8rem !important; font-weight: 500; }

/* ── Buttons ── */
.stButton > button {
    background: var(--accent) !important;
    color: #fff !important;
    border: none !important;
    border-radius: var(--radius) !important;
    padding: 10px 22px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.01em;
    transition: opacity 0.15s, transform 0.1s;
}
.stButton > button:hover { opacity: 0.88 !important; transform: translateY(-1px); }
.stButton > button:active { transform: translateY(0); }

/* ── Inputs & selects ── */
.stTextInput > div > div > input,
.stNumberInput > div > div > input,
.stTextArea > div > textarea,
.stSelectbox > div > div {
    background: var(--bg-input) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    color: var(--text-1) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput > div > div > input:focus,
.stNumberInput > div > div > input:focus,
.stTextArea > div > textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(59,130,246,0.15) !important;
}
label[data-testid="stWidgetLabel"] {
    font-size: 0.78rem !important;
    font-weight: 500;
    color: var(--text-2) !important;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* ── Date input ── */
.stDateInput input { background: var(--bg-input) !important; border-color: var(--border) !important; color: var(--text-1) !important; }

/* ── Dataframe / table ── */
[data-testid="stDataFrame"] {
    border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
    overflow: hidden;
}
.stDataFrame iframe { background: var(--bg-card) !important; }

/* ── Info / success / error alerts ── */
.stAlert {
    border-radius: var(--radius) !important;
    border-left-width: 3px !important;
    font-size: 0.88rem !important;
}

/* ── Dividers ── */
hr { border-color: var(--border) !important; margin: 1.5rem 0 !important; }

/* ── Caption ── */
.stCaption { font-size: 0.72rem !important; color: var(--text-3) !important; }

/* ── Section header pill ── */
.section-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: var(--accent-dim);
    color: var(--accent) !important;
    border-radius: 999px;
    padding: 4px 14px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 1rem;
}

/* ── Stat card helper ── */
.stat-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    text-align: center;
}
.stat-card .sc-label { font-size: 0.72rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.07em; color: #64748b; margin-bottom: 4px; }
.stat-card .sc-value { font-size: 1.6rem; font-weight: 700; font-family: 'JetBrains Mono', monospace; color: #f1f5f9; }
.stat-card .sc-sub { font-size: 0.78rem; color: #64748b; margin-top: 2px; }

/* ── Plotly chart container ── */
[data-testid="stPlotlyChart"] { border-radius: var(--radius); overflow: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Plotly theme config ────────────────────────────────────────────────────
PLOTLY_LAYOUT = dict(
    paper_bgcolor="#151820",
    plot_bgcolor="#151820",
    font=dict(family="DM Sans", color="#94a3b8"),
    margin=dict(l=20, r=20, t=40, b=20),
    xaxis=dict(gridcolor="#252a3a", linecolor="#252a3a"),
    yaxis=dict(gridcolor="#252a3a", linecolor="#252a3a"),
    legend=dict(bgcolor="#151820", bordercolor="#252a3a", borderwidth=1),
)

# ── File paths ─────────────────────────────────────────────────────────────
POSITIONS_FILE = "my_positions.csv"
HISTORY_FILE   = "trade_history.csv"

def load_positions():
    if os.path.exists(POSITIONS_FILE):
        return pd.read_csv(POSITIONS_FILE)
    return pd.DataFrame(columns=[
        'Entry Date','Symbol','Type','Quantity',
        'Entry Price','Current Price','Strategy','Notes'
    ])

def load_history():
    if os.path.exists(HISTORY_FILE):
        return pd.read_csv(HISTORY_FILE)
    return pd.DataFrame(columns=[
        'Close Date','Symbol','Type','Quantity','Entry Price',
        'Exit Price','P/L (MYR)','P/L %','Strategy','Notes'
    ])

# ── Session state ──────────────────────────────────────────────────────────
if 'positions'       not in st.session_state: st.session_state.positions       = load_positions()
if 'history'         not in st.session_state: st.session_state.history         = load_history()
if 'monthly_income'  not in st.session_state: st.session_state.monthly_income  = 0.0
if 'total_capital'   not in st.session_state: st.session_state.total_capital   = 50000.0

# ── Sidebar ────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='padding:4px 0 20px'>
        <div style='font-size:1.2rem;font-weight:700;color:#f1f5f9;letter-spacing:-0.02em'>
            📈 TradeTrack
        </div>
        <div style='font-size:0.72rem;color:#475569;margin-top:2px'>Personal Portfolio Manager</div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "NAVIGATION",
        ["Overview", "Add Position", "Current Positions",
         "Close Position", "Trade History", "Strategies & Income", "Performance"],
        label_visibility="visible"
    )
    st.divider()
    st.markdown(f"""
    <div style='font-size:0.72rem;color:#475569;padding:4px 0'>
        Capital: <span style='color:#f1f5f9;font-family:JetBrains Mono,monospace;font-weight:600'>
        MYR {st.session_state.total_capital:,.0f}</span><br>
        Open positions: <span style='color:#f1f5f9;font-weight:600'>{len(st.session_state.positions)}</span>
    </div>
    """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
#  OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
if page == "Overview":
    st.markdown("<div class='section-pill'>📊 Overview</div>", unsafe_allow_html=True)
    st.markdown("## Portfolio at a Glance")

    pos = st.session_state.positions
    total_capital  = st.session_state.total_capital
    open_positions = len(pos)
    total_value    = (pos['Quantity'] * pos['Current Price']).sum() if not pos.empty else 0
    unreal_pl      = ((pos['Current Price'] - pos['Entry Price']) * pos['Quantity']).sum() if not pos.empty else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Capital",          f"MYR {total_capital:,.0f}")
    c2.metric("Open Positions",         open_positions)
    c3.metric("Portfolio Value",        f"MYR {total_value:,.0f}")
    c4.metric("Unrealized P/L",
              f"MYR {unreal_pl:,.0f}",
              delta=f"{(unreal_pl/total_value*100):.1f}%" if total_value > 0 else "0%")

    st.markdown("<br>", unsafe_allow_html=True)

    if not pos.empty:
        col_a, col_b = st.columns([1, 1])
        with col_a:
            fig_pie = px.pie(
                pos, names='Symbol',
                values=pos['Quantity'] * pos['Current Price'],
                title="Allocation by Market Value",
                hole=0.55,
                color_discrete_sequence=px.colors.sequential.Blues_r
            )
            fig_pie.update_layout(**PLOTLY_LAYOUT, showlegend=True)
            fig_pie.update_traces(
                textfont_color="#f1f5f9",
                marker=dict(line=dict(color="#0d0f14", width=2))
            )
            st.plotly_chart(fig_pie, use_container_width=True)

        with col_b:
            df_bar = pos.copy()
            df_bar['Market Value'] = df_bar['Quantity'] * df_bar['Current Price']
            df_bar['Unreal P/L']   = (df_bar['Current Price'] - df_bar['Entry Price']) * df_bar['Quantity']
            colors = ['#22c55e' if v >= 0 else '#ef4444' for v in df_bar['Unreal P/L']]
            fig_bar = go.Figure(go.Bar(
                x=df_bar['Symbol'], y=df_bar['Unreal P/L'],
                marker_color=colors,
                text=[f"MYR {v:,.0f}" for v in df_bar['Unreal P/L']],
                textposition='outside', textfont=dict(color='#94a3b8', size=11)
            ))
            fig_bar.update_layout(**PLOTLY_LAYOUT, title="Unrealized P/L by Symbol",
                                  showlegend=False, yaxis_tickprefix="MYR ")
            st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info("No open positions yet. Add your first position to see portfolio charts.")

# ══════════════════════════════════════════════════════════════════════════════
#  ADD POSITION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Add Position":
    st.markdown("<div class='section-pill'>➕ New Trade</div>", unsafe_allow_html=True)
    st.markdown("## Add Position")

    with st.container():
        c1, c2 = st.columns(2)
        entry_date = c1.date_input("Entry Date", value=date.today())
        symbol     = c2.text_input("Ticker Symbol", placeholder="e.g. MAYBANK, CIMB, TENAGA").upper()

        c3, c4, c5 = st.columns(3)
        asset_type  = c3.selectbox("Asset Type", ["Stock", "ETF"])
        quantity    = c4.number_input("Quantity", min_value=1, value=100, step=1)
        entry_price = c5.number_input("Entry Price (MYR)", min_value=0.01, value=8.50, step=0.01, format="%.2f")

        current_price = st.number_input("Current Price (MYR)", min_value=0.01, value=8.80, step=0.01, format="%.2f")

        # Live preview
        if entry_price > 0 and quantity > 0:
            unreal = (current_price - entry_price) * quantity
            pct    = (unreal / (entry_price * quantity)) * 100
            color  = "#22c55e" if unreal >= 0 else "#ef4444"
            sign   = "+" if unreal >= 0 else ""
            st.markdown(f"""
            <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                        padding:14px 20px;margin:8px 0 16px;display:flex;gap:32px;align-items:center'>
                <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                                 letter-spacing:0.06em'>Cost Basis</div>
                     <div style='font-family:JetBrains Mono,monospace;font-size:1rem;
                                 font-weight:600;color:#f1f5f9'>MYR {entry_price*quantity:,.2f}</div></div>
                <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                                 letter-spacing:0.06em'>Unrealized P/L</div>
                     <div style='font-family:JetBrains Mono,monospace;font-size:1rem;
                                 font-weight:600;color:{color}'>{sign}MYR {unreal:,.2f} ({sign}{pct:.1f}%)</div></div>
            </div>
            """, unsafe_allow_html=True)

        strategy = st.text_input("Strategy / Setup", placeholder="e.g. Breakout, Value, Swing")
        notes    = st.text_area("Notes / Reason for Entry", placeholder="Why are you entering this trade?", height=90)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("💾 Save Position", type="primary"):
            if symbol:
                new_row = pd.DataFrame([{
                    'Entry Date': entry_date, 'Symbol': symbol, 'Type': asset_type,
                    'Quantity': quantity, 'Entry Price': entry_price,
                    'Current Price': current_price, 'Strategy': strategy, 'Notes': notes
                }])
                st.session_state.positions = pd.concat(
                    [st.session_state.positions, new_row], ignore_index=True)
                st.session_state.positions.to_csv(POSITIONS_FILE, index=False)
                st.success(f"✅ **{symbol}** position saved successfully!")
            else:
                st.error("Please enter a ticker symbol.")

# ══════════════════════════════════════════════════════════════════════════════
#  CURRENT POSITIONS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Current Positions":
    st.markdown("<div class='section-pill'>📂 Positions</div>", unsafe_allow_html=True)
    st.markdown("## Open Positions")

    if not st.session_state.positions.empty:
        df = st.session_state.positions.copy()
        df['Market Value']   = df['Quantity'] * df['Current Price']
        df['Unrealized P/L'] = (df['Current Price'] - df['Entry Price']) * df['Quantity']
        df['P/L %']          = (df['Unrealized P/L'] / (df['Entry Price'] * df['Quantity'])) * 100

        # Summary strip
        total_mv = df['Market Value'].sum()
        total_pl = df['Unrealized P/L'].sum()
        pl_color = "#22c55e" if total_pl >= 0 else "#ef4444"
        st.markdown(f"""
        <div style='display:flex;gap:20px;margin-bottom:16px'>
            <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                        padding:14px 24px;flex:1;text-align:center'>
                <div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Total Market Value</div>
                <div style='font-family:JetBrains Mono,monospace;font-size:1.2rem;
                             font-weight:700;color:#f1f5f9'>MYR {total_mv:,.2f}</div>
            </div>
            <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                        padding:14px 24px;flex:1;text-align:center'>
                <div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Total Unrealized P/L</div>
                <div style='font-family:JetBrains Mono,monospace;font-size:1.2rem;
                             font-weight:700;color:{pl_color}'>MYR {total_pl:+,.2f}</div>
            </div>
            <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                        padding:14px 24px;flex:1;text-align:center'>
                <div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Positions Open</div>
                <div style='font-family:JetBrains Mono,monospace;font-size:1.2rem;
                             font-weight:700;color:#f1f5f9'>{len(df)}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(
            df.style.format({
                'Entry Price': "MYR {:.2f}", 'Current Price': "MYR {:.2f}",
                'Market Value': "MYR {:,.2f}", 'Unrealized P/L': "MYR {:,.2f}", 'P/L %': "{:.1f}%"
            }).applymap(
                lambda v: 'color: #22c55e' if isinstance(v, float) and v > 0
                     else 'color: #ef4444' if isinstance(v, float) and v < 0 else '',
                subset=['Unrealized P/L', 'P/L %']
            ),
            use_container_width=True, height=400
        )
    else:
        st.info("No open positions yet. Add your first position from the sidebar.")

# ══════════════════════════════════════════════════════════════════════════════
#  CLOSE POSITION
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Close Position":
    st.markdown("<div class='section-pill'>🔒 Close Trade</div>", unsafe_allow_html=True)
    st.markdown("## Close a Position")

    if not st.session_state.positions.empty:
        symbol_list     = st.session_state.positions['Symbol'].unique()
        selected_symbol = st.selectbox("Select Position to Close", symbol_list)
        row = st.session_state.positions[
            st.session_state.positions['Symbol'] == selected_symbol
        ].iloc[0]

        # Position summary card
        cost_basis = row['Entry Price'] * row['Quantity']
        st.markdown(f"""
        <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                    padding:16px 22px;margin:8px 0 18px;display:flex;gap:40px'>
            <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Symbol</div>
                 <div style='font-size:1.1rem;font-weight:700;color:#f1f5f9'>{selected_symbol}</div></div>
            <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Quantity</div>
                 <div style='font-family:JetBrains Mono,monospace;font-size:1rem;
                             font-weight:600;color:#f1f5f9'>{row["Quantity"]:,}</div></div>
            <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Entry Price</div>
                 <div style='font-family:JetBrains Mono,monospace;font-size:1rem;
                             font-weight:600;color:#f1f5f9'>MYR {row["Entry Price"]:.2f}</div></div>
            <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Cost Basis</div>
                 <div style='font-family:JetBrains Mono,monospace;font-size:1rem;
                             font-weight:600;color:#f1f5f9'>MYR {cost_basis:,.2f}</div></div>
        </div>
        """, unsafe_allow_html=True)

        exit_price  = st.number_input("Exit Price (MYR)", min_value=0.01,
                                      value=float(row['Current Price']), step=0.01, format="%.2f")

        # Live P/L preview
        pl      = (exit_price - row['Entry Price']) * row['Quantity']
        pl_pct  = (pl / cost_basis) * 100 if cost_basis > 0 else 0
        pl_col  = "#22c55e" if pl >= 0 else "#ef4444"
        sign    = "+" if pl >= 0 else ""
        st.markdown(f"""
        <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                    padding:14px 22px;margin:8px 0 16px;display:flex;gap:40px;align-items:center'>
            <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Realized P/L</div>
                 <div style='font-family:JetBrains Mono,monospace;font-size:1.3rem;
                             font-weight:700;color:{pl_col}'>{sign}MYR {pl:,.2f}</div></div>
            <div><div style='font-size:0.7rem;color:#475569;text-transform:uppercase;
                             letter-spacing:0.06em'>Return</div>
                 <div style='font-family:JetBrains Mono,monospace;font-size:1.3rem;
                             font-weight:700;color:{pl_col}'>{sign}{pl_pct:.1f}%</div></div>
        </div>
        """, unsafe_allow_html=True)

        close_notes = st.text_area("Closing Notes / Comments", placeholder="Why are you exiting?", height=80)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("✅ Confirm Close Position", type="primary"):
            pl_final     = (exit_price - row['Entry Price']) * row['Quantity']
            pl_pct_final = (pl_final / cost_basis) * 100 if cost_basis > 0 else 0

            close_record = pd.DataFrame([{
                'Close Date': datetime.now().date(), 'Symbol': selected_symbol,
                'Type': row['Type'], 'Quantity': row['Quantity'],
                'Entry Price': row['Entry Price'], 'Exit Price': exit_price,
                'P/L (MYR)': round(pl_final, 2), 'P/L %': round(pl_pct_final, 1),
                'Strategy': row['Strategy'], 'Notes': close_notes
            }])
            st.session_state.history = pd.concat(
                [st.session_state.history, close_record], ignore_index=True)
            st.session_state.history.to_csv(HISTORY_FILE, index=False)

            st.session_state.positions = st.session_state.positions[
                st.session_state.positions['Symbol'] != selected_symbol
            ].reset_index(drop=True)
            st.session_state.positions.to_csv(POSITIONS_FILE, index=False)

            st.success(f"✅ **{selected_symbol}** closed — Realized P/L: **MYR {pl_final:,.2f}**")
    else:
        st.info("No open positions to close.")

# ══════════════════════════════════════════════════════════════════════════════
#  TRADE HISTORY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Trade History":
    st.markdown("<div class='section-pill'>📜 History</div>", unsafe_allow_html=True)
    st.markdown("## Closed Trades")

    if not st.session_state.history.empty:
        hist = st.session_state.history.copy()
        total_realized = hist['P/L (MYR)'].sum()
        wins           = len(hist[hist['P/L (MYR)'] > 0])
        losses         = len(hist[hist['P/L (MYR)'] <= 0])
        win_rate       = (wins / len(hist)) * 100 if len(hist) > 0 else 0
        tr_color       = "#22c55e" if total_realized >= 0 else "#ef4444"

        # Summary strip
        st.markdown(f"""
        <div style='display:flex;gap:16px;margin-bottom:20px'>
            <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                        padding:14px 24px;flex:1;text-align:center'>
                <div style='font-size:0.7rem;color:#475569;text-transform:uppercase;letter-spacing:0.06em'>Total Realized P/L</div>
                <div style='font-family:JetBrains Mono,monospace;font-size:1.2rem;font-weight:700;color:{tr_color}'>MYR {total_realized:+,.2f}</div>
            </div>
            <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                        padding:14px 24px;flex:1;text-align:center'>
                <div style='font-size:0.7rem;color:#475569;text-transform:uppercase;letter-spacing:0.06em'>Win Rate</div>
                <div style='font-family:JetBrains Mono,monospace;font-size:1.2rem;font-weight:700;color:#3b82f6'>{win_rate:.0f}%</div>
            </div>
            <div style='background:#151820;border:1px solid #252a3a;border-radius:10px;
                        padding:14px 24px;flex:1;text-align:center'>
                <div style='font-size:0.7rem;color:#475569;text-transform:uppercase;letter-spacing:0.06em'>Wins / Losses</div>
                <div style='font-family:JetBrains Mono,monospace;font-size:1.2rem;font-weight:700;color:#f1f5f9'>{wins}W / {losses}L</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.dataframe(
            hist.style.format({
                'Entry Price': "MYR {:.2f}", 'Exit Price': "MYR {:.2f}",
                'P/L (MYR)': "MYR {:,.2f}", 'P/L %': "{:.1f}%"
            }).applymap(
                lambda v: 'color: #22c55e' if isinstance(v, (int, float)) and v > 0
                     else 'color: #ef4444' if isinstance(v, (int, float)) and v < 0 else '',
                subset=['P/L (MYR)', 'P/L %']
            ),
            use_container_width=True
        )
    else:
        st.info("No closed trades yet. Close a position to see history here.")

# ══════════════════════════════════════════════════════════════════════════════
#  STRATEGIES & INCOME
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Strategies & Income":
    st.markdown("<div class='section-pill'>💰 Income & Capital</div>", unsafe_allow_html=True)
    st.markdown("## Strategies & Income")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Monthly Net Income")
        new_income = st.number_input(
            "Your Monthly Net Income (MYR)",
            value=st.session_state.monthly_income, min_value=0.0, step=100.0
        )
        if st.button("💾 Save Income"):
            st.session_state.monthly_income = new_income
            st.success("Monthly income saved!")

    with col2:
        st.markdown("#### Trading Capital")
        new_capital = st.number_input(
            "Total Trading Capital (MYR)",
            value=st.session_state.total_capital, min_value=0.0, step=1000.0
        )
        if st.button("💾 Update Capital"):
            st.session_state.total_capital = new_capital
            st.success("Capital updated!")

    st.divider()
    st.markdown("#### Projected Trading Income")
    expected = st.number_input("Expected Monthly Trading Income (MYR)", min_value=0.0, value=1500.0, step=100.0)

    if st.session_state.monthly_income > 0:
        pct = (expected / st.session_state.monthly_income) * 100
        st.metric("Trading vs Salary", f"{pct:.1f}%",
                  delta=f"MYR {expected:,.0f} / month target")

        # Gauge-style bar
        capped = min(pct, 100)
        bar_col = "#22c55e" if pct >= 50 else "#f59e0b" if pct >= 25 else "#3b82f6"
        st.markdown(f"""
        <div style='margin-top:12px'>
            <div style='display:flex;justify-content:space-between;
                        font-size:0.72rem;color:#475569;margin-bottom:6px'>
                <span>0%</span><span>50%</span><span>100%</span>
            </div>
            <div style='background:#1c2030;border-radius:999px;height:10px;overflow:hidden'>
                <div style='width:{capped}%;height:100%;background:{bar_col};
                            border-radius:999px;transition:width 0.4s ease'></div>
            </div>
            <div style='text-align:right;font-size:0.72rem;color:{bar_col};
                        margin-top:4px;font-weight:600'>{pct:.1f}% of salary</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Set your monthly income above to see the trading income ratio.")

# ══════════════════════════════════════════════════════════════════════════════
#  PERFORMANCE
# ══════════════════════════════════════════════════════════════════════════════
elif page == "Performance":
    st.markdown("<div class='section-pill'>📈 Performance</div>", unsafe_allow_html=True)
    st.markdown("## Performance Summary")

    if not st.session_state.history.empty:
        hist = st.session_state.history.copy()
        total_realized = hist['P/L (MYR)'].sum()
        wins           = len(hist[hist['P/L (MYR)'] > 0])
        win_rate       = (wins / len(hist)) * 100 if len(hist) > 0 else 0
        avg_win        = hist[hist['P/L (MYR)'] > 0]['P/L (MYR)'].mean() if wins > 0 else 0
        avg_loss       = hist[hist['P/L (MYR)'] <= 0]['P/L (MYR)'].mean() if (len(hist) - wins) > 0 else 0

        c1, c2, c3, c4 = st.columns(4)
        pl_delta_color = "normal" if total_realized >= 0 else "inverse"
        c1.metric("Total Realized P/L",  f"MYR {total_realized:+,.0f}")
        c2.metric("Win Rate",            f"{win_rate:.1f}%")
        c3.metric("Avg Win",             f"MYR {avg_win:,.0f}")
        c4.metric("Avg Loss",            f"MYR {avg_loss:,.0f}")

        st.markdown("<br>", unsafe_allow_html=True)

        col_a, col_b = st.columns([3, 2])

        with col_a:
            hist['Close Date'] = pd.to_datetime(hist['Close Date'])
            hist_sorted = hist.sort_values('Close Date')
            hist_sorted['Cumulative P/L'] = hist_sorted['P/L (MYR)'].cumsum()

            fig_line = go.Figure()
            fig_line.add_trace(go.Scatter(
                x=hist_sorted['Close Date'], y=hist_sorted['Cumulative P/L'],
                mode='lines+markers',
                line=dict(color='#3b82f6', width=2.5),
                marker=dict(size=6, color='#3b82f6'),
                fill='tozeroy',
                fillcolor='rgba(59,130,246,0.1)',
                name='Cumulative P/L'
            ))
            fig_line.update_layout(**PLOTLY_LAYOUT, title="Cumulative P/L Over Time",
                                   yaxis_tickprefix="MYR ")
            st.plotly_chart(fig_line, use_container_width=True)

        with col_b:
            bar_colors = ['#22c55e' if v > 0 else '#ef4444' for v in hist['P/L (MYR)']]
            fig_bar = go.Figure(go.Bar(
                x=hist['Symbol'], y=hist['P/L (MYR)'],
                marker_color=bar_colors,
                text=[f"MYR {v:+,.0f}" for v in hist['P/L (MYR)']],
                textposition='outside', textfont=dict(color='#94a3b8', size=10)
            ))
            fig_bar.update_layout(**PLOTLY_LAYOUT, title="P/L by Trade",
                                  showlegend=False, yaxis_tickprefix="MYR ")
            st.plotly_chart(fig_bar, use_container_width=True)

        # Strategy breakdown
        if 'Strategy' in hist.columns and hist['Strategy'].notna().any():
            strat_df = hist.groupby('Strategy', as_index=False)['P/L (MYR)'].sum()
            strat_df = strat_df[strat_df['Strategy'] != ''].sort_values('P/L (MYR)', ascending=False)
            if not strat_df.empty:
                st.markdown("#### P/L by Strategy")
                fig_strat = px.bar(
                    strat_df, x='Strategy', y='P/L (MYR)',
                    color='P/L (MYR)',
                    color_continuous_scale=['#ef4444', '#1c2030', '#22c55e']
                )
                fig_strat.update_layout(**PLOTLY_LAYOUT, showlegend=False,
                                        yaxis_tickprefix="MYR ")
                st.plotly_chart(fig_strat, use_container_width=True)
    else:
        st.info("Close some trades to start seeing performance analytics.")

# ── Footer ─────────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
st.caption("TradeTrack · Personal Trading Dashboard · Manual Entry · Data saved locally")
