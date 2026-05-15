import os
import pandas as pd
import numpy as np
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import warnings

warnings.filterwarnings('ignore')

def calculate_metrics(y_true, y_pred):
    # Align indices
    min_len = min(len(y_true), len(y_pred))
    y_true = y_true[-min_len:]
    y_pred = y_pred[-min_len:]
    
    rmse = np.sqrt(mean_squared_error(y_true, y_pred))
    mape = mean_absolute_percentage_error(y_true, y_pred)
    
    # Directional Accuracy
    actual_dir = np.sign(np.diff(y_true))
    pred_dir = np.sign(np.diff(y_pred))
    dir_acc = np.mean(actual_dir == pred_dir) * 100
    
    return rmse, mape * 100, dir_acc

def main():
    print("Task 3: Time Series Forecasting")
    tickers = ['HDFCBANK.NS', 'ICICIBANK.NS', 'TCS.NS', 'INFY.NS', 'SUNPHARMA.NS', 'ITC.NS', 'TATAMOTORS.NS']
    
    os.makedirs("results", exist_ok=True)
    
    all_metrics = []
    forecasts_5day = {}
    
    for ticker in tickers:
        print(f"\n--- Forecasting for {ticker} ---")
        try:
            train = pd.read_csv(f"data/{ticker}_train.csv", index_col='Date', parse_dates=True)
            test = pd.read_csv(f"data/{ticker}_test.csv", index_col='Date', parse_dates=True)
            full = pd.read_csv(f"data/{ticker}_full.csv", index_col='Date', parse_dates=True)
        except Exception as e:
            print(f"Error loading data for {ticker}: {e}")
            continue
            
        train_close = train['Close']
        test_close = test['Close']
        full_close = full['Close']
        
        # 1. ARIMA Model
        print("Training ARIMA...")
        arima_model = ARIMA(train_close, order=(5, 1, 0))
        arima_fit = arima_model.fit()
        arima_preds = arima_fit.forecast(steps=len(test_close))
        
        # 2. Exponential Smoothing (Holt-Winters)
        print("Training Exponential Smoothing...")
        hw_model = ExponentialSmoothing(train_close, trend='add', seasonal=None, initialization_method="estimated")
        hw_fit = hw_model.fit()
        hw_preds = hw_fit.forecast(steps=len(test_close))
        
        # Evaluate Models
        arima_rmse, arima_mape, arima_dir_acc = calculate_metrics(test_close.values, arima_preds.values)
        hw_rmse, hw_mape, hw_dir_acc = calculate_metrics(test_close.values, hw_preds.values)
        
        print(f"ARIMA -> RMSE: {arima_rmse:.2f}, MAPE: {arima_mape:.2f}%, DirAcc: {arima_dir_acc:.2f}%")
        print(f"Holt-Winters -> RMSE: {hw_rmse:.2f}, MAPE: {hw_mape:.2f}%, DirAcc: {hw_dir_acc:.2f}%")
        
        all_metrics.append({
            'Ticker': ticker,
            'ARIMA_RMSE': arima_rmse, 'ARIMA_MAPE': arima_mape, 'ARIMA_DirAcc': arima_dir_acc,
            'HW_RMSE': hw_rmse, 'HW_MAPE': hw_mape, 'HW_DirAcc': hw_dir_acc
        })
        
        # Make future 5-day forecast using Holt-Winters
        final_model = ExponentialSmoothing(full_close, trend='add', seasonal=None, initialization_method="estimated")
        final_fit = final_model.fit()
        future_5 = final_fit.forecast(steps=5)
        
        forecasts_5day[ticker] = future_5.values

    # Save metrics
    metrics_df = pd.DataFrame(all_metrics)
    metrics_df.to_csv("results/model_metrics.csv", index=False)
    
    # Save forecasts
    # forecast_df columns are tickers, values are 5 day predictions
    forecast_df = pd.DataFrame(forecasts_5day)
    forecast_df.to_csv("results/future_5day_forecasts.csv", index=False)
    
    print("\nTask 3 completed. Results saved in 'results' folder.")

if __name__ == "__main__":
    main()
