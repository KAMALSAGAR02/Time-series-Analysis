import os
import yfinance as yf
import pandas as pd
import numpy as np
from statsmodels.tsa.stattools import adfuller
from sklearn.preprocessing import MinMaxScaler
import warnings

warnings.filterwarnings('ignore')

def main():
    print("Phase 1: Robust Data Acquisition & Preprocessing")
    
    # 1. Data Retrieval
    stocks = ['SUNPHARMA.NS', 'TATACOMM.NS', 'TCS.NS', 'ICICIBANK.NS', 'INFY.NS', 'ITC.NS', 'HDFCBANK.NS']
    start_date = "2021-01-01"
    end_date = "2026-05-14"
    
    os.makedirs('data', exist_ok=True)
    
    for ticker in stocks:
        print(f"\nProcessing {ticker}...")
        
        try:
            # Validation & Exception Handling
            data = yf.download(ticker, start=start_date, end=end_date)
            
            if data.empty:
                raise ValueError(f"Empty DataFrame returned for {ticker}")
            
            # Use only Close price
            df = data[['Close']].copy()
            
            # If multi-index column from yfinance, flatten it
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = ['Close']
                
            df.dropna(inplace=True)
            
            # 2. Technical Indicators
            df['MA_20'] = df['Close'].rolling(window=20).mean()
            df['MA_50'] = df['Close'].rolling(window=50).mean()
            df['Log_Return'] = np.log(df['Close'] / df['Close'].shift(1))
            
            df.dropna(inplace=True)
            
            # 4. Stationarity
            print(f"Performing ADF Test for {ticker}...")
            result = adfuller(df['Close'])
            print(f"ADF Statistic: {result[0]:.4f}")
            print(f"p-value: {result[1]:.4f}")
            if result[1] <= 0.05:
                print("Conclusion: Series is Stationary")
            else:
                print("Conclusion: Series is Non-Stationary")
                
            # 5. Preprocessing & Split
            # Pre-Jan 2026 is train, Jan-May 2026 is test
            split_date = "2026-01-01"
            train = df[df.index < split_date].copy()
            test = df[df.index >= split_date].copy()
            
            if train.empty or test.empty:
                print(f"Warning: Train or Test split is empty for {ticker}. Check the available date range.")
            
            # MinMaxScaler Pipeline for LSTM
            scaler = MinMaxScaler(feature_range=(0, 1))
            train['Close_Scaled'] = scaler.fit_transform(train[['Close']])
            if not test.empty:
                test['Close_Scaled'] = scaler.transform(test[['Close']])
                
            # Save files
            train.to_csv(f'data/{ticker}_train.csv')
            test.to_csv(f'data/{ticker}_test.csv')
            df.to_csv(f'data/{ticker}_full.csv')
            
            print(f"Successfully processed and saved {ticker}")
            
        except Exception as e:
            print(f"Error processing {ticker}: {e}")

if __name__ == "__main__":
    main()
