import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go

# 1. Page Configuration
st.set_page_config(layout="wide", page_title="Alpha Seeker 📈")

st.title("⚡ Alpha Seeker: Fundamental Analyzer")
st.write("Compare the true 'health' of two companies.")

# 2. Sidebar Inputs
with st.sidebar:
    st.header("Pick Your Fighters")
    ticker1 = st.text_input("Stock 1", "NVDA").upper()
    ticker2 = st.text_input("Stock 2", "AMD").upper()
    
    if st.button("Run Analysis"):
        st.session_state.run = True

# 3. The Logic (Only run if button is clicked)
if 'run' in st.session_state:
    
    # A. Fetch Data via API
    try:
        stock1 = yf.Ticker(ticker1)
        stock2 = yf.Ticker(ticker2)
        
        # Get the "Info" dictionary (The Gold Mine)
        info1 = stock1.info
        info2 = stock2.info
        
        # B. Extract the Golden Metrics
        # We use .get() so it doesn't crash if data is missing
        metrics = {
            'Metric': ['Price', 'P/E Ratio', 'Profit Margin', 'Debt/Equity'],
            ticker1: [
                info1.get('currentPrice', 0),
                info1.get('trailingPE', 0),
                info1.get('profitMargins', 0) * 100, # Convert to %
                info1.get('debtToEquity', 0)
            ],
            ticker2: [
                info2.get('currentPrice', 0),
                info2.get('trailingPE', 0),
                info2.get('profitMargins', 0) * 100,
                info2.get('debtToEquity', 0)
            ]
        }
        
        # Create a DataFrame for the table
        df = pd.DataFrame(metrics)
        
        # C. Display Metrics Side-by-Side
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader(f"{ticker1}: {info1.get('shortName')}")
            st.metric("Price", f"${metrics[ticker1][0]}")
            st.metric("Profit Margin", f"{metrics[ticker1][2]:.2f}%")
        
        with col2:
            st.subheader(f"{ticker2}: {info2.get('shortName')}")
            st.metric("Price", f"${metrics[ticker2][0]}")
            st.metric("Profit Margin", f"{metrics[ticker2][2]:.2f}%")
            
        # D. Visual Showdown (Bar Chart)
        st.divider()
        st.subheader("⚔️ Head-to-Head Comparison")
        
        # Let user choose which metric to plot
        target_metric = st.selectbox("Choose Metric to Visualize", ['P/E Ratio', 'Profit Margin', 'Debt/Equity'])
        
        # Filter the data for the chart
        row = df[df['Metric'] == target_metric]
        val1 = row[ticker1].values[0]
        val2 = row[ticker2].values[0]
        
        # Build the Chart
        fig = go.Figure(data=[
            go.Bar(name=ticker1, x=[ticker1], y=[val1], marker_color='#00ff00'),
            go.Bar(name=ticker2, x=[ticker2], y=[val2], marker_color='#ff0000')
        ])
        
        fig.update_layout(title=f"Comparing {target_metric}", height=400)
        st.plotly_chart(fig, use_container_width=True)

        # E. Price Momentum Section
        st.divider()
        st.subheader("📈 Price Momentum (Last 1 Year)")

        # 1. Fetch historical data for both stocks
        # period="1y" gets the last year.
        hist1 = stock1.history(period="1y")['Close']
        hist2 = stock2.history(period="1y")['Close']

        # 2. Normalize the data (Calculate % Return)
        # Formula: (Current Price / Starting Price) - 1
        norm1 = (hist1 / hist1.iloc[0]) - 1
        norm2 = (hist2 / hist2.iloc[0]) - 1

        # 3. Combine into a single DataFrame
        chart_data = pd.DataFrame({
            ticker1: norm1,
            ticker2: norm2
        })

        # 4. Plot the Line Chart
        st.line_chart(chart_data)

        st.caption("Values are normalized to percentage return (0.0 = 0% change).")

        # F. The "Alpha" Insight
        st.info(f"💡 Speedrunner Insight: A Lower 'P/E Ratio' usually means the stock is cheaper. A Higher 'Profit Margin' means the company keeps more money.")

    except Exception as e:
        st.error(f"Error finding stocks. Are the tickers correct? (Error: {e})")