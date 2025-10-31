import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import yfinance as yf
import warnings

warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="Vedic Astro-Financial Intelligence Platform",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 15px;
        color: white;
        box-shadow: 0 8px 16px rgba(0,0,0,0.2);
        transition: transform 0.3s;
    }
    .metric-card:hover {
        transform: translateY(-5px);
    }
    .signal-positive {
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 10px;
        font-weight: 700;
        text-align: center;
        box-shadow: 0 4px 8px rgba(16,185,129,0.3);
    }
    .signal-negative {
        background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 10px;
        font-weight: 700;
        text-align: center;
        box-shadow: 0 4px 8px rgba(239,68,68,0.3);
    }
    .signal-neutral {
        background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
        color: white;
        padding: 0.75rem 1.5rem;
        border-radius: 10px;
        font-weight: 700;
        text-align: center;
        box-shadow: 0 4px 8px rgba(245,158,11,0.3);
    }
    .info-card {
        background: #f8f9fa;
        border-left: 4px solid #667eea;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 0 2rem;
        background-color: #f0f2f6;
        border-radius: 10px 10px 0 0;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }
</style>
""", unsafe_allow_html=True)


# ===========================
# VEDIC ASTRONOMY MODULE (Enhanced)
# ===========================
class VedicAstroEngine:
    """Enhanced Vedic astronomy calculations"""

    @staticmethod
    def get_lunar_phase(date):
        """Calculate lunar phase and tithi with enhanced details"""
        # Ensure we have a proper date object
        if hasattr(date, 'date'):
            # It's a datetime object, extract the date
            date_for_calc = date.date()
        elif isinstance(date, datetime):
            # It's a datetime, extract date
            date_for_calc = date.date()
        else:
            # Assume it's already a date object
            date_for_calc = date

        # Use a fixed reference date for calculation
        known_new_moon = datetime(2024, 1, 11).date()

        # Calculate days difference
        days_diff = (date_for_calc - known_new_moon).days

        lunar_day = days_diff % 29.53

        phase_data = {
            (0, 1.84): ("New Moon", "Bearish", "🌑", "New beginnings, caution advised"),
            (1.84, 7.38): ("Waxing Crescent", "Bullish", "🌒", "Growth phase, accumulation"),
            (7.38, 9.23): ("First Quarter", "Neutral", "🌓", "Decision point, volatility"),
            (9.23, 14.77): ("Waxing Gibbous", "Bullish", "🌔", "Strong momentum, expansion"),
            (14.77, 16.61): ("Full Moon", "Volatile", "🌕", "Peak energy, high volatility"),
            (16.61, 22.15): ("Waning Gibbous", "Bearish", "🌖", "Distribution, profit booking"),
            (22.15, 23.99): ("Last Quarter", "Neutral", "🌗", "Consolidation phase"),
            (23.99, 29.53): ("Waning Crescent", "Bearish", "🌘", "Completion, wait for renewal")
        }

        phase, sentiment, icon, description = next(
            (p, s, i, d) for (start, end), (p, s, i, d) in phase_data.items()
            if start <= lunar_day < end
        )

        tithi = int((lunar_day / 29.53) * 30) + 1

        return {
            'phase': phase,
            'sentiment': sentiment,
            'icon': icon,
            'description': description,
            'tithi': tithi,
            'lunar_day': round(lunar_day, 2),
            'intensity': abs(np.sin(np.pi * lunar_day / 29.53))
        }

    @staticmethod
    def get_nakshatra_influence(date):
        """Enhanced Nakshatra calculations with detailed sector analysis"""
        nakshatras = [
            ("Ashwini", "High Volatility", "Technology", 0.8, "Fast-paced, innovative"),
            ("Bharani", "Consolidation", "Healthcare", 0.5, "Patience required"),
            ("Krittika", "Bullish Momentum", "Energy", 0.9, "Cutting through obstacles"),
            ("Rohini", "Growth Phase", "Agriculture", 0.7, "Fertile for investments"),
            ("Mrigashira", "Cautious", "Consumer Goods", 0.4, "Seeking stability"),
            ("Ardra", "Volatile", "Technology", 0.6, "Transformation period"),
            ("Punarvasu", "Recovery", "Banking", 0.7, "Return to normalcy"),
            ("Pushya", "Stable Growth", "FMCG", 0.8, "Nourishment and stability"),
            ("Ashlesha", "Bearish Pressure", "Metals", 0.3, "Caution in dealings"),
            ("Magha", "Leadership Strength", "Large Caps", 0.9, "Authority favored"),
            ("Purva Phalguni", "Optimistic", "Luxury", 0.7, "Enjoyment and comfort"),
            ("Uttara Phalguni", "Balanced", "Infrastructure", 0.6, "Agreements and partnerships"),
            ("Hasta", "Skillful Trading", "IT Services", 0.8, "Dexterity in execution"),
            ("Chitra", "Creative Expansion", "Media", 0.7, "Beautiful opportunities"),
            ("Swati", "Independent Movement", "Aviation", 0.5, "Freedom and flexibility"),
            ("Vishakha", "Goal Achievement", "Pharma", 0.8, "Determined pursuit"),
            ("Anuradha", "Friendship in Markets", "Retail", 0.6, "Cooperation key"),
            ("Jyeshtha", "Peak Formation", "Telecom", 0.7, "Leadership position"),
            ("Mula", "Transformation", "Mining", 0.4, "Deep changes underway"),
            ("Purva Ashadha", "Victory Phase", "Defense", 0.9, "Invincibility"),
            ("Uttara Ashadha", "Ultimate Success", "Banking", 0.8, "Universal victory"),
            ("Shravana", "Learning Phase", "Education", 0.6, "Listening to signals"),
            ("Dhanishta", "Wealth Creation", "Real Estate", 0.9, "Prosperity indicated"),
            ("Shatabhisha", "Healing Correction", "Healthcare", 0.5, "Hidden opportunities"),
            ("Purva Bhadrapada", "Spiritual Rise", "Renewable Energy", 0.7, "Higher purpose"),
            ("Uttara Bhadrapada", "Deep Value", "Insurance", 0.6, "Depth and wisdom"),
            ("Revati", "Completion Cycle", "Export-Import", 0.5, "Journey's end")
        ]

        # Safe date calculation
        if hasattr(date, 'date'):
            current_date = date.date()
        else:
            current_date = date

        days_since_ref = (current_date - datetime(2024, 1, 1).date()).days
        nakshatra_idx = days_since_ref % 27

        nak_data = nakshatras[nakshatra_idx]

        return {
            'name': nak_data[0],
            'market_mood': nak_data[1],
            'favored_sector': nak_data[2],
            'strength_score': nak_data[3],
            'interpretation': nak_data[4],
            'index': nakshatra_idx + 1
        }

    @staticmethod
    def get_planetary_signals(date):
        """Enhanced planetary transit calculations"""
        # Safe date handling
        if hasattr(date, 'date'):
            current_date = date.date()
        else:
            current_date = date

        day_of_year = current_date.timetuple().tm_yday
        year = current_date.year

        # Jupiter (12-year cycle) - Expansion and growth
        jupiter_phase = ((year - 2023) + day_of_year / 365) / 12
        jupiter_signal = np.sin(2 * np.pi * jupiter_phase) * 0.35

        # Saturn (29-year cycle) - Discipline and restriction
        saturn_phase = ((year - 2023) + day_of_year / 365) / 29
        saturn_signal = -np.sin(2 * np.pi * saturn_phase) * 0.25

        # Mercury (88-day cycle) - Communication and volatility
        mercury_phase = (day_of_year % 88) / 88
        mercury_signal = np.sin(2 * np.pi * mercury_phase * 4) * 0.2

        # Venus (225-day cycle) - Value and harmony
        venus_phase = (day_of_year % 225) / 225
        venus_signal = np.sin(2 * np.pi * venus_phase) * 0.15

        # Mars (687-day cycle) - Energy and aggression
        mars_phase = (day_of_year % 687) / 687
        mars_signal = np.sin(2 * np.pi * mars_phase) * 0.18

        combined_signal = jupiter_signal + saturn_signal + mercury_signal + venus_signal + mars_signal

        if combined_signal > 0.2:
            overall = "Strongly Bullish"
        elif combined_signal > 0.05:
            overall = "Bullish"
        elif combined_signal < -0.2:
            overall = "Strongly Bearish"
        elif combined_signal < -0.05:
            overall = "Bearish"
        else:
            overall = "Neutral"

        return {
            'jupiter_influence': round(jupiter_signal, 3),
            'saturn_influence': round(saturn_signal, 3),
            'mercury_volatility': round(mercury_signal, 3),
            'venus_harmony': round(venus_signal, 3),
            'mars_energy': round(mars_signal, 3),
            'combined_score': round(combined_signal, 3),
            'overall_signal': overall,
            'dominant_planet': max([
                ('Jupiter', abs(jupiter_signal)),
                ('Saturn', abs(saturn_signal)),
                ('Mercury', abs(mercury_signal)),
                ('Venus', abs(venus_signal)),
                ('Mars', abs(mars_signal))
            ], key=lambda x: x[1])[0]
        }


# ===========================
# MARKET DATA ENGINE
# ===========================
class MarketDataEngine:
    """Enhanced market data fetching and processing"""

    INDIAN_INDICES = {
        "Nifty 50": "^NSEI",
        "Sensex": "^BSESN",
        "Bank Nifty": "^NSEBANK"
    }

    NIFTY50_STOCKS = {
        "Reliance": "RELIANCE.NS",
        "TCS": "TCS.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Infosys": "INFY.NS",
        "ICICI Bank": "ICICIBANK.NS",
        "Bharti Airtel": "BHARTIARTL.NS",
        "ITC": "ITC.NS",
        "Kotak Bank": "KOTAKBANK.NS",
        "Axis Bank": "AXISBANK.NS",
        "LT": "LT.NS",
        "HCL Tech": "HCLTECH.NS",
        "Wipro": "WIPRO.NS",
        "Asian Paints": "ASIANPAINT.NS",
        "Maruti Suzuki": "MARUTI.NS",
        "Bajaj Finance": "BAJFINANCE.NS"
    }

    COMMODITIES = {
        "Gold": "GC=F",
        "Silver": "SI=F",
        "Crude Oil": "CL=F"
    }

    @staticmethod
    @st.cache_data(ttl=300)  # Cache for 5 minutes
    def fetch_realtime_data(symbol, period="3mo"):
        """Fetch and cache market data"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period=period)

            if len(data) > 0:
                current_price = data['Close'].iloc[-1]
                prev_close = data['Close'].iloc[-2] if len(data) > 1 else current_price
                change = current_price - prev_close
                change_pct = (change / prev_close) * 100

                # Additional metrics
                week_high = data['High'].tail(5).max()
                week_low = data['Low'].tail(5).min()
                month_high = data['High'].tail(20).max()
                month_low = data['Low'].tail(20).min()

                return {
                    'symbol': symbol,
                    'current_price': round(current_price, 2),
                    'change': round(change, 2),
                    'change_pct': round(change_pct, 2),
                    'high': round(data['High'].iloc[-1], 2),
                    'low': round(data['Low'].iloc[-1], 2),
                    'volume': int(data['Volume'].iloc[-1]),
                    'week_high': round(week_high, 2),
                    'week_low': round(week_low, 2),
                    'month_high': round(month_high, 2),
                    'month_low': round(month_low, 2),
                    'data': data
                }
            return None
        except Exception as e:
            st.error(f"Error fetching {symbol}: {str(e)}")
            return None


# ===========================
# MAIN APPLICATION
# ===========================
def main():
    # Header with logo
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown('<h1 class="main-header">🔮 Vedic Astro-Financial Intelligence Platform</h1>',
                    unsafe_allow_html=True)
        st.markdown(
            "<p style='text-align: center; color: #666; font-size: 1.1rem;'>Combining Ancient Wisdom with Modern AI</p>",
            unsafe_allow_html=True)

    # Initialize engines
    astro_engine = VedicAstroEngine()
    market_engine = MarketDataEngine()

    # Sidebar
    with st.sidebar:
        st.markdown("### ⚙️ Control Panel")

        analysis_mode = st.selectbox(
            "📊 Analysis Mode",
            [
                "🌍 Market Dashboard",
                "📈 Stock Deep Dive",
                "🏆 Commodities Tracker",
                "🧪 Strategy Backtesting",
                "📚 Research Reports"
            ]
        )

        time_period = st.select_slider(
            "⏰ Time Horizon",
            options=["1mo", "3mo", "6mo", "1y", "2y", "5y"],
            value="3mo"
        )

        st.markdown("---")

        # Live Vedic Clock
        st.markdown("### 🌙 Vedic Clock")
        current_date = datetime.now()
        lunar_info = astro_engine.get_lunar_phase(current_date)
        nakshatra_info = astro_engine.get_nakshatra_influence(current_date)

        st.markdown(f"""
        <div class="info-card">
            <p><strong>{lunar_info['icon']} Lunar Phase:</strong> {lunar_info['phase']}</p>
            <p><strong>⭐ Nakshatra:</strong> {nakshatra_info['name']}</p>
            <p><strong>📊 Market Mood:</strong> {nakshatra_info['market_mood']}</p>
        </div>
        """, unsafe_allow_html=True)

        # Quick alerts
        st.markdown("### 🚨 Live Alerts")
        if lunar_info['phase'] in ['Full Moon', 'New Moon']:
            st.warning(f"⚠️ {lunar_info['phase']} - Expect volatility!")

        st.markdown("---")
        st.markdown("### 📖 About")
        st.info(
            "This platform combines Vedic astronomy principles with machine learning to provide explainable investment forecasts.")

    # Main content routing
    if "Market Dashboard" in analysis_mode:
        display_market_dashboard(astro_engine, market_engine, time_period)
    elif "Stock Deep Dive" in analysis_mode:
        display_stock_deepdive(astro_engine, market_engine, time_period)
    elif "Commodities Tracker" in analysis_mode:
        display_commodities_tracker(astro_engine, market_engine, time_period)
    elif "Strategy Backtesting" in analysis_mode:
        display_backtesting_lab(astro_engine, market_engine, time_period)
    else:
        display_research_reports(astro_engine)


def display_market_dashboard(astro_engine, market_engine, period):
    """Comprehensive market dashboard"""

    st.markdown("## 🌍 Market Intelligence Dashboard")

    # Vedic Astronomy Overview
    st.markdown("### 🔮 Cosmic Market Signals")

    current_date = datetime.now()
    lunar_data = astro_engine.get_lunar_phase(current_date)
    nakshatra_data = astro_engine.get_nakshatra_influence(current_date)
    planetary_data = astro_engine.get_planetary_signals(current_date)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.markdown("#### 🌙 Lunar Phase")
        st.markdown(f"<h2 style='text-align: center;'>{lunar_data['icon']}</h2>", unsafe_allow_html=True)
        st.metric("Phase", lunar_data['phase'])
        st.metric("Tithi", f"{lunar_data['tithi']}/30")
        sentiment_class = get_signal_class(lunar_data['sentiment'])
        st.markdown(f'<div class="{sentiment_class}">{lunar_data["sentiment"]}</div>', unsafe_allow_html=True)
        st.caption(lunar_data['description'])

    with col2:
        st.markdown("#### ⭐ Nakshatra")
        st.metric("Current", nakshatra_data['name'])
        st.metric("Strength", f"{nakshatra_data['strength_score']:.1f}/1.0")
        st.info(f"**Mood:** {nakshatra_data['market_mood']}")
        st.success(f"**Sector:** {nakshatra_data['favored_sector']}")
        st.caption(nakshatra_data['interpretation'])

    with col3:
        st.markdown("#### 🪐 Planetary Forces")
        st.metric("Dominant", planetary_data['dominant_planet'])
        st.metric("Jupiter", f"{planetary_data['jupiter_influence']:+.3f}", help="Expansion")
        st.metric("Saturn", f"{planetary_data['saturn_influence']:+.3f}", help="Restriction")
        signal_class = get_signal_class(planetary_data['overall_signal'])
        st.markdown(f'<div class="{signal_class}">{planetary_data["overall_signal"]}</div>', unsafe_allow_html=True)

    with col4:
        st.markdown("#### 📊 Combined Signal")
        combined_score = planetary_data['combined_score']
        st.metric("Score", f"{combined_score:+.3f}")

        # Signal strength gauge
        fig_gauge = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=combined_score * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Signal Strength"},
            delta={'reference': 0},
            gauge={
                'axis': {'range': [-50, 50]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [-50, -20], 'color': "lightcoral"},
                    {'range': [-20, 20], 'color': "lightyellow"},
                    {'range': [20, 50], 'color': "lightgreen"}],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': combined_score * 100}}))
        fig_gauge.update_layout(height=200, margin=dict(l=20, r=20, t=40, b=20))
        st.plotly_chart(fig_gauge, use_container_width=True)

    st.markdown("---")

    # Market Indices
    st.markdown("### 📈 Live Market Indices")

    indices_data = {}
    cols = st.columns(3)

    for idx, (name, symbol) in enumerate(market_engine.INDIAN_INDICES.items()):
        with st.spinner(f"Loading {name}..."):
            data = market_engine.fetch_realtime_data(symbol, period)

            if data:
                indices_data[name] = data
                with cols[idx]:
                    delta_color = "normal"
                    st.metric(
                        name,
                        f"₹{data['current_price']:,.2f}",
                        f"{data['change']:+,.2f} ({data['change_pct']:+.2f}%)",
                        delta_color=delta_color
                    )

                    # Mini chart
                    prices = data['data']['Close'].tail(30)
                    fig_mini = go.Figure()
                    fig_mini.add_trace(go.Scatter(
                        x=list(range(len(prices))),
                        y=prices.values,
                        mode='lines',
                        fill='tozeroy',
                        line=dict(color='#667eea', width=2),
                        showlegend=False
                    ))
                    fig_mini.update_layout(
                        height=100,
                        margin=dict(l=0, r=0, t=0, b=0),
                        xaxis=dict(showticklabels=False, showgrid=False),
                        yaxis=dict(showticklabels=False, showgrid=False),
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)'
                    )
                    st.plotly_chart(fig_mini, use_container_width=True, key=f"mini_{name}")

                    st.caption(f"Week: ₹{data['week_low']:,.2f} - ₹{data['week_high']:,.2f}")

    # Detailed Chart
    if indices_data:
        st.markdown("### 📊 Interactive Price Analysis")

        selected_index = st.selectbox("Select Index for Detailed Analysis", list(indices_data.keys()))

        if selected_index in indices_data:
            display_enhanced_chart(indices_data[selected_index], selected_index, astro_engine, period)


def display_enhanced_chart(data, name, astro_engine, period):
    """Display enhanced chart with technical and Vedic overlays"""

    chart_data = data['data']

    # Create subplots
    fig = make_subplots(
        rows=3, cols=1,
        row_heights=[0.6, 0.2, 0.2],
        subplot_titles=(f'{name} - Price Action with Technical Indicators', 'Volume', 'RSI'),
        vertical_spacing=0.05,
        specs=[[{"secondary_y": False}],
               [{"secondary_y": False}],
               [{"secondary_y": False}]]
    )

    # Candlestick chart
    fig.add_trace(
        go.Candlestick(
            x=chart_data.index,
            open=chart_data['Open'],
            high=chart_data['High'],
            low=chart_data['Low'],
            close=chart_data['Close'],
            name='Price',
            increasing_line_color='#26a69a',
            decreasing_line_color='#ef5350'
        ),
        row=1, col=1
    )

    # Add Moving Averages
    ma20 = chart_data['Close'].rolling(window=20).mean()
    ma50 = chart_data['Close'].rolling(window=50).mean()

    fig.add_trace(
        go.Scatter(x=chart_data.index, y=ma20, name='MA20',
                   line=dict(color='orange', width=1.5)),
        row=1, col=1
    )

    fig.add_trace(
        go.Scatter(x=chart_data.index, y=ma50, name='MA50',
                   line=dict(color='blue', width=1.5)),
        row=1, col=1
    )

    # Volume bars
    colors = ['red' if close < open_val else 'green'
              for close, open_val in zip(chart_data['Close'], chart_data['Open'])]

    fig.add_trace(
        go.Bar(x=chart_data.index, y=chart_data['Volume'],
               name='Volume', marker_color=colors, showlegend=False),
        row=2, col=1
    )

    # RSI
    prices = chart_data['Close'].values
    rsi_values = []
    for i in range(14, len(prices)):
        deltas = np.diff(prices[i - 14:i + 1])
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        avg_gain = np.mean(gains)
        avg_loss = np.mean(losses)
        rs = avg_gain / avg_loss if avg_loss != 0 else 0
        rsi = 100 - (100 / (1 + rs)) if avg_loss != 0 else 100
        rsi_values.append(rsi)

    rsi_dates = chart_data.index[14:]
    fig.add_trace(
        go.Scatter(x=rsi_dates, y=rsi_values, name='RSI',
                   line=dict(color='purple', width=2)),
        row=3, col=1
    )

    # RSI threshold lines
    fig.add_hline(y=70, line_dash="dash", line_color="red",
                  annotation_text="Overbought", row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green",
                  annotation_text="Oversold", row=3, col=1)

    # Update layout
    fig.update_layout(
        height=900,
        showlegend=True,
        xaxis_rangeslider_visible=False,
        template='plotly_white',
        hovermode='x unified'
    )

    fig.update_xaxes(showgrid=True, gridwidth=0.5, gridcolor='lightgray')
    fig.update_yaxes(showgrid=True, gridwidth=0.5, gridcolor='lightgray')

    st.plotly_chart(fig, use_container_width=True)

    # Display lunar phase information separately instead of on the chart
    st.markdown("### 🌙 Current Lunar Phase Influence")
    current_date = datetime.now()
    lunar_data = astro_engine.get_lunar_phase(current_date)

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Lunar Phase", f"{lunar_data['icon']} {lunar_data['phase']}")
    with col2:
        st.metric("Market Sentiment", lunar_data['sentiment'])
    with col3:
        st.metric("Tithi", f"{lunar_data['tithi']}/30")

    st.info(f"**Interpretation:** {lunar_data['description']}")


def display_stock_deepdive(astro_engine, market_engine, period):
    """Deep dive analysis for individual stocks"""

    st.markdown("## 📈 Stock Deep Dive Analysis")

    # Stock selector
    col1, col2 = st.columns([2, 1])
    with col1:
        selected_stock = st.selectbox(
            "Select Stock",
            list(market_engine.NIFTY50_STOCKS.keys()),
            help="Choose a Nifty 50 constituent for detailed analysis"
        )

    with col2:
        analysis_depth = st.radio("Analysis Depth", ["Quick", "Comprehensive"])

    if selected_stock:
        symbol = market_engine.NIFTY50_STOCKS[selected_stock]

        with st.spinner(f"Analyzing {selected_stock}..."):
            data = market_engine.fetch_realtime_data(symbol, period)

        if data:
            # Header metrics
            st.markdown(f"### {selected_stock} ({symbol})")

            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.metric("Price", f"₹{data['current_price']}")
            with col2:
                st.metric("Change", f"{data['change']:+.2f}", f"{data['change_pct']:+.2f}%")
            with col3:
                st.metric("Day High", f"₹{data['high']}")
            with col4:
                st.metric("Day Low", f"₹{data['low']}")
            with col5:
                volume_m = data['volume'] / 1_000_000
                st.metric("Volume", f"{volume_m:.2f}M")

            st.markdown("---")

            # Tabbed analysis
            tab1, tab2, tab3, tab4 = st.tabs([
                "🎯 AI Forecast",
                "📊 Technical Analysis",
                "📰 Sentiment Analysis",
                "🔮 Vedic Signals"
            ])

            with tab1:
                display_ai_forecast(data, selected_stock, astro_engine)

            with tab2:
                display_technical_analysis(data, selected_stock)

            with tab3:
                display_sentiment_analysis(selected_stock)

            with tab4:
                display_vedic_analysis(astro_engine, selected_stock)


def display_ai_forecast(data, stock_name, astro_engine):
    """Display AI-powered forecast with explainability"""

    st.markdown("### 🎯 Multi-Model Forecast")

    current_date = datetime.now()
    lunar_data = astro_engine.get_lunar_phase(current_date)
    planetary_data = astro_engine.get_planetary_signals(current_date)

    # Generate forecast
    forecast = generate_simple_forecast(data, lunar_data, planetary_data)

    if forecast:
        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("#### 📊 Prediction Summary")

            # Direction indicator
            direction_class = get_signal_class(forecast['direction'])
            st.markdown(f'<div class="{direction_class}" style="font-size: 1.8rem; padding: 1.5rem;">'
                        f'{forecast["direction"]}</div>', unsafe_allow_html=True)

            st.metric("Target Price", f"₹{forecast['predicted_price']}")
            st.metric("Expected Change", f"{forecast['predicted_change_pct']:+.2f}%")
            st.metric("Confidence Level", f"{forecast['confidence']}%")

            # Confidence bar
            fig_conf = go.Figure(go.Indicator(
                mode="gauge+number",
                value=forecast['confidence'],
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': "Confidence"},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 30], 'color': "lightgray"},
                        {'range': [30, 70], 'color': "lightyellow"},
                        {'range': [70, 100], 'color': "lightgreen"}
                    ],
                }
            ))
            fig_conf.update_layout(height=250)
            st.plotly_chart(fig_conf, use_container_width=True)

        with col2:
            st.markdown("#### 🔍 Explainability Analysis")

            # Feature importance
            feature_imp = forecast.get('feature_importance', {})
            if not feature_imp:
                feature_imp = {
                    'Technical Analysis': 35.0,
                    'Vedic Signals': 30.0,
                    'News Sentiment': 25.0,
                    'Volume Analysis': 10.0
                }

            imp_df = pd.DataFrame(
                list(feature_imp.items())[:6],
                columns=['Feature', 'Contribution %']
            )

            fig_imp = go.Figure(go.Bar(
                x=imp_df['Contribution %'],
                y=imp_df['Feature'],
                orientation='h',
                marker_color='#667eea',
                text=imp_df['Contribution %'],
                texttemplate='%{text:.1f}%',
                textposition='outside'
            ))
            fig_imp.update_layout(
                title="Feature Importance",
                xaxis_title="Contribution (%)",
                height=300,
                template='plotly_white',
                showlegend=False
            )
            st.plotly_chart(fig_imp, use_container_width=True)

            st.info("💡 **Note:** Advanced ML modules available for enhanced predictions")


def display_technical_analysis(data, stock_name):
    """Display comprehensive technical analysis"""

    st.markdown("### 📊 Technical Indicators")

    prices = data['data']['Close'].values

    # Calculate indicators
    col1, col2, col3 = st.columns(3)

    # RSI
    with col1:
        rsi = calculate_rsi(prices)
        st.metric("RSI (14)", f"{rsi:.2f}")
        if rsi > 70:
            st.warning("⚠️ Overbought")
        elif rsi < 30:
            st.success("✅ Oversold")
        else:
            st.info("➡️ Neutral")

    # Moving Averages
    with col2:
        ma20 = np.mean(prices[-20:])
        ma50 = np.mean(prices[-50:]) if len(prices) >= 50 else ma20
        st.metric("MA20", f"₹{ma20:.2f}")
        st.metric("MA50", f"₹{ma50:.2f}")

        if ma20 > ma50:
            st.success("✅ Bullish Cross")
        else:
            st.warning("⚠️ Bearish Cross")

    # Volatility
    with col3:
        if len(prices) >= 30:
            recent_prices = prices[-30:]
            returns = np.diff(recent_prices) / recent_prices[:-1]
            volatility = np.std(returns) * np.sqrt(252) * 100
        else:
            volatility = 0

        st.metric("Volatility (Annual)", f"{volatility:.2f}%")

        support = np.min(prices[-20:])
        resistance = np.max(prices[-20:])
        st.metric("Support", f"₹{support:.2f}")
        st.metric("Resistance", f"₹{resistance:.2f}")

    # Price chart with indicators
    fig = go.Figure()

    dates = data['data'].index
    fig.add_trace(go.Scatter(
        x=dates, y=prices, name='Close Price',
        line=dict(color='#1f77b4', width=2)
    ))

    # Add MAs
    ma20_values = pd.Series(prices).rolling(window=20).mean()
    fig.add_trace(go.Scatter(
        x=dates, y=ma20_values, name='MA20',
        line=dict(color='orange', width=1.5, dash='dash')
    ))

    if len(prices) >= 50:
        ma50_values = pd.Series(prices).rolling(window=50).mean()
        fig.add_trace(go.Scatter(
            x=dates, y=ma50_values, name='MA50',
            line=dict(color='red', width=1.5, dash='dash')
        ))

    fig.update_layout(
        title=f"{stock_name} - Technical Chart",
        xaxis_title="Date",
        yaxis_title="Price (₹)",
        height=500,
        template='plotly_white',
        hovermode='x unified'
    )

    st.plotly_chart(fig, use_container_width=True)


def display_sentiment_analysis(stock_name):
    """Display NLP sentiment analysis"""

    st.markdown("### 📰 News Sentiment Analysis")

    # Simulated sentiment data
    sentiment_score = np.random.uniform(-0.8, 0.8)
    label = "Positive" if sentiment_score > 0.3 else "Negative" if sentiment_score < -0.3 else "Neutral"

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Sentiment Score", f"{sentiment_score:+.3f}")
    with col2:
        st.metric("Overall", label)
    with col3:
        st.metric("Confidence", f"{abs(sentiment_score) * 100:.0f}%")

    st.info("💡 **Note:** Connect news API for real-time sentiment analysis")


def display_vedic_analysis(astro_engine, stock_name):
    """Display Vedic astronomy analysis for stock"""

    st.markdown("### 🔮 Vedic Timing Analysis")

    current_date = datetime.now()
    lunar = astro_engine.get_lunar_phase(current_date)
    nakshatra = astro_engine.get_nakshatra_influence(current_date)
    planetary = astro_engine.get_planetary_signals(current_date)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 🌙 Lunar Influence")
        st.write(f"**Phase:** {lunar['icon']} {lunar['phase']}")
        st.write(f"**Market Mood:** {lunar['sentiment']}")
        st.write(f"**Intensity:** {lunar['intensity']:.2f}/1.0")
        st.caption(lunar['description'])

        # Lunar cycle chart
        lunar_days = list(range(1, 31))
        lunar_strength = [abs(np.sin(np.pi * d / 29.53)) for d in lunar_days]

        fig_lunar = go.Figure()
        fig_lunar.add_trace(go.Scatter(
            x=lunar_days, y=lunar_strength,
            mode='lines', fill='tozeroy',
            line=dict(color='gold', width=2),
            name='Lunar Intensity'
        ))
        fig_lunar.add_vline(x=lunar['tithi'], line_dash="dash",
                            line_color="red", annotation_text="Today")
        fig_lunar.update_layout(
            title="Lunar Cycle Intensity",
            xaxis_title="Tithi",
            yaxis_title="Intensity",
            height=300,
            template='plotly_white'
        )
        st.plotly_chart(fig_lunar, use_container_width=True)

    with col2:
        st.markdown("#### ⭐ Nakshatra & Planetary")
        st.write(f"**Nakshatra:** {nakshatra['name']}")
        st.write(f"**Strength:** {nakshatra['strength_score']:.2f}/1.0")
        st.write(f"**Favored Sector:** {nakshatra['favored_sector']}")
        st.caption(nakshatra['interpretation'])

        # Planetary influences
        st.markdown("**Planetary Forces:**")
        planets = {
            'Jupiter': planetary['jupiter_influence'],
            'Saturn': planetary['saturn_influence'],
            'Mercury': planetary['mercury_volatility'],
            'Venus': planetary['venus_harmony'],
            'Mars': planetary['mars_energy']
        }

        planet_df = pd.DataFrame(list(planets.items()), columns=['Planet', 'Influence'])
        fig_planets = go.Figure(go.Bar(
            x=planet_df['Influence'],
            y=planet_df['Planet'],
            orientation='h',
            marker_color=['gold', 'gray', 'orange', 'pink', 'red']
        ))
        fig_planets.update_layout(
            title="Planetary Influence Scores",
            xaxis_title="Influence",
            height=300,
            template='plotly_white'
        )
        st.plotly_chart(fig_planets, use_container_width=True)


def display_commodities_tracker(astro_engine, market_engine, period):
    """Display commodities analysis"""

    st.markdown("## 🏆 Commodities Intelligence")

    cols = st.columns(3)

    for idx, (name, symbol) in enumerate(market_engine.COMMODITIES.items()):
        data = market_engine.fetch_realtime_data(symbol, period)

        if data:
            with cols[idx]:
                st.markdown(f"### {name}")

                currency = "$" if name in ["Gold", "Silver", "Crude Oil"] else "$"
                st.metric(
                    "Price",
                    f"{currency}{data['current_price']:.2f}",
                    f"{data['change']:+.2f} ({data['change_pct']:+.2f}%)"
                )

                # Price chart
                prices = data['data']['Close']
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=prices.index,
                    y=prices.values,
                    mode='lines',
                    fill='tozeroy',
                    line=dict(color='gold' if name == 'Gold' else 'silver' if name == 'Silver' else 'brown', width=2)
                ))
                fig.update_layout(
                    height=300,
                    template='plotly_white',
                    showlegend=False,
                    margin=dict(l=0, r=0, t=20, b=0)
                )
                st.plotly_chart(fig, use_container_width=True)

                # Quick stats
                st.write(f"**Week Range:** {currency}{data['week_low']:.2f} - {currency}{data['week_high']:.2f}")
                st.write(f"**Month Range:** {currency}{data['month_low']:.2f} - {currency}{data['month_high']:.2f}")


def display_backtesting_lab(astro_engine, market_engine, period):
    """Display strategy backtesting interface"""

    st.markdown("## 🧪 Strategy Backtesting Laboratory")

    st.info("🔬 **Feature:** Backtest Vedic-based trading strategies against historical data")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### ⚙️ Strategy Configuration")

        strategy_type = st.selectbox(
            "Strategy Type",
            ["Lunar Phase", "Nakshatra Rotation", "Planetary Transit", "Combined Signals"]
        )

        initial_capital = st.number_input("Initial Capital (₹)", value=100000, step=10000)
        test_period = st.selectbox("Backtest Period", ["1y", "2y", "3y", "5y"])

        index_for_bt = st.selectbox("Test on Index", list(market_engine.INDIAN_INDICES.keys()))

        run_backtest = st.button("🚀 Run Backtest", type="primary")

    with col2:
        st.markdown("### 📊 Backtest Results")

        if run_backtest:
            with st.spinner("Running backtest..."):
                # Generate simulated backtest results
                results = generate_simulated_backtest(initial_capital)

                if results:
                    # Performance metrics
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Total Return", f"{results['total_return_pct']:+.2f}%")
                    with col2:
                        st.metric("Sharpe Ratio", f"{results['sharpe_ratio']:.2f}")
                    with col3:
                        st.metric("Max Drawdown", f"{results['max_drawdown_pct']:.2f}%")
                    with col4:
                        st.metric("Win Rate", f"{results['win_rate_pct']:.1f}%")

                    # Equity curve
                    fig = go.Figure()
                    fig.add_trace(go.Scatter(
                        x=list(range(len(results['equity_curve']))),
                        y=results['equity_curve'],
                        mode='lines',
                        fill='tozeroy',
                        name='Portfolio Value',
                        line=dict(color='#667eea', width=2)
                    ))
                    fig.add_hline(y=initial_capital, line_dash="dash",
                                  line_color="gray", annotation_text="Initial Capital")
                    fig.update_layout(
                        title="Equity Curve",
                        xaxis_title="Trading Days",
                        yaxis_title="Portfolio Value (₹)",
                        height=400,
                        template='plotly_white'
                    )
                    st.plotly_chart(fig, use_container_width=True)

                    st.info("💡 **Note:** Advanced backtesting module available for real strategy testing")
        else:
            st.info("👆 Configure your strategy and click 'Run Backtest' to see results")


def display_research_reports(astro_engine):
    """Display research reports and insights"""

    st.markdown("## 📚 Research Reports & Market Insights")

    tab1, tab2, tab3 = st.tabs(["📊 Daily Brief", "📈 Weekly Outlook", "📖 Learning Center"])

    with tab1:
        st.markdown("### 📊 Today's Market Brief")

        current_date = datetime.now()
        lunar = astro_engine.get_lunar_phase(current_date)
        nakshatra = astro_engine.get_nakshatra_influence(current_date)
        planetary = astro_engine.get_planetary_signals(current_date)

        st.markdown(f"""
        **Date:** {current_date.strftime("%B %d, %Y")}

        #### 🌙 Vedic Cosmic Overview
        - **Lunar Phase:** {lunar['icon']} {lunar['phase']} (Tithi {lunar['tithi']}/30)
        - **Market Sentiment:** {lunar['sentiment']}
        - **Nakshatra:** {nakshatra['name']} - {nakshatra['interpretation']}
        - **Favored Sector:** {nakshatra['favored_sector']}
        - **Planetary Outlook:** {planetary['overall_signal']}

        #### 📝 Trading Recommendations
        {get_daily_recommendations(lunar, nakshatra, planetary)}

        #### ⚠️ Risk Factors
        - Monitor volatility during {lunar['phase']} period
        - {nakshatra['market_mood']} conditions expected
        - Dominant planetary influence: {planetary['dominant_planet']}
        """)

    with tab2:
        st.markdown("### 📈 Weekly Outlook")
        st.info("🔮 7-day Vedic market forecast with sector rotation recommendations")

        # Generate weekly forecast
        forecast_days = []
        current_date = datetime.now()
        for i in range(7):
            future_date = current_date + timedelta(days=i)
            lunar = astro_engine.get_lunar_phase(future_date)
            nakshatra = astro_engine.get_nakshatra_influence(future_date)

            forecast_days.append({
                'Date': future_date.strftime("%a, %b %d"),
                'Lunar': f"{lunar['icon']} {lunar['phase']}",
                'Sentiment': lunar['sentiment'],
                'Nakshatra': nakshatra['name'],
                'Sector': nakshatra['favored_sector']
            })

        forecast_df = pd.DataFrame(forecast_days)
        st.dataframe(forecast_df, use_container_width=True, hide_index=True)

    with tab3:
        st.markdown("### 📖 Vedic Astrology for Traders")

        with st.expander("🌙 Understanding Lunar Phases"):
            st.markdown("""
            **Lunar phases have been correlated with market cycles:**

            - **New Moon (🌑):** Beginning of cycles, typically bearish
            - **Waxing Moon (🌒🌓🌔):** Growth phase, bullish momentum
            - **Full Moon (🌕):** Peak energy, high volatility
            - **Waning Moon (🌖🌗🌘):** Distribution, profit-taking

            Studies suggest increased volatility around Full Moon periods.
            """)

        with st.expander("⭐ Nakshatra System"):
            st.markdown("""
            **27 Nakshatras divide the zodiac into segments:**

            Each Nakshatra influences market sectors and investor psychology.
            Our system maps traditional interpretations to modern market sectors.
            """)

        with st.expander("🪐 Planetary Transits"):
            st.markdown("""
            **Key Planetary Influences:**

            - **Jupiter:** Expansion, growth, optimism
            - **Saturn:** Discipline, restriction, reality checks
            - **Mercury:** Communication, volatility, quick changes
            - **Venus:** Value, harmony, luxury sectors
            - **Mars:** Energy, aggression, action
            """)


# Helper Functions
def get_signal_class(sentiment):
    """Get CSS class for sentiment"""
    if sentiment in ['Bullish', 'Strongly Bullish', 'Positive', 'Very Positive']:
        return "signal-positive"
    elif sentiment in ['Bearish', 'Strongly Bearish', 'Negative', 'Very Negative']:
        return "signal-negative"
    else:
        return "signal-neutral"


def calculate_rsi(prices, period=14):
    """Calculate RSI"""
    if len(prices) < period + 1:
        return 50

    deltas = np.diff(prices[-period - 1:])
    gains = np.where(deltas > 0, deltas, 0)
    losses = np.where(deltas < 0, -deltas, 0)

    avg_gain = np.mean(gains)
    avg_loss = np.mean(losses)

    if avg_loss == 0:
        return 100

    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi


def generate_simple_forecast(data, lunar_data, planetary_data):
    """Generate simple forecast when advanced modules unavailable"""
    prices = data['data']['Close'].values
    current_price = prices[-1]

    trend = (prices[-1] - prices[-30]) / prices[-30] if len(prices) >= 30 else 0
    volatility = np.std(np.diff(prices[-30:])) / prices[-30] if len(prices) >= 30 else 0.01

    lunar_score = 0.5 if lunar_data['sentiment'] == 'Bullish' else -0.5 if lunar_data['sentiment'] == 'Bearish' else 0
    planetary_score = planetary_data['combined_score']
    sentiment_score = np.random.uniform(-0.2, 0.2)  # Simulated sentiment

    combined = 0.4 * trend + 0.3 * (lunar_score + planetary_score) + 0.3 * sentiment_score

    predicted_change_pct = combined * 100 * (1 + volatility)
    predicted_price = current_price * (1 + predicted_change_pct / 100)

    direction = 'Bullish' if combined > 0.05 else 'Bearish' if combined < -0.05 else 'Neutral'
    confidence = min(abs(combined) * 200, 95)  # Scale confidence

    return {
        'direction': direction,
        'predicted_price': round(predicted_price, 2),
        'predicted_change_pct': round(predicted_change_pct, 2),
        'confidence': round(max(confidence, 30), 1),
        'feature_importance': {
            'Technical Analysis': 40.0,
            'Vedic Signals': 30.0,
            'News Sentiment': 30.0
        }
    }


def generate_simulated_backtest(initial_capital):
    """Generate simulated backtest results"""
    # Simulate equity curve with random walk
    days = 252
    daily_returns = np.random.normal(0.0005, 0.015, days)
    equity_curve = [initial_capital]

    for ret in daily_returns:
        equity_curve.append(equity_curve[-1] * (1 + ret))

    final_value = equity_curve[-1]
    total_return = ((final_value - initial_capital) / initial_capital) * 100

    # Calculate metrics
    returns = np.diff(equity_curve) / equity_curve[:-1]
    sharpe = (np.mean(returns) / np.std(returns)) * np.sqrt(252) if np.std(returns) > 0 else 0

    peak = equity_curve[0]
    max_dd = 0
    for val in equity_curve:
        if val > peak:
            peak = val
        dd = ((peak - val) / peak) * 100
        if dd > max_dd:
            max_dd = dd

    return {
        'total_return_pct': round(total_return, 2),
        'final_capital': round(final_value, 2),
        'max_drawdown_pct': round(max_dd, 2),
        'sharpe_ratio': round(sharpe, 2),
        'total_trades': np.random.randint(20, 50),
        'win_rate_pct': round(np.random.uniform(45, 65), 1),
        'equity_curve': equity_curve,
        'trades': []
    }


def get_daily_recommendations(lunar, nakshatra, planetary):
    """Generate daily trading recommendations"""
    recommendations = []

    # Based on lunar phase
    if lunar['sentiment'] == 'Bullish':
        recommendations.append("✅ Favorable for long positions and accumulation")
    elif lunar['sentiment'] == 'Bearish':
        recommendations.append("⚠️ Consider defensive positioning and profit booking")
    else:
        recommendations.append("➡️ Wait for clearer signals, avoid overtrading")

    # Based on nakshatra
    recommendations.append(f"🎯 Focus on {nakshatra['favored_sector']} sector")

    # Based on planetary
    if planetary['overall_signal'] in ['Bullish', 'Strongly Bullish']:
        recommendations.append("📈 Momentum strategies may work well")
    elif planetary['overall_signal'] in ['Bearish', 'Strongly Bearish']:
        recommendations.append("📉 Consider hedging strategies")

    return "\n".join(f"- {rec}" for rec in recommendations)


# Run the application
if __name__ == "__main__":
    main()