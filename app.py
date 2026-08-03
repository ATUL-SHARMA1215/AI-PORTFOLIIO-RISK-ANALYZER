print("### RUNNING THIS APP.PY ###")
from operator import index

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import traceback
print("APP FILE:",__file__,flush=True)

from services.ai_portfolio_rebalancer import portfolio_rebalancer
from services.stock_rating import ai_stock_rating
from services.ai_portfolio_advisor import portfolio_advisor
from services.export_portfolio import export_excel, export_pdf
from auth.auth_service import create_user_table
from auth.login import login
from auth.register import register
from services.portfolio_manager_service import refresh_prices
from services.optimization_service import optimize_portfolio 
from services.monte_carlo_service import monte_carlo_simulation
from services.rebalancing_service import rebalance_suggestions
from services.recommendation_service import portfolio_recommendation
from services.risk_ai_service import ai_risk_analysis
from services.correlation_service import correlation_matrix
from services.live_market_services import live_market_data
from services.sector_service import sector_allocation
from services.performance_service import portfolio_history
from services.risk_service import portfolio_volatility
from services.diversification_services import diversification_metrics
from services.metrices_service import (
    sharpe_ratio,
    max_drawdown,
    value_at_risk
)
from database.portfolio_db import (
    create_portfolio_table,
    create_transaction_table,
    save_transaction,
    get_transactions,
    update_portfolio_holdings,
    save_portfolio,
    get_average_buy_price,
    get_total_realised_profit,
    get_portfolios,
    load_portfolio,
    delete_portfolio,
    rename_portfolio,
    favorite_portfolio,
    unfavorite_portfolio
    )    

# ==========================================================
# PAGE CONFIGURATION
# ==========================================================
st.set_page_config(
    page_title="AI Portfolio Risk Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)
# ----------------------------
# AUTHENTICATION
# ----------------------------

create_user_table()
create_portfolio_table()
create_transaction_table()
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if not st.session_state.logged_in:
    menu = st.sidebar.radio(
        "Authentication",
        ["Login", "Register"]
        )
    if menu == "Login":
        login()
    else:
        register()
    st.stop()
# ======================================================
# PORTFOLIO BUILDER
# ======================================================

st.sidebar.header("🛠️ Portfolio Builder")

ticker = st.sidebar.text_input(
    "Stock Symbol",
    value="AAPL"
).upper()

quantity = st.sidebar.number_input(
    "Quantity",
    min_value=1,
    value=5
)
st.sidebar.divider()
# ======================================================
# SAVE PORTFOLIO
# ======================================================

st.sidebar.divider()
st.sidebar.subheader("💾 Save Portfolio")

portfolio_name = st.sidebar.text_input(
    "Portfolio Name",
    key="portfolio_name"
)

if st.sidebar.button(
    "💾 Save Portfolio",
    key="save_new_portfolio"
):
    try:
        username = st.session_state.get("username")
        name = portfolio_name.strip()

        # ---------------------------------------------
        # Validate user
        # ---------------------------------------------
        if not username:
            st.sidebar.error("User session not found.")

        # ---------------------------------------------
        # Validate portfolio name
        # ---------------------------------------------
        elif not name:
            st.sidebar.warning("Enter a portfolio name.")

        # ---------------------------------------------
        # Validate portfolio
        # ---------------------------------------------
        elif (
            "portfolio" not in st.session_state
            or st.session_state.portfolio is None
            or st.session_state.portfolio.empty
        ):
            st.sidebar.warning(
                "Your portfolio is empty. Add a stock first."
            )

        else:
            # Work from the CURRENT portfolio
            current_portfolio = (
                st.session_state.portfolio.copy()
            )

            # -----------------------------------------
            # Clean symbols
            # -----------------------------------------
            current_portfolio["Symbol"] = (
                current_portfolio["Symbol"]
                .astype(str)
                .str.strip()
                .str.upper()
            )

            # -----------------------------------------
            # Clean quantities
            # -----------------------------------------
            current_portfolio["Quantity"] = (
                pd.to_numeric(
                    current_portfolio["Quantity"],
                    errors="coerce"
                )
                .fillna(0)
                .astype(int)
            )

            # Remove invalid holdings
            current_portfolio = current_portfolio[
                (current_portfolio["Symbol"] != "")
                & (current_portfolio["Quantity"] > 0)
            ].copy()

            if current_portfolio.empty:
                st.sidebar.warning(
                    "There are no valid holdings to save."
                )

            else:
                # -------------------------------------
                # Combine duplicate symbols
                # -------------------------------------
                current_portfolio = (
                    current_portfolio
                    .groupby(
                        "Symbol",
                        as_index=False
                    )["Quantity"]
                    .sum()
                )

                symbols = (
                    current_portfolio["Symbol"]
                    .tolist()
                )

                quantities = (
                    current_portfolio["Quantity"]
                    .astype(int)
                    .tolist()
                )

                # -------------------------------------
                # Save complete portfolio to SQLite
                # -------------------------------------
                portfolio_id = save_portfolio(
                    username,
                    name,
                    symbols,
                    quantities
                )

                # -------------------------------------
                # Remember this as active portfolio
                # -------------------------------------
                if portfolio_id is not None:
                    st.session_state[
                        "active_portfolio_id"
                    ] = portfolio_id

                print(
                    "\n========== PORTFOLIO SAVED ==========",
                    flush=True
                )

                print(
                    f"Username: {username}",
                    flush=True
                )

                print(
                    f"Portfolio name: {name}",
                    flush=True
                )

                print(
                    f"Portfolio ID: {portfolio_id}",
                    flush=True
                )

                print(
                    f"Holdings: "
                    f"{list(zip(symbols, quantities))}",
                    flush=True
                )

                print(
                    "=====================================\n",
                    flush=True
                )

                st.sidebar.success(
                    f"Portfolio '{name}' saved successfully!"
                )

                st.rerun()

    except Exception as e:
        st.sidebar.error(
            f"Could not save portfolio: "
            f"{type(e).__name__}: {e}"
        )

        print(
            f"SAVE PORTFOLIO ERROR: "
            f"{type(e).__name__}: {e}",
            flush=True
        )

        traceback.print_exc()
st.sidebar.subheader("📂 My Portfolios")

saved = get_portfolios(st.session_state.username)

if saved:
    for pid, name, favorite, created_at in saved:
        col1, col2, col3, col4 = st.sidebar.columns([4, 1,1, 1])
        with col1:
            if st.button(f"📁 {name}", key=f"load_{pid}"):

        # Load symbols + quantities from SQLite
                holdings = load_portfolio(pid)
                if not holdings:

                    st.sidebar.warning(
                        f"Portfolio '{name}' has no holdings."
                        )
                else:
            # FIRST create the DataFrame
                    loaded_portfolio = pd.DataFrame(
                        holdings,
                        columns=["Symbol", "Quantity"]
                        )

            # THEN fetch Current Price / Total Value
                    loaded_portfolio = refresh_prices(
                        loaded_portfolio
                        )

            # Store portfolio in Streamlit session
                    st.session_state.portfolio = loaded_portfolio

            # Remember which saved portfolio is active
                    st.session_state.active_portfolio_id = pid
                    st.session_state.active_portfolio_name = name
                    print(
                        f"Loaded portfolio: "
                        f"ID={pid}, "
                        f"name={name}, "
                        f"holdings={len(loaded_portfolio)}",
                        flush=True
                        )
                    st.rerun()
        st.sidebar.caption(f"📅 {created_at}")
        with col2:
            if st.button("🗑️", key=f"delete_{pid}"):
                delete_portfolio(pid)
                st.rerun()
        with col3:
            if st.button("✏️", key=f"rename_{pid}"):
                st.session_state[f"editing_{pid}"] = True
            if st.session_state.get(f"editing_{pid}", False):
                new_name = st.sidebar.text_input(
                    "New Portfolio Name",
                    value=name,
                    key=f"name_{pid}"
                    )
                if st.sidebar.button("Save Name", key=f"save_name_{pid}"):
                    rename_portfolio(pid, new_name)
                    st.session_state[f"editing_{pid}"] = False
                    st.rerun()
        with col4:
            if favorite:
                if st.button("⭐", key=f"fav_{pid}"):
                    unfavorite_portfolio(pid)
                    st.rerun()
            else:
                if st.button("☆", key=f"fav_{pid}"):
                    favorite_portfolio(pid)
                    st.rerun()
else:
    st.sidebar.info("No saved portfolios.")

# ==========================================================
# LOAD DATA
# ==========================================================
try:
    if "portfolio" not in st.session_state:
        st.session_state.portfolio = pd.read_csv(
            "data/portfolio_result.csv"
            )
    portfolio = st.session_state.portfolio.copy()
except FileNotFoundError:
    st.error("❌ portfolio_result.csv not found inside the data folder.")
    st.stop()

# =========================
# ADD / BUY STOCK
# =========================
print("REACHED BUY STOCK SECTION", flush=True)
if st.sidebar.button("➕ Add Stock"):
    try:
        username = st.session_state.get("username")

        if not username:
            st.sidebar.error("User session not found.")
            st.stop()

        buy_symbol = ticker.strip().upper()
        buy_quantity = int(quantity)

        if not buy_symbol:
            st.sidebar.warning("Enter a stock symbol.")
            

        # Work on a copy
        current_portfolio = st.session_state.portfolio.copy()

        # Make sure symbol values are clean
        current_portfolio["Symbol"] = (
            current_portfolio["Symbol"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        mask = current_portfolio["Symbol"] == buy_symbol

        # -----------------------------------------
        # Existing stock -> increase quantity
        # -----------------------------------------
        if mask.any():
            current_portfolio.loc[mask, "Quantity"] = (
                current_portfolio.loc[mask, "Quantity"].astype(int)
                + buy_quantity
            )

        # -----------------------------------------
        # New stock -> add row
        # -----------------------------------------
        else:
            new_row = pd.DataFrame(
                {
                    "Symbol": [buy_symbol],
                    "Quantity": [buy_quantity],
                }
            )

            current_portfolio = pd.concat(
                [current_portfolio, new_row],
                ignore_index=True,
            )

        # Fetch current prices and recalculate values
        current_portfolio = refresh_prices(current_portfolio)

        # Get actual purchase price
        buy_price = current_portfolio.loc[
            current_portfolio["Symbol"] == buy_symbol,
            "Current Price",
        ].iloc[0]

        buy_price = float(buy_price)

        # -----------------------------------------
        # Save BUY transaction
        # -----------------------------------------
        print("STEP 1", flush=True)
        save_transaction(
            username,
            buy_symbol,
            buy_quantity,
            buy_price,
            "BUY",
            0.0,
            )
        print("STEP 2", flush=True)
        st.session_state.portfolio = current_portfolio
        print("STEP 3", flush=True)
        active_portfolio_id = st.session_state.get("active_portfolio_id")
        print("STEP 4", active_portfolio_id, flush=True)
        if active_portfolio_id is not None:
            print("STEP 5", flush=True)
            update_portfolio_holdings(
                active_portfolio_id,
                current_portfolio["Symbol"].tolist(),
                current_portfolio["Quantity"].astype(int).tolist(),
                )
            print("STEP 6", flush=True)
        raise Exception("STOP HERE")
    

        # -----------------------------------------
        # Update Streamlit session
        # -----------------------------------------
        st.session_state.portfolio = current_portfolio
        
        

       # -----------------------------------------
# Permanently update active saved portfolio
# -----------------------------------------

        print("========== BUY DEBUG ==========", flush=True)
        print("Session keys:", list(st.session_state.keys()), flush=True)
        print("active_portfolio_id in session:",
              st.session_state.get("active_portfolio_id"),
              flush=True)

        active_portfolio_id = st.session_state.get(
            "active_portfolio_id"
            )
        print("active_portfolio_id =", active_portfolio_id, flush=True)
        if active_portfolio_id is not None:
            symbols = current_portfolio["Symbol"].tolist()
            quantities = (
                current_portfolio["Quantity"]
                .astype(int)
                .tolist()
                )
            print("CALLING update_portfolio_holdings()", flush=True)
            update_portfolio_holdings(
                active_portfolio_id,
                symbols,
                quantities,
                )
            print("update_portfolio_holdings() FINISHED", flush=True)

            #st.cache_data.clear()
            #st.rerun()

            print(
                f"BUY: saved portfolio ID={active_portfolio_id} "
                f"updated -> {list(zip(symbols, quantities))}",
                flush=True,
            )

        else:
            print(
                "BUY: no active saved portfolio; "
                "only session portfolio updated.",
                flush=True,
            )

        st.sidebar.success(
            f"Bought {buy_quantity} {buy_symbol} "
            f"at £{buy_price:.2f}"
        )

        

    except Exception as e:
        st.sidebar.error(
            f"Could not buy stock: {type(e).__name__}: {e}"
        )

        print(
            f"BUY ERROR: {type(e).__name__}: {e}",
            flush=True,
        )

        traceback.print_exc()
# ==========================================================
# SELL STOCK
# ==========================================================
st.sidebar.divider()
st.sidebar.subheader("Sell Stock")

sell_symbol = st.sidebar.text_input(
    "Stock Symbol to Sell",
    key="sell_symbol"
).strip().upper()

sell_quantity = st.sidebar.number_input(
    "Quantity to Sell",
    min_value=1,
    step=1,
    value=1,
    key="sell_quantity"
)

if st.sidebar.button(
    "Sell Stock",
    key="sell_stock_button",
    type="primary"
):
    print("just before buy debug", flush=True)
    print("\n========== SELL DEBUG ==========", flush=True)

    try:
        username = st.session_state.get("username")

        if not username:
            raise ValueError("User session not found.")

        print(f"1. Username: {username}", flush=True)
        print(f"2. Sell symbol: {sell_symbol}", flush=True)
        print(f"3. Sell quantity: {sell_quantity}", flush=True)

        # --------------------------------------------------
        # Validate symbol
        # --------------------------------------------------
        if not sell_symbol:
            st.sidebar.error("Enter a stock symbol.")
            st.stop()

        # Work on a copy so a failed operation does not
        # partially modify session_state.
        portfolio = st.session_state.portfolio.copy()

        portfolio["Symbol"] = (
            portfolio["Symbol"]
            .astype(str)
            .str.strip()
            .str.upper()
        )

        mask = portfolio["Symbol"] == sell_symbol

        print(f"4. Stock found: {mask.any()}", flush=True)

        if not mask.any():
            st.sidebar.error(
                f"{sell_symbol} was not found in the portfolio."
            )
            st.stop()

        # --------------------------------------------------
        # Validate quantity
        # --------------------------------------------------
        current_quantity = int(
            portfolio.loc[mask, "Quantity"].iloc[0]
        )

        sell_quantity_int = int(sell_quantity)

        print(
            f"5. Current quantity: {current_quantity}",
            flush=True
        )

        if sell_quantity_int > current_quantity:
            st.sidebar.error(
                f"You own {current_quantity} shares of "
                f"{sell_symbol}, so you cannot sell "
                f"{sell_quantity_int}."
            )
            st.stop()

        # --------------------------------------------------
        # Average BUY price
        # --------------------------------------------------
        average_buy_price = get_average_buy_price(
            username,
            sell_symbol
        )

        if average_buy_price is None:
            raise ValueError(
                f"No BUY price history found for {sell_symbol}."
            )

        average_buy_price = float(average_buy_price)

        print(
            f"6. Average buy price: {average_buy_price}",
            flush=True
        )

        # --------------------------------------------------
        # Get current market price
        # --------------------------------------------------
        print("7. Refreshing market price...", flush=True)

        priced_portfolio = refresh_prices(
            st.session_state.portfolio.copy()
        )

        price_rows = priced_portfolio.loc[
            priced_portfolio["Symbol"]
            .astype(str)
            .str.strip()
            .str.upper() == sell_symbol,
            "Current Price"
        ]

        if price_rows.empty:
            raise ValueError(
                f"Could not obtain market price for {sell_symbol}."
            )

        sell_price = float(price_rows.iloc[0])

        if not np.isfinite(sell_price) or sell_price <= 0:
            raise ValueError(
                f"Invalid market price for {sell_symbol}: "
                f"{sell_price}"
            )

        print(f"8. Sell price: {sell_price}", flush=True)

        # --------------------------------------------------
        # Realised P/L
        # --------------------------------------------------
        realised_profit = (
            sell_price - average_buy_price
        ) * sell_quantity_int

        print(
            f"9. Realised P/L: {realised_profit}",
            flush=True
        )
        print(
            "\n========== REALISED PROFIT DEBUG ==========",
            flush=True
            )
        print(f"Symbol: {sell_symbol}", flush=True)
        print(f"Quantity sold: {sell_quantity_int}", flush=True)
        print(f"Average buy price: {average_buy_price}", flush=True)
        print(f"Sell price: {sell_price}", flush=True)
        print(f"Calculated realised profit: {realised_profit}", flush=True)
        print(
            "===========================================\n",
            flush=True
            )

        # --------------------------------------------------
        # Build UPDATED portfolio
        # --------------------------------------------------
        portfolio.loc[
            mask,
            "Quantity"
        ] = current_quantity - sell_quantity_int

        # Remove zero-quantity holdings
        portfolio = portfolio.loc[
            portfolio["Quantity"] > 0
        ].reset_index(drop=True)

        # Refresh Total Value / Current Price after quantity
        portfolio = refresh_prices(portfolio)

        # --------------------------------------------------
        # Save SELL transaction
        # --------------------------------------------------
        print(
            "10. Saving SELL transaction...",
            flush=True
        )

        save_transaction(
            username,
            sell_symbol,
            sell_quantity_int,
            sell_price,
            "SELL",
            float(realised_profit)
        )
        

        print(
            "11. SELL transaction saved.",
            flush=True
        )
        st.session_state.portfolio = portfolio

        # --------------------------------------------------
        # Permanently update SAVED portfolio
        # --------------------------------------------------
        active_portfolio_id = st.session_state.get(
            "active_portfolio_id"
        )

        if active_portfolio_id is not None:

            current_portfolio = st.session_state.portfolio
            symbols = current_portfolio["Symbol"].tolist()
            quantities = (
                current_portfolio["Quantity"]
                .astype(int)
                .tolist()
                )

            print(
                f"12. Updating saved portfolio "
                f"ID={active_portfolio_id}...",
                flush=True
            )

            update_portfolio_holdings(
                active_portfolio_id,
                symbols,
                quantities
            )

            print(
                "13. Saved portfolio holdings updated.",
                flush=True
            )

        else:
            print(
                "12. No active saved portfolio. "
                "Database holdings were not updated.",
                flush=True
            )

        # --------------------------------------------------
        # Update Streamlit state
        # --------------------------------------------------
        st.session_state.portfolio = portfolio
       

        print(
            "14. Session portfolio updated.",
            flush=True
        )

        print(
            "========== SELL COMPLETE ==========\n",
            flush=True
        )
        

        # --------------------------------------------------
        # UI result
        # --------------------------------------------------
        remaining = current_quantity - sell_quantity_int

        if realised_profit >= 0:
            st.sidebar.success(
                f"Sold {sell_quantity_int} {sell_symbol} "
                f"at £{sell_price:,.2f}. "
                f"Realised profit: £{realised_profit:,.2f}. "
                f"Remaining: {remaining}."
            )
        else:
            st.sidebar.success(
                f"Sold {sell_quantity_int} {sell_symbol} "
                f"at £{sell_price:,.2f}. "
                f"Realised loss: £{abs(realised_profit):,.2f}. "
                f"Remaining: {remaining}."
            )
        st.cache_data.clear()
        st.rerun()

    except Exception as e:
        print(
            "\n========== SELL ERROR ==========",
            flush=True
        )
        traceback.print_exc()
        print(
            "================================\n",
            flush=True
        )

        st.sidebar.error(
            f"Sell failed: {type(e).__name__}: {e}"
        )
        
if st.sidebar.button("🔄 Reset Portfolio"):
    st.session_state.portfolio = refresh_prices(
        st.session_state.portfolio.copy()
        )
    st.cache_data.clear()
    st.rerun()

portfolio = st.session_state.portfolio.copy()
# ==========================================================
# SIDEBAR
# ==========================================================
with st.sidebar:

    st.title("📊 AI Portfolio")

    st.markdown(
        """
Welcome to the **AI Portfolio Risk Analyzer**.

Use the navigation below to explore your investment portfolio.
"""
    )

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Portfolio",
            "Risk Analysis",
            "Transactions"
        ]
    )

    st.markdown("---")

    st.subheader("📌 Portfolio Summary")

    st.metric(
        "Holdings",
        len(portfolio)
    )

    st.metric(
        "Total Shares",
        int(portfolio["Quantity"].sum())
    )

    st.metric(
        "Portfolio Value",
        f"${portfolio['Total Value'].sum():,.2f}"
    )

    st.markdown("---")

    st.info(
        """
### Built Using

- Streamlit
- Plotly
- Pandas
- yFinance
"""
    )

    st.markdown("---")

    st.caption(
        "Version 2.0"
    )

# ==========================================================
# HEADER
# ==========================================================
st.title("📈 AI Portfolio Risk Analyzer")
st.caption("Professional Investment Dashboard with AI-powered Portfolio Analytics")
st.markdown("---")
# ==========================================================
# DASHBOARD
# ==========================================================
if page == "Dashboard":

    username = st.session_state.get("username")
    if not username:
        st.error("User session not found.")
        st.stop()

    
    active_portfolio_id = st.session_state.get(
        "active_portfolio_id"
    )

    if active_portfolio_id is not None:

        holdings = load_portfolio(active_portfolio_id)
        print("Dashboard loaded from DB:",holdings, flush=True)

        if holdings:

            portfolio = pd.DataFrame(
                holdings,
                columns=["Symbol", "Quantity"]
            )

            portfolio = refresh_prices(portfolio)

            st.session_state.portfolio = portfolio

        else:

            portfolio = st.session_state.portfolio.copy()

    else:

        portfolio = st.session_state.portfolio.copy()

    # ======================================================
    # PORTFOLIO METRICS
    # ======================================================
    total_value = portfolio["Total Value"].sum()
    total_shares = int(portfolio["Quantity"].sum())
    total_stocks = len(portfolio)
    avg_price = portfolio["Current Price"].mean()

# Real portfolio cost basis
    cost_basis = 0.0
    for _, row in portfolio.iterrows():
        symbol = str(row["Symbol"]).strip().upper()
        quantity = int(row["Quantity"])
        average_buy_price = get_average_buy_price(
            username,
            symbol
            )

        if average_buy_price is not None:
            cost_basis += quantity * average_buy_price
# Unrealised profit/loss
    estimated_profit = total_value - cost_basis
    realised_profit = get_total_realised_profit(username)

# Actual portfolio return %
    return_pct = (
        (estimated_profit / cost_basis) * 100
        if cost_basis > 0
        else 0.0
        )

    largest_stock = portfolio.loc[
        portfolio["Total Value"].idxmax(),
        "Symbol"
    ]

    largest_value = portfolio["Total Value"].max()

    # ======================================================
    # DASHBOARD OVERVIEW
    # ======================================================
    st.subheader("📌 Portfolio Overview")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "💰 Portfolio Value",
            f"${total_value:,.2f}",
            delta=f"{return_pct:.2f}%"
        )

    with col2:
        st.metric(
            "💵 Realised Profit",
            f"${realised_profit:,.2f}"
            )

    with col3:
        st.metric(
            "📦 Total Holdings",
            total_stocks
        )

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric(
            "🪙 Total Shares",
            total_shares
        )

    with col5:
        st.metric(
            "🏆 Largest Holding",
            largest_stock
        )

    with col6:
        st.metric(
            "📈 Unrealised Profit/Loss",
            f"${estimated_profit:,.2f}",
            delta=f"{return_pct:.2f}%"
            )

    st.divider()
# ======================================================
# CURRENT PORTFOLIO
# ======================================================
    portfolio = st.session_state.portfolio.copy()
    print("Dashboard rows:", len(portfolio), flush=True)

    st.subheader("📋 Current Portfolio")
    st.session_state.portfolio = refresh_prices(
        st.session_state.portfolio.copy()
        )
    portfolio = st.session_state.portfolio
    st.dataframe(
        portfolio,
        width="stretch"
        )
    st.divider()
# ==========================================
# LIVE MARKET DASHBOARD
# ==========================================
    st.subheader("📈 Live Market Snapshot")
    market = live_market_data(
        portfolio["Symbol"].tolist()
        )
    st.dataframe(
        market,
        use_container_width=True,
        hide_index=True
        )
    gainers = market.sort_values(
        "Daily Change %",
        ascending=False
        )
    losers = market.sort_values(
        "Daily Change %"
        )
    left, right = st.columns(2)
    with left:
        daily_change = pd.to_numeric(
            gainers.iloc[0]["Daily Change %"],
            errors="coerce"
            )
        st.success(
            f"""
            ### 🚀 Top Gainer
            # {gainers.iloc[0]["Symbol"]}
            Daily Return:
            {"N/A" if pd.isna(daily_change) else f"{daily_change:.2f}%"
         }"""
         )
        with right:
            daily_change = pd.to_numeric(
                losers.iloc[0]["Daily Change %"],
                errors="coerce"
                )
            st.error(
                f"""
                ### 📉 Top Loser
                {losers.iloc[0]["Symbol"]}
                
                Daily Return:
                {"N/A" if pd.isna(daily_change) else f"{daily_change:.2f}%"
                }"""
            )
            avg_change = market["Daily Change %"].mean()
            if avg_change > 1:
                st.success("📈 Most holdings are trading positively today.")
            elif avg_change < -1:
                st.error("📉 Most holdings are under selling pressure today.")
            else:
                st.info("📊 Market movement is relatively stable today.")
                st.divider()
# ===========================================
        # CORRELATION HEATMAP
        # ===========================================
        st.subheader("📊 Stock Correlation Heatmap")

        corr = correlation_matrix(
            portfolio["Symbol"].tolist()
        )

        if not corr.empty:

            fig = px.imshow(
                corr,
                text_auto=".2f",
                color_continuous_scale="RdBu_r",
                aspect="auto",
                title="Correlation Matrix"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        else:

            st.warning(
                "Correlation data is unavailable for the selected portfolio."
            )
# 👇 Add the AI Insight here



    avg_corr = (
        corr.where(~np.eye(corr.shape[0], dtype=bool))
        .stack()
        .mean()
    )

    if avg_corr >= 0.8:

        st.error(
            "🤖 AI Insight: Your holdings are highly correlated. "
            "The portfolio may not be well diversified."
        )

    elif avg_corr >= 0.5:

        st.warning(
            "🤖 AI Insight: Your portfolio has moderate correlation. "
            "Some diversification benefits exist, but there is room for improvement."
        )

    else:

        st.success(
            "🤖 AI Insight: Your holdings have low correlation, "
            "indicating good diversification."
        )
        st.divider()
    # ======================================================
    # PORTFOLIO HEALTH
    # ======================================================
    st.subheader("❤️ Portfolio Health")

    health_score = 100

    if total_stocks < 5:
        health_score -= 10

    if return_pct < 0:
        health_score -= 20

    if avg_price > 500:
        health_score -= 5

    health_score = max(0, min(100, health_score))

    st.progress(health_score / 100)

    if health_score >= 90:
        st.success("🟢 Excellent Portfolio Health")

    elif health_score >= 75:
        st.info("🟡 Good Portfolio Health")

    elif health_score >= 60:
        st.warning("🟠 Moderate Portfolio Health")

    else:
        st.error("🔴 Poor Portfolio Health")

    st.divider()

    # ======================================================
# PORTFOLIO MANAGER
# ======================================================
    st.subheader("✏️ Portfolio Manager")
    editable_portfolio = st.data_editor(
        st.session_state.portfolio,
        num_rows="dynamic",
        width="stretch",
        key="portfolio_editor",
        column_config={
            "Symbol": st.column_config.TextColumn(
                "Symbol",
                help="Stock Symbol"
                ),
                "Quantity": st.column_config.NumberColumn(
                    "Quantity",
                    min_value=1,
                    step=1
                    ),
                    "Current Price": st.column_config.NumberColumn(
                        "Current Price",
                        disabled=True,
                        format="$%.2f"
                        ),
                        "Total Value": st.column_config.NumberColumn(
                            "Total Value",
                            disabled=True,
                            format="$%.2f"
                            ),
                            }
                            )
    if st.button("💾 Save Portfolio"):
        updated = refresh_prices(editable_portfolio)
        st.session_state.portfolio = updated
        st.success("Portfolio updated successfully!")
        st.rerun()
# ======================================================
    # PORTFOLIO VISUALIZATIONS
    # ======================================================
    st.subheader("📊 Portfolio Visualization")

    chart1, chart2 = st.columns(2)

    with chart1:

        pie = px.pie(
            portfolio,
            names="Symbol",
            values="Total Value",
            hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Set3
        )

        pie.update_traces(
            textinfo="percent+label",
            textposition="inside"
        )

        pie.update_layout(
            showlegend=True,
            margin=dict(l=10, r=10, t=40, b=10)
        )

        st.plotly_chart(
            pie,
            use_container_width=True
        )

    with chart2:

        bar = px.bar(
            portfolio,
            x="Symbol",
            y="Total Value",
            color="Total Value",
            text_auto=".2s",
            color_continuous_scale="Blues"
        )

        bar.update_layout(
            xaxis_title="Stock Symbol",
            yaxis_title="Portfolio Value ($)",
            showlegend=False
        )

        st.plotly_chart(
            bar,
            use_container_width=True
        )

    st.divider()

    # ======================================================
    # PORTFOLIO PERFORMANCE
    # ======================================================
    st.subheader("📈 Portfolio Performance")

    history = portfolio_history(
        portfolio["Symbol"].tolist(),
        portfolio["Quantity"].tolist()
    )

    if history is not None and not history.empty:

        performance_chart = px.line(
            history,
            x="Date",
            y="Portfolio Value",
            markers=True,
            title="Historical Portfolio Performance"
        )

        performance_chart.update_layout(
            hovermode="x unified",
            xaxis_title="Date",
            yaxis_title="Portfolio Value ($)"
        )

        st.plotly_chart(
            performance_chart,
            use_container_width=True
        )

    else:

        st.warning(
            "Historical portfolio performance is unavailable."
        )

    st.divider()
# ==========================================
# PORTFOLIO VS BENCHMARK
# ==========================================
    st.subheader("📈 Portfolio vs Benchmark")
    benchmark_return = 18.2
    comparison = pd.DataFrame({
        "Type": ["Portfolio", "S&P 500"],
        "Return %": [return_pct, benchmark_return]
        })

    fig = px.bar(
        comparison,
        x="Type",
        y="Return %",
        text="Return %",
        color="Type",
        title="Portfolio vs Market"
        )
    fig.update_traces(texttemplate="%{text:.2f}%")
    st.plotly_chart(
        fig,
        use_container_width=True
        )
    if return_pct > benchmark_return:
        st.success("🏆 Your portfolio is outperforming the S&P 500.")
    else:
        st.warning("📉 Your portfolio is underperforming the S&P 500.")
    # ======================================================
    # PERFORMANCE SUMMARY
    # ======================================================
    st.subheader("📈 Performance Summary")

    summary1, summary2, summary3 = st.columns(3)

    with summary1:
        st.metric(
            "Current Portfolio Value",
            f"${total_value:,.2f}"
        )

    with summary2:
        st.metric(
            "Unrealised Profit/Loss",
            f"${estimated_profit:,.2f}"
        )

    with summary3:
        st.metric(
            "Unrealised Return",
            f"{return_pct:.2f}%"
        )

    st.divider()
# ======================================================
    # FINANCIAL METRICS
    # ======================================================
    st.subheader("📊 Financial Metrics")

    volatility = portfolio_volatility(
        portfolio["Symbol"].tolist(),
    )

    corr = correlation_matrix(
        portfolio["Symbol"].tolist()
    )

    sharpe = sharpe_ratio(
        portfolio["Symbol"].tolist(),
        portfolio["Quantity"].tolist()
    )
    

    drawdown = max_drawdown(
        portfolio["Symbol"].tolist(),
        portfolio["Quantity"].tolist()
    )

    var95 = value_at_risk(
        portfolio["Symbol"].tolist(),
        portfolio["Quantity"].tolist()
    )
    advisor = portfolio_advisor(
        portfolio,
        sharpe,
        volatility,
        drawdown,
        var95,
        corr
    )
    metric1, metric2, metric3 = st.columns(3)

    with metric1:
        st.metric(
            "📈 Sharpe Ratio",
            sharpe
        )

    with metric2:
        st.metric(
            "📉 Maximum Drawdown",
            f"{drawdown}%"
        )

    with metric3:
        st.metric(
            "⚠️ Value at Risk (95%)",
            f"{var95}%"
        )

    st.divider()
# ==========================================
# AI PORTFOLIO ADVISOR
# ==========================================
    advisor = portfolio_advisor(
        portfolio,
        sharpe,
        volatility,
        drawdown,
        var95,
        corr
    )
    st.subheader("🤖 AI Portfolio Advisor")
    st.metric(
        "Portfolio Score",
        f"{advisor['score']}/100"
        )
    st.info(f"Risk Level: {advisor['risk']}")
    st.write("### ✅ Strengths")
    for item in advisor["strengths"]:
        st.write(f"• {item}")
    st.write("### ⚠️ Weaknesses")
    for item in advisor["weaknesses"]:
        st.write(f"• {item}")
    st.write("### 💡 Recommendations")
    for item in advisor["recommendations"]:
        st.write(f"• {item}")

    # ======================================================
    # DIVERSIFICATION ANALYTICS
    # ======================================================
    st.subheader("🌐 Diversification Analytics")

    diversification = diversification_metrics(portfolio)

    div_score = diversification["score"]
    largest_holding = diversification["largest_holding"]
    hhi = diversification["hhi"]
    risk_level = diversification["risk"]

    d1, d2, d3, d4 = st.columns(4)

    with d1:
        st.metric(
            "⭐ Diversification Score",
            f"{div_score}/100"
        )

    with d2:
        st.metric(
            "🏆 Largest Holding",
            f"{largest_holding:.2f}%"
        )

    with d3:
        st.metric(
            "📊 HHI",
            f"{hhi:.4f}"
        )

    with d4:
        st.metric(
            "⚠ Concentration",
            risk_level
        )

    st.divider()
# ======================================================
    # AI PORTFOLIO RISK ANALYSIS
    # ======================================================
    st.subheader("🤖 AI Portfolio Risk Analysis")
    risk_messages = ai_risk_analysis(sharpe, drawdown, var95, div_score)
    for message in risk_messages:
        if "✅" in message:
            st.success(message)
        elif "🟢" in message:
            st.success(message)
        elif "🟡" in message:
            st.warning(message)
        elif "🔴" in message:
            st.error(message)
        else:
            st.info(message)
    st.divider()
# ======================================================
    # AI INVESTMENT RECOMMENDATION
    # ======================================================
    st.subheader("💡 AI Investment Recommendation")
    recommendation, explanation = portfolio_recommendation(sharpe, drawdown, var95, div_score)
    if "BUY" in recommendation:
        st.success(recommendation)
    elif "HOLD" in recommendation:
        st.warning(recommendation)
    else:
        st.error(recommendation)

    st.info(explanation)

    st.divider()
# ======================================================
    # AI PORTFOLIO REBALANCING
    # ======================================================
    st.subheader("🔄 AI Portfolio Rebalancing")
    suggestions = rebalance_suggestions(
        largest_holding,
        div_score,
        risk_level
        )
    for suggestion in suggestions:
        st.info(suggestion)
        st.divider()
# =============================================
# SECTOR ALLOCATION
# =============================================
    st.subheader("🏢 Sector Allocation")
    sector_df = sector_allocation(portfolio)
    left, right = st.columns(2)
    with left:
        pie = px.pie(
            sector_df,
            names="Sector",
            values="Allocation %",
            hole=0.5,
            color_discrete_sequence=px.colors.qualitative.Pastel
            )
        st.plotly_chart(
            pie,
            use_container_width=True
            )
        with right:
            bar = px.bar(
                sector_df,
                x="Sector",
                y="Allocation %",
                color="Allocation %",
                text_auto=".2f",
                color_continuous_scale="Viridis"
                )
            bar.update_layout(showlegend=False)
            st.plotly_chart(
                bar,
                use_container_width=True
                )
            st.dataframe(
                sector_df,
                use_container_width=True,
                hide_index=True
                )
            largest_sector = sector_df.iloc[0]
            if largest_sector["Allocation %"] > 40:
                st.warning(
                    f"""
                    ⚠ Your portfolio is heavily invested in the **{largest_sector['Sector']}** sector.
                    Current Allocation: **{largest_sector['Allocation %']:.2f}%**
                    Consider investing in additional sectors.
                    """
                    )
            else:
                st.success(
                    "✅ Sector allocation appears well diversified."
                    )
                st.divider()

    # ======================================================
    # AI DIVERSIFICATION INSIGHT
    # ======================================================

    if div_score >= 85:

        st.success(
            """
### ✅ Excellent Diversification

Your investments are well distributed across different assets.

No significant concentration risk has been detected.
"""
        )

    elif div_score >= 70:

        st.warning(
            """
### ⚠ Moderate Diversification

Your portfolio is reasonably diversified, but one or two holdings account for a larger percentage of your investments.

Consider gradually reducing concentration.
"""
        )

    else:

        st.error(
            """
### 🚨 High Concentration Risk

Your portfolio is heavily concentrated.

Consider investing in additional companies, ETFs, or sectors to reduce portfolio risk.
"""
        )

    st.divider()

    # ======================================================
    # PERFORMANCE SNAPSHOT
    # ======================================================

    snapshot1, snapshot2 = st.columns(2)

    with snapshot1:

        st.info(
            f"""
### Portfolio Snapshot

**Portfolio Value**
${total_value:,.2f}

**Estimated Profit**
${estimated_profit:,.2f}

**Estimated Return**
{return_pct:.2f}%

**Sharpe Ratio**
{sharpe}
"""
        )

    with snapshot2:

        st.info(
            f"""
### Risk Snapshot

**Maximum Drawdown**
{drawdown}%

**Value at Risk**
{var95}%

**Diversification Score**
{div_score}/100

**Risk Level**
{risk_level}
"""
        )

    st.divider()
# ======================================================
    # AI PORTFOLIO INSIGHTS
    # ======================================================
    st.subheader("🤖 AI Portfolio Insights")

    left, right = st.columns(2)

    with left:

        st.success(
            f"""
### Portfolio Summary

💰 Portfolio Value
**${total_value:,.2f}**

📈 Estimated Profit
**${estimated_profit:,.2f}**

📊 Estimated Return
**{return_pct:.2f}%**

🏆 Largest Holding
**{largest_stock}**

📦 Total Holdings
**{total_stocks}**

🪙 Total Shares
**{total_shares}**
"""
        )

    with right:

        recommendations = []

        if total_stocks < 5:
            recommendations.append(
                "• Increase portfolio diversification by adding more stocks."
            )

        if div_score < 70:
            recommendations.append(
                "• Portfolio concentration is high. Reduce exposure to the largest holding."
            )

        if avg_price > 500:
            recommendations.append(
                "• Review allocation in high-priced stocks."
            )

        if sharpe > 1:
            recommendations.append(
                "• Excellent risk-adjusted performance."
            )
        elif sharpe > 0:
            recommendations.append(
                "• Risk-adjusted returns are acceptable."
            )
        else:
            recommendations.append(
                "• Improve portfolio efficiency to increase Sharpe Ratio."
            )

        if drawdown < -15:
            recommendations.append(
                "• Maximum drawdown is high. Consider rebalancing."
            )

        if var95 > 5:
            recommendations.append(
                "• Value at Risk indicates elevated downside risk."
            )

        if return_pct > 10:
            recommendations.append(
                "• Portfolio is generating healthy returns."
            )

        if not recommendations:
            recommendations.append(
                "• Portfolio allocation appears balanced."
            )

        st.info(
            "### AI Recommendations\n\n"
            + "\n".join(recommendations)
        )

    st.divider()
# ======================================================
    # MONTE CARLO SIMULATION
    # ======================================================
    st.subheader("🎲 Monte Carlo Portfolio Simulation")
    try:
        simulation = monte_carlo_simulation(
            portfolio["Symbol"].tolist(),
            portfolio["Quantity"].tolist()
            )
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.plot(simulation, linewidth=1, alpha=0.15)
        ax.set_title("Monte Carlo Simulation (252 Trading Days)")
        ax.set_xlabel("Trading Days")
        ax.set_ylabel("Portfolio Value (Starting at 100)")
        st.pyplot(fig)
# ================================
# Monte Carlo Statistics
# ================================
        final_values = simulation.iloc[-1]
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric(
                "📈 Average Ending Value",
                f"{final_values.mean():.2f}"
                )
            with col2:
                st.metric(
                    "🚀 Best Case",
                    f"{final_values.max():.2f}"
                    )
                with col3:
                    st.metric(
                        "⚠️ Worst Case",
                        f"{final_values.min():.2f}"
                        )
                    loss_probability = (final_values < 100).mean() * 100
                    gain_probability = (final_values > 100).mean() * 100
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric(
                            "📉 Probability of Loss",
                            f"{loss_probability:.1f}%"
                            )
                        with col2:
                            st.metric(
                                "📈 Probability of Gain",
                                f"{gain_probability:.1f}%"
                                )
                            
    except Exception:
        st.exception(traceback.format_exc())
        st.divider()
# ======================================================
# PORTFOLIO OPTIMIZATION
# ======================================================
    st.subheader("🎯 Portfolio Optimization")
    try:
        allocation, optimized_sharpe = optimize_portfolio(
            portfolio["Symbol"].tolist()
            )
        st.metric(
            "Optimized Sharpe Ratio",
            f"{optimized_sharpe:.2f}"
            )
        st.dataframe(
            allocation.style.format({
                "Weight": "{:.2f}%"
                }),
                use_container_width=True
                )
    except Exception as e:
        st.warning(f"Optimization unavailable: {e}")
        st.divider()
    # ======================================================
    # OVERALL PORTFOLIO SCORE
    # ======================================================
    st.write("Health Score:", health_score)
    st.write("Diversification Score:", div_score)
    st.write("Sharpe Ratio:", sharpe)
    st.write("Maximum Drawdown:", drawdown)
    
    # Ensure numeric values
    health_score = float(health_score)
    div_score = float(div_score)
    sharpe = float(sharpe)
    drawdown = float(drawdown)
    score = (
        health_score * 0.35
        + div_score * 0.30
        + min(max(sharpe * 25, 0), 100) * 0.20
        + max(0, 100 - abs(drawdown) * 3) * 0.15
        )
    score = round(float(score))
    st.subheader("🏅 Overall Portfolio Score")

    st.progress(score / 100)

    if score >= 90:
        st.success(f"Excellent Portfolio ({score}/100)")
    elif score >= 75:
        st.info(f"Strong Portfolio ({score}/100)")
    elif score >= 60:
        st.warning(f"Average Portfolio ({score}/100)")
    else:
        st.error(f"Needs Improvement ({score}/100)")

    st.divider()

    # ======================================================
    # DOWNLOAD REPORT
    # ======================================================

    report = portfolio.copy()

    report["Diversification Score"] = div_score
    report["Sharpe Ratio"] = sharpe
    report["Maximum Drawdown"] = drawdown
    report["Value at Risk"] = var95
    report["Portfolio Score"] = score

    csv = report.to_csv(index=False)

    st.download_button(
        label="⬇ Download Portfolio Report",
        data=csv,
        file_name="portfolio_report.csv",
        mime="text/csv",
        use_container_width=True
    )

# ==========================================================
# PORTFOLIO PAGE
# ==========================================================
elif page == "Portfolio":
    st.subheader("📁 Portfolio Holdings")
    st.caption("Detailed overview of your investment portfolio")

    # ======================================================
    # PORTFOLIO HOLDINGS
    # ======================================================
    total_value = portfolio["Total Value"].sum()
    username = st.session_state.get("username")
    # Add Average Buy Price
    portfolio["Average Buy Price"] = portfolio["Symbol"].apply(
        lambda s: get_average_buy_price(username, s)
        )

# Gain/Loss per share
    portfolio["Gain/Share"] = (
        portfolio["Current Price"] - portfolio["Average Buy Price"]
        )

# Total Gain/Loss
    portfolio["Total Gain"] = (
        portfolio["Gain/Share"] * portfolio["Quantity"]
        )

# Return %
    portfolio["Return %"] = (
        portfolio["Gain/Share"] / portfolio["Average Buy Price"] * 100
        )

# Allocation %
    portfolio["Allocation %"] = (
        portfolio["Total Value"] / total_value * 100
        )

    portfolio["AI Rating"] = portfolio.apply(
        lambda row: ai_stock_rating(
            row["Return %"],
            row["Allocation %"]
            ),
            axis=1
            )

    numeric_columns = [
    "Average Buy Price",
    "Current Price",
    "Gain/Share",
    "Total Gain",
    "Total Value",
    "Return %",
    "Allocation %",
]
    for col in numeric_columns:
        if col in portfolio.columns:
            portfolio[col] = pd.to_numeric(
                portfolio[col],
                errors="coerce"
                )

            styled_portfolio = (
                portfolio.style
                .format({
                    "Average Buy Price": "${:,.2f}",
                    "Current Price": "${:,.2f}",
                    "Gain/Share": "${:,.2f}",
                    "Total Gain": "${:,.2f}",
                    "Total Value": "${:,.2f}",
                    "Return %": "{:.2f}%",
                    "Allocation %": "{:.2f}%"
                    }, na_rep="-")
                    .map(
                        lambda x:
                        "color: limegreen" if pd.notna(x) and isinstance(x, (int, float)) and x > 0
                        else "color:red" if pd.notna(x) and isinstance(x, (int, float)) and x < 0
                        else "",
                        subset=["Gain/Share", "Total Gain", "Return %"]
                        )
                        )
    st.dataframe(
        styled_portfolio,
        use_container_width=True
        )
    
    excel_file = export_excel(portfolio)
    st.download_button(
        "📥 Download Portfolio (Excel)",
        data=excel_file,
        file_name="portfolio.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
        )
    pdf_file = export_pdf(portfolio)
    st.download_button(
        "📄 Download Portfolio (PDF)",
        data=pdf_file,
        file_name="portfolio_report.pdf",
        mime="application/pdf",
        use_container_width=True
        )

    st.divider()

    # ==========================================
# AI PORTFOLIO REBALANCER
# ==========================================
    st.subheader("🤖 AI Portfolio Rebalancer")
    rebalance_df = portfolio_rebalancer(portfolio)
    st.dataframe(
        rebalance_df.style.format({
            "Current Allocation %": "{:.2f}%",
            "Target %": "{:.2f}%",
            "Amount ($)": "${:,.2f}"
            }),
            width="stretch",
            hide_index=True
            )
    # ======================================================
    # PORTFOLIO STATISTICS
    # ======================================================

    total_value = portfolio["Total Value"].sum()
    total_shares = int(portfolio["Quantity"].sum())
    total_stocks = len(portfolio)
    username = st.session_state.get("username")
    cost_basis = 0.0
    for _, row in portfolio.iterrows():
        symbol = str(row["Symbol"]).strip().upper()
        quantity = int(row["Quantity"])
        average_buy_price = get_average_buy_price(
            username,
            symbol
            )
        if average_buy_price is not None:
            cost_basis += quantity * average_buy_price
    # Unrealised profit
        unrealised_profit = total_value - cost_basis

# Realised profit
        realised_profit = get_total_realised_profit(username)

# Portfolio return %
        return_pct = (
            (unrealised_profit / cost_basis) * 100
            if cost_basis > 0
            else 0.0
            )
    largest_stock = portfolio.loc[
        portfolio["Total Value"].idxmax(),
        "Symbol"
    ]

    largest_value = portfolio["Total Value"].max()

    allocation = (largest_value / total_value) * 100

    # Calculate average buy price for every holding
    portfolio["Average Buy Price"] = portfolio["Symbol"].apply(
        lambda s: get_average_buy_price(username, s)
        )

    # Return percentage for each stock
    portfolio["Return %"] = (
        (portfolio["Current Price"] - portfolio["Average Buy Price"])
        / portfolio["Average Buy Price"] * 100
    )

# Convert to numeric and ignore invalid values
    portfolio["Return %"] = pd.to_numeric(portfolio["Return %"], errors="coerce")
    if portfolio["Return %"].notna().any():
        best_stock = portfolio.loc[portfolio["Return %"].idxmax()]
        worst_stock = portfolio.loc[portfolio["Return %"].idxmin()]
    else:

        best_stock = None

        worst_stock = None
    st.subheader("📊 Portfolio Statistics")


    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "💰 Portfolio Value",
            f"${total_value:,.2f}"
            )

    with c2:
        st.metric(
            "💵 Portfolio Cost Basis",
            f"${cost_basis:,.2f}"
            )

    with c3:
        st.metric(
            "📈 Unrealised Profit",
            f"${unrealised_profit:,.2f}",
            delta=f"{return_pct:.2f}%"
            )

    with c4:
        st.metric(
            "💸 Realised Profit",
            f"${realised_profit:,.2f}"
            )

    st.divider()

    st.subheader("🏆 Performance Leaders")
    col1, col2 = st.columns(2)

    with col1:
        if best_stock is not None:
            st.metric(
                "🏆 Best Performer",
                best_stock["Symbol"],
                f"{best_stock['Return %']:.2f}%"
                )
        else:
            st.info("No best performer available")

    with col2:
        if worst_stock is not None:
            st.metric(
                "📉 Worst Performer",
                worst_stock["Symbol"],
                f"{worst_stock['Return %']:.2f}%"
                )
        else:
            st.info("No worst performer available")

            st.divider()

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "📦 Holdings",
            total_stocks
            )

    with c2:
        st.metric(
            "🪙 Total Shares",
            total_shares
            )

    with c3:
        st.metric(
            "🏆 Largest Holding",
            largest_stock
            )

    # ======================================================
    # LARGEST HOLDING
    # ======================================================

    st.subheader("🏆 Largest Holding")

    st.success(
        f"""
### {largest_stock}

**Portfolio Value**

${largest_value:,.2f}

**Allocation**

{allocation:.2f}%
"""
    )

    st.divider()

    # ======================================================
    # QUICK PORTFOLIO SUMMARY
    # ======================================================

    summary1, summary2, summary3 = st.columns(3)

    with summary1:
        st.metric(
            "Largest Stock",
            largest_stock
        )

    with summary2:
        st.metric(
            "Largest Allocation",
            f"{allocation:.2f}%"
        )

    with summary3:
        st.metric(
            "Average Holding Value",
            f"${(total_value/total_stocks):,.2f}"
        )

    st.divider()
# ======================================================
    # PORTFOLIO VISUALIZATION
    # ======================================================
    st.subheader("📊 Portfolio Allocation")

    left, right = st.columns(2)

    with left:

        pie = px.pie(
            portfolio,
            names="Symbol",
            values="Total Value",
            hole=0.55,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )

        pie.update_traces(
            textinfo="percent+label",
            textposition="inside"
        )

        pie.update_layout(
            margin=dict(l=10, r=10, t=40, b=10)
        )

        st.plotly_chart(
            pie,
            use_container_width=True
        )

    with right:

        bar = px.bar(
            portfolio,
            x="Symbol",
            y="Quantity",
            color="Quantity",
            text_auto=True,
            color_continuous_scale="Viridis"
        )

        bar.update_layout(
            showlegend=False,
            xaxis_title="Stock",
            yaxis_title="Number of Shares"
        )

        st.plotly_chart(
            bar,
            use_container_width=True
        )

    st.divider()

    # ======================================================
    # ALLOCATION BREAKDOWN
    # ======================================================

    allocation_df = portfolio.copy()

    allocation_df["Allocation %"] = (
        allocation_df["Total Value"]
        / total_value
        * 100
    ).round(2)

    allocation_df = allocation_df.sort_values(
        by="Allocation %",
        ascending=False
    )

    st.subheader("📋 Allocation Breakdown")

    st.dataframe(
        allocation_df.style.format({
            "Current Price": "${:.2f}",
            "Total Value": "${:,.2f}",
            "Allocation %": "{:.2f}%"
        }),
        use_container_width=True
    )

    st.divider()

    # ======================================================
    # PORTFOLIO INSIGHTS
    # ======================================================

    st.subheader("📝 Portfolio Insights")

    if allocation >= 40:

        st.warning(
            f"""
Your largest holding (**{largest_stock}**) represents
**{allocation:.2f}%** of your portfolio.

Consider reducing concentration risk by investing
in additional assets or ETFs.
"""
        )

    elif allocation >= 25:

        st.info(
            f"""
Your largest holding (**{largest_stock}**) accounts for
**{allocation:.2f}%** of the portfolio.

The allocation is acceptable but should be monitored.
"""
        )

    else:

        st.success(
            "Your portfolio allocation appears well balanced."
        )

    st.divider()

    # ======================================================
    # PORTFOLIO SUMMARY
    # ======================================================

    st.subheader("📑 Portfolio Summary")

    st.info(
        f"""
### Investment Summary

• Portfolio Value : **${total_value:,.2f}**

• Total Holdings : **{total_stocks}**

• Total Shares : **{total_shares}**

• Largest Holding : **{largest_stock}**

• Largest Allocation : **{allocation:.2f}%**
"""
    )

    st.divider()

    # ======================================================
    # DOWNLOAD PORTFOLIO DATA
    # ======================================================

    csv = allocation_df.to_csv(index=False)

    st.download_button(
        label="⬇ Download Portfolio Data",
        data=csv,
        file_name="portfolio_details.csv",
        mime="text/csv",
        use_container_width=True
    )
# ==========================================================
# TRANSACTIONS
# ==========================================================
elif page == "Transactions":
    st.subheader("🧾 Transaction History")
    try:
        username = st.session_state.get("username")
        if not username:
            st.error("User session not found.")
            st.stop()

        # Always fetch fresh data from SQLite
        transactions = get_transactions(username)
        # Convert stored UTC transaction time to India time
        if transactions is not None and not transactions.empty:
            print("\nRAW TRANSACTIONS FROM DATABASE:", flush=True)
        print(
            transactions.tail(10).to_string(index=False),
            flush=True
            )
        print(
            "\n===== TRANSACTION TIME DEBUG =====",
            flush=True
            )
        if transactions is not None and not transactions.empty:
            print(
                transactions[
                    ["symbol", "transaction_type", "transaction_date"]
                    ].head(5).to_string(index=False),
                    flush=True
                    )
            print(
                "Date dtype:",
                transactions["transaction_date"].dtype,
                flush=True
                )
            print(
                "==================================\n",
                flush=True
                )

        if transactions is None:
            st.info("No transactions found.")

        elif not isinstance(transactions, pd.DataFrame):
            st.error(
                "Transaction history returned an invalid data type."
                )

        elif transactions.empty:
            st.info("No transactions found.")

        else:
            # Work on a copy
            transactions = transactions.copy()

            # Convert date
            if "transaction_date" in transactions.columns:
                transactions["transaction_date"] = pd.to_datetime(
                    transactions["transaction_date"],
                    errors="coerce"
                    )

                # Newest transaction first
                transactions = transactions.sort_values(
                    "transaction_date",
                    ascending=False
                    )

            # Clean numeric columns
            if "quantity" in transactions.columns:
                transactions["quantity"] = pd.to_numeric(
                    transactions["quantity"],
                    errors="coerce"
                    ).fillna(0).astype(int)

            if "price" in transactions.columns:
                transactions["price"] = pd.to_numeric(
                    transactions["price"],
                    errors="coerce"
                    ).fillna(0.0)

            if "realised_profit" in transactions.columns:
                transactions["realised_profit"] = pd.to_numeric(
                    transactions["realised_profit"],
                    errors="coerce"
                ).fillna(0.0)

            transactions = transactions.reset_index(drop=True)

            # ------------------------------------------
            # Debug: verify latest database records
            # ------------------------------------------
            print(
                "\n========== TRANSACTION HISTORY ==========",
                flush=True
            )
            print(
                f"Username: {username}",
                flush=True
            )
            print(
                f"Rows: {len(transactions)}",
                flush=True
            )
            print(
                transactions.head(10).to_string(index=False),
                flush=True
            )
            print(
                "=========================================\n",
                flush=True
            )

            # ------------------------------------------
            # Summary
            # ------------------------------------------
            total_transactions = len(transactions)

            buy_count = (
                transactions["transaction_type"]
                .astype(str)
                .str.upper()
                .eq("BUY")
                .sum()
            )

            sell_count = (
                transactions["transaction_type"]
                .astype(str)
                .str.upper()
                .eq("SELL")
                .sum()
            )

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Total Transactions",
                total_transactions
            )

            col2.metric(
                "BUY Transactions",
                int(buy_count)
            )

            col3.metric(
                "SELL Transactions",
                int(sell_count)
            )

            st.divider()

            # ------------------------------------------
            # Display
            # ------------------------------------------
            st.dataframe(
                transactions,
                width="stretch",
                hide_index=True,
                column_config={
                    "symbol": st.column_config.TextColumn(
                        "Symbol"
                    ),
                    "quantity": st.column_config.NumberColumn(
                        "Quantity",
                        format="%d"
                        ),
                        "price": st.column_config.NumberColumn(
                            "Price",
                            format="%.2f"
                            ),
                            "transaction_type": (
                                st.column_config.TextColumn(
                                    "Type"
                                    )
                                    ),
                                    "transaction_date": (
                                        st.column_config.DatetimeColumn(
                                            "Date",
                                            format="DD/MM/YYYY HH:mm:ss"
                                        )
                                    ),
                                    "realised_profit": (
                                        st.column_config.NumberColumn(
                                            "Realised Profit",
                                            format="%.2f"
                                        )
                                    )
                }
            )
    except Exception as e:
        st.error(
            f"Could not load transaction history: "
            f"{type(e).__name__}: {e}"
            )
        print(
            "\n========== TRANSACTION HISTORY ERROR ==========",
            flush=True
            )
        traceback.print_exc()
        print(
            "===============================================\n",
            flush=True
            )
# ==========================================================
# RISK ANALYSIS
# ==========================================================
elif page == "Risk Analysis":
    st.subheader("⚠ Portfolio Risk Analysis")
    st.caption("Analyze the overall market risk of your investment portfolio")

    # ======================================================
    # CALCULATE RISK METRICS
    # ======================================================

    volatility = portfolio_volatility(
        portfolio["Symbol"].tolist()
    )

    history = portfolio_history(
        portfolio["Symbol"].tolist(),
        portfolio["Quantity"].tolist()
    )

    # ======================================================
    # RISK CLASSIFICATION
    # ======================================================

    if volatility < 2:
        risk_level = "🟢 Low Risk"
        risk_message = (
            "Excellent diversification with low volatility."
        )

    elif volatility < 4:
        risk_level = "🟡 Moderate Risk"
        risk_message = (
            "Moderate market risk. Portfolio should be monitored."
        )

    else:
        risk_level = "🔴 High Risk"
        risk_message = (
            "Portfolio is highly volatile. Rebalancing is recommended."
        )

    risk_score = max(0, 100 - volatility * 10)

    # ======================================================
    # RISK METRICS
    # ======================================================

    st.subheader("📊 Risk Metrics")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric(
            "📉 Portfolio Volatility",
            f"{volatility:.2f}%"
        )

    with c2:
        st.metric(
            "⚠ Risk Level",
            risk_level
        )

    with c3:
        st.metric(
            "❤️ Risk Score",
            f"{risk_score:.0f}/100"
        )

    st.divider()

    # ======================================================
    # RISK GAUGE
    # ======================================================

    st.subheader("📈 Portfolio Risk Gauge")

    gauge = go.Figure(

        go.Indicator(

            mode="gauge+number",

            value=volatility,

            title={
                "text": "Portfolio Volatility (%)"
            },

            gauge={

                "axis": {
                    "range": [0, 10]
                },

                "bar": {
                    "color": "royalblue"
                },

                "steps": [

                    {
                        "range": [0, 2],
                        "color": "#2ecc71"
                    },

                    {
                        "range": [2, 5],
                        "color": "#f1c40f"
                    },

                    {
                        "range": [5, 10],
                        "color": "#e74c3c"
                    }

                ]
            }
        )
    )

    st.plotly_chart(
        gauge,
        use_container_width=True
    )

    st.divider()

    # ======================================================
    # PORTFOLIO PERFORMANCE
    # ======================================================

    st.subheader("📈 Portfolio Performance Trend")

    if history is not None and not history.empty:

        performance = px.line(
            history,
            x="Date",
            y="Portfolio Value",
            markers=True,
            title="Historical Portfolio Performance"
        )

        performance.update_layout(
            hovermode="x unified",
            xaxis_title="Date",
            yaxis_title="Portfolio Value ($)"
        )

        st.plotly_chart(
            performance,
            use_container_width=True
        )

    else:

        st.warning(
            "Historical portfolio performance data is unavailable."
        )

    st.divider()

    # ======================================================
    # PORTFOLIO ALLOCATION
    # ======================================================

    st.subheader("🥧 Portfolio Allocation")

    pie = px.pie(
        portfolio,
        names="Symbol",
        values="Total Value",
        hole=0.55,
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    pie.update_traces(
        textinfo="percent+label",
        textposition="inside"
    )

    st.plotly_chart(
        pie,
        use_container_width=True
    )

    st.divider()
# ======================================================
    # AI RISK ASSESSMENT
    # ======================================================

    st.subheader("🤖 AI Risk Assessment")

    st.progress(min(risk_score / 100, 1.0))

    if volatility < 2:

        st.success(
            f"""
### Excellent Portfolio

✅ {risk_message}

### Recommendations

• Continue long-term investing.

• Maintain current diversification.

• Review your portfolio every 6 months.

• Continue systematic investing.
"""
        )

    elif volatility < 4:

        st.warning(
            f"""
### Moderate Risk Portfolio

⚠ {risk_message}

### Recommendations

• Diversify across additional sectors.

• Increase ETF allocation.

• Reduce concentration in large holdings.

• Monitor your portfolio monthly.
"""
        )

    else:

        st.error(
            f"""
### High Risk Portfolio

🚨 {risk_message}

### Recommendations

• Reduce high-risk positions.

• Increase exposure to defensive stocks.

• Add Index ETFs or Bonds.

• Rebalance your portfolio immediately.
"""
        )

    st.divider()

    # ======================================================
    # RISK SUMMARY
    # ======================================================

    left, right = st.columns(2)

    with left:

        st.info(
            f"""
### Portfolio Risk Summary

📉 Volatility

**{volatility:.2f}%**

⚠ Risk Level

**{risk_level}**

❤️ Risk Score

**{risk_score:.0f}/100**
"""
        )

    with right:

        recommendations = []

        if volatility >= 5:
            recommendations.append(
                "• High market volatility detected."
            )

        if risk_score < 60:
            recommendations.append(
                "• Portfolio requires immediate rebalancing."
            )

        if risk_score >= 80:
            recommendations.append(
                "• Portfolio risk is under good control."
            )

        if len(portfolio) < 5:
            recommendations.append(
                "• Increase the number of holdings."
            )

        if not recommendations:
            recommendations.append(
                "• Continue monitoring your investments regularly."
            )

        st.info(
            "### AI Suggestions\n\n"
            + "\n".join(recommendations)
        )

    st.divider()

    # ======================================================
    # SUGGESTED ACTIONS
    # ======================================================

    st.subheader("📌 Suggested Actions")

    st.info(
        """
### Recommended Best Practices

• Diversify investments across sectors.

• Keep Technology exposure below 40%.

• Invest regularly using SIP.

• Include Index ETFs.

• Review portfolio monthly.

• Rebalance every quarter.

• Monitor volatility regularly.

• Maintain a long-term investment strategy.
"""
    )

    st.divider()

    # ======================================================
    # DOWNLOAD RISK REPORT
    # ======================================================

    risk_report = portfolio.copy()

    risk_report["Portfolio Volatility"] = volatility
    risk_report["Risk Level"] = risk_level
    risk_report["Risk Score"] = risk_score

    csv = risk_report.to_csv(index=False)

    st.download_button(
        label="⬇ Download Risk Report",
        data=csv,
        file_name="risk_analysis.csv",
        mime="text/csv",
        use_container_width=True
    )
# ==========================================================
# GLOBAL FOOTER
# ==========================================================

st.markdown("---")

footer_left, footer_center, footer_right = st.columns(3)

with footer_left:
    st.caption("📈 AI Portfolio Risk Analyzer")

with footer_center:
    st.caption("Version 2.0")

with footer_right:
    st.caption("Built with ❤️ using Streamlit")

st.markdown(
    """
<div style="text-align:center; padding:10px;">
    <h4>📊 Professional Investment Dashboard</h4>
    <p>
        AI-powered portfolio analytics including
        diversification, risk analysis, performance tracking,
        financial metrics, and visualization.
    </p>
</div>
""",
    unsafe_allow_html=True,
)

st.markdown("---")

st.caption(
    "© 2026 AI Portfolio Risk Analyzer | "
    "Built with Streamlit, Plotly, Pandas & yFinance"
)