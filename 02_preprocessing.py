import os
import yfinance as yf
import pandas as pd
from statsmodels.tsa.stattools import adfuller

def test_stationarity(timeseries):
    # Perform Dickey-Fuller test
    result = adfuller(timeseries, autolag='AIC')
    p_value = result[1]
    return p_value

def main():
    print("Task 2: Data Preprocessing")
    
    tickers = ['HDFCBANK.NS', 'ICICIBANK.NS', 'TCS.NS', 'INFY.NS', 'SUNPHARMA.NS', 'ITC.NS', 'TATAMOTORS.NS']
    
    print("Downloading data...")
    # Fetch from Jan 1, 2021 to Dec 31, 2025
    data = yf.download(tickers, start="2021-01-01", end="2025-12-31")['Close']
    
    # Handle single ticker edge case gracefully though we have 7
    if len(tickers) == 1:
        data = pd.DataFrame(data, columns=tickers)
        
    print("Handling missing values (Forward Fill)...")
    data.fillna(method='ffill', inplace=True)
    # Backward fill for any initial NaNs
    data.fillna(method='bfill', inplace=True)
    
    # Create directory for processed data
    os.makedirs("data", exist_ok=True)
    
    for ticker in tickers:
        print(f"\nProcessing {ticker}...")
        df = data[[ticker]].copy()
        df.columns = ['Close']
        
        # Check if empty
        if df['Close'].dropna().empty:
            print(f"Warning: No data for {ticker}, skipping...")
            continue
            
        # Test stationarity
        p_val = test_stationarity(df['Close'].dropna())
        print(f"ADF p-value: {p_val:.4f}")
        
        if p_val > 0.05:
            print("Series is non-stationary. Applying differencing...")
            df['Close_Diff'] = df['Close'].diff()
        else:
            print("Series is stationary.")
            df['Close_Diff'] = df['Close']
            
        # Drop the NaN from differencing
        df.dropna(inplace=True)
        
        # Split Data
        # Train: Before July 2025
        # Test: July 2025 - Dec 2025
        split_date = pd.to_datetime('2025-07-01')
        train = df[df.index < split_date]
        test = df[(df.index >= split_date) & (df.index <= pd.to_datetime('2025-12-31'))]
        
        print(f"Train samples: {len(train)}, Test samples: {len(test)}")
        
        train.to_csv(f"data/{ticker}_train.csv")
        test.to_csv(f"data/{ticker}_test.csv")
        df.to_csv(f"data/{ticker}_full.csv")

    print("\nData preprocessing complete. Saved to 'data' directory.")

if __name__ == "__main__":
    main()
