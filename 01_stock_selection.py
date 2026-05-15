import yfinance as yf
import pandas as pd
import numpy as np

def main():
    print("Task 1: Stock Universe Selection")
    # Define stock universe across diverse sectors
    tickers = {
        'Banking': ['HDFCBANK.NS', 'ICICIBANK.NS'],
        'IT': ['TCS.NS', 'INFY.NS'],
        'Pharma': ['SUNPHARMA.NS'],
        'FMCG': ['ITC.NS'],
        'Auto': ['TATAMOTORS.NS']
    }
    
    flat_tickers = [ticker for sector_tickers in tickers.values() for ticker in sector_tickers]
    
    print(f"Fetching data for {len(flat_tickers)} stocks...")
    # Fetch 1 year of data for initial selection analysis
    data = yf.download(flat_tickers, start="2024-12-01", end="2025-12-31")['Close']
    
    if len(flat_tickers) == 1:
        data = pd.DataFrame(data, columns=flat_tickers)
        
    print("\nCalculating metrics for justification...")
    metrics = []
    for ticker in flat_tickers:
        prices = data[ticker].dropna()
        if len(prices) == 0:
            print(f"Warning: No data for {ticker}")
            continue
            
        returns = prices.pct_change().dropna()
        
        # Volatility: Rolling standard deviation (approximated by overall std here for selection)
        volatility = returns.std() * np.sqrt(252) * 100 # Annualized volatility in %
        
        # Momentum: Total return over the period
        momentum = (prices.iloc[-1] / prices.iloc[0] - 1) * 100 # Percentage return
        
        # Find sector
        sector = [s for s, t in tickers.items() if ticker in t][0]
        
        metrics.append({
            'Ticker': ticker,
            'Sector': sector,
            'Annualized Volatility (%)': round(volatility, 2),
            'Period Return (%)': round(momentum, 2)
        })
        
    metrics_df = pd.DataFrame(metrics)
    print("\nStock Universe Metrics:")
    print(metrics_df)
    
    # Save the justification to a markdown file
    with open("task1_stock_selection_report.md", "w") as f:
        f.write("# Task 1: Stock Universe Selection\n\n")
        f.write("## Selected Stocks\n")
        f.write("To ensure a well-diversified portfolio, we selected stocks across 5 major sectors of the Indian economy:\n\n")
        f.write(metrics_df.to_markdown(index=False))
        f.write("\n\n## Justification\n")
        f.write("1. **Sector Diversification**: By selecting from Banking, IT, Pharma, FMCG, and Auto, we minimize unsystematic risk and avoid overexposure to any single macroeconomic factor.\n")
        f.write("2. **Volatility Profile**: As seen from the annualized volatility metrics, we have a mix of high-volatility (e.g., Auto, potentially Pharma/IT) and stable (FMCG) stocks. This allows us to balance the portfolio using Volatility-Aware Sizing later.\n")
        f.write("3. **Momentum & Trend**: The period return indicates the general momentum of each stock over the last year. Stocks with strong positive returns can be leveraged in a momentum-based allocation strategy.\n")
    
    print("\nReport generated: task1_stock_selection_report.md")

if __name__ == "__main__":
    main()
