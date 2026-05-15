import os
import pandas as pd
import numpy as np
from statsmodels.tsa.seasonal import seasonal_decompose

def main():
    print("Task 4: Volatility and Trend Analysis")
    tickers = ['SUNPHARMA.NS', 'TATACOMM.NS', 'TCS.NS', 'ICICIBANK.NS', 'INFY.NS', 'ITC.NS', 'HDFCBANK.NS']
    
    os.makedirs("results", exist_ok=True)
    
    volatility_data = []
    
    for ticker in tickers:
        print(f"\nAnalyzing {ticker}...")
        try:
            df = pd.read_csv(f"data/{ticker}_full.csv", index_col='Date', parse_dates=True)
        except Exception as e:
            print(f"Error loading {ticker}: {e}")
            continue
            
        close = df['Close']
        
        # 1. Log Returns & Volatility
        # Compute log returns
        df['Log_Returns'] = np.log(close / close.shift(1))
        
        # Rolling standard deviation (21 trading days ~ 1 month)
        df['Rolling_Vol_21d'] = df['Log_Returns'].rolling(window=21).std() * np.sqrt(252)
        
        recent_volatility = df['Rolling_Vol_21d'].iloc[-1]
        
        # 2. Trend and Pattern Analysis using Seasonal Decomposition
        # Using period=21 for monthly seasonality in daily trading data
        decomposition = seasonal_decompose(close.dropna(), model='multiplicative', period=21)
        
        # Evaluate trend direction (compare last 30 days)
        trend = decomposition.trend.dropna()
        trend_change = (trend.iloc[-1] - trend.iloc[-21]) / trend.iloc[-21]
        
        if trend_change > 0.02:
            trend_status = "Upward"
        elif trend_change < -0.02:
            trend_status = "Downward"
        else:
            trend_status = "Sideways"
            
        print(f"Recent Annualized Volatility: {recent_volatility:.2%}")
        print(f"Current Trend: {trend_status} (Change over last month: {trend_change:.2%})")
        
        volatility_data.append({
            'Ticker': ticker,
            'Volatility_Index': recent_volatility,
            'Trend_Status': trend_status,
            'Trend_Strength': trend_change
        })
        
    vol_df = pd.DataFrame(volatility_data)
    vol_df.to_csv("results/volatility_trend_analysis.csv", index=False)
    print("\nTask 4 completed. Results saved to 'results/volatility_trend_analysis.csv'")

if __name__ == "__main__":
    main()
