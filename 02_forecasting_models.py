import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import root_mean_squared_error, mean_absolute_error, mean_absolute_percentage_error
from pmdarima import auto_arima
from prophet import Prophet
try:
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    TF_AVAILABLE = True
except ImportError as e:
    print(f"TensorFlow not available: {e}. Skipping LSTM model.")
    TF_AVAILABLE = False
from sklearn.preprocessing import MinMaxScaler
import warnings

warnings.filterwarnings('ignore')

def directional_accuracy(actual, predicted):
    actual_dir = np.sign(np.diff(actual))
    pred_dir = np.sign(np.diff(predicted))
    return np.mean(actual_dir == pred_dir) * 100

def create_lstm_dataset(data, window=60):
    X, Y = [], []
    for i in range(len(data) - window):
        X.append(data[i:(i + window), 0])
        Y.append(data[i + window, 0])
    return np.array(X), np.array(Y)

def main():
    print("Phase 2: Professional Forecasting (ARIMA, Prophet, LSTM)")
    os.makedirs('results', exist_ok=True)
    
    stocks = ['SUNPHARMA.NS', 'TATACOMM.NS', 'TCS.NS', 'ICICIBANK.NS', 'INFY.NS', 'ITC.NS', 'HDFCBANK.NS']
    
    future_forecasts = pd.DataFrame()
    metrics_list = []
    
    for ticker in stocks:
        print(f"\nTraining models for {ticker}...")
        try:
            train_df = pd.read_csv(f"data/{ticker}_train.csv", index_col='Date', parse_dates=True)
            test_df = pd.read_csv(f"data/{ticker}_test.csv", index_col='Date', parse_dates=True)
            full_df = pd.read_csv(f"data/{ticker}_full.csv", index_col='Date', parse_dates=True)
            
            if train_df.empty or test_df.empty:
                print(f"Skipping {ticker} due to missing data.")
                continue
            
            # --- 1. ARIMA ---
            print("Training ARIMA...")
            arima_model = auto_arima(train_df['Close'], seasonal=False, trace=False, error_action='ignore', suppress_warnings=True)
            arima_pred = arima_model.predict(n_periods=len(test_df))
            arima_pred.index = test_df.index
            
            # ARIMA Future 5 days
            arima_future_model = auto_arima(full_df['Close'], seasonal=False, trace=False, error_action='ignore', suppress_warnings=True)
            arima_future = arima_future_model.predict(n_periods=5)
            
            # --- 2. Prophet ---
            prophet_pred = np.zeros(len(test_df))
            prophet_future = np.zeros(5)
            PROPHET_AVAILABLE = True
            try:
                print("Training Prophet...")
                prophet_train = train_df.reset_index()[['Date', 'Close']].rename(columns={'Date': 'ds', 'Close': 'y'})
                # Remove timezone for prophet
                prophet_train['ds'] = prophet_train['ds'].dt.tz_localize(None)
            
                prophet_model = Prophet()
                prophet_model.add_country_holidays(country_name='IN')
                prophet_model.fit(prophet_train)
                
                future_dates = prophet_model.make_future_dataframe(periods=len(test_df))
                prophet_forecast = prophet_model.predict(future_dates)
                prophet_pred = prophet_forecast['yhat'][-len(test_df):].values
                
                # Prophet Future 5 days
                prophet_full = full_df.reset_index()[['Date', 'Close']].rename(columns={'Date': 'ds', 'Close': 'y'})
                prophet_full['ds'] = prophet_full['ds'].dt.tz_localize(None)
                prophet_future_model = Prophet()
                prophet_future_model.add_country_holidays(country_name='IN')
                prophet_future_model.fit(prophet_full)
                future_dates_5 = prophet_future_model.make_future_dataframe(periods=5)
                prophet_future_forecast = prophet_future_model.predict(future_dates_5)
                prophet_future = prophet_future_forecast['yhat'][-5:].values
            except Exception as e:
                print(f"Prophet failed: {e}. Skipping Prophet model.")
                PROPHET_AVAILABLE = False
            
            # --- 3. Simple LSTM ---
            lstm_pred = np.zeros(len(test_df))
            lstm_future = np.zeros(5)
            if TF_AVAILABLE:
                print("Training LSTM...")
                scaler = MinMaxScaler(feature_range=(0,1))
                scaled_train = scaler.fit_transform(train_df[['Close']])
                
                X_train, y_train = create_lstm_dataset(scaled_train, window=60)
                X_train = np.reshape(X_train, (X_train.shape[0], X_train.shape[1], 1))
                
                model = Sequential()
                model.add(LSTM(units=50, return_sequences=True, input_shape=(X_train.shape[1], 1)))
                model.add(Dropout(0.2))
                model.add(LSTM(units=50, return_sequences=False))
                model.add(Dropout(0.2))
                model.add(Dense(units=1))
                
                model.compile(optimizer='adam', loss='mean_squared_error')
                model.fit(X_train, y_train, epochs=20, batch_size=32, verbose=0)
                
                # LSTM Test Prediction
                inputs = full_df['Close'][len(full_df) - len(test_df) - 60:].values.reshape(-1,1)
                inputs = scaler.transform(inputs)
                X_test = []
                for i in range(60, len(inputs)):
                    X_test.append(inputs[i-60:i, 0])
                X_test = np.array(X_test)
                X_test = np.reshape(X_test, (X_test.shape[0], X_test.shape[1], 1))
                lstm_pred = model.predict(X_test)
                lstm_pred = scaler.inverse_transform(lstm_pred).flatten()
                
                # LSTM Future 5 days prediction
                last_60 = scaled_train[-60:]
                lstm_future_list = []
                curr_input = last_60.reshape((1, 60, 1))
                for _ in range(5):
                    pred = model.predict(curr_input)[0]
                    lstm_future_list.append(pred)
                    curr_input = np.append(curr_input[:, 1:, :], [[pred]], axis=1)
                lstm_future = scaler.inverse_transform(lstm_future_list).flatten()
            
            # Ensemble 5 days for the final output (Averaging)
            available_futures = [arima_future.values]
            if PROPHET_AVAILABLE:
                available_futures.append(prophet_future)
            if TF_AVAILABLE:
                available_futures.append(lstm_future)
                
            final_5_days = np.mean(available_futures, axis=0)
            future_forecasts[ticker] = final_5_days
            
            # --- 4. Evaluation ---
            actual = test_df['Close'].values
            
            models_to_eval = ['ARIMA']
            preds_to_eval = [arima_pred]
            if PROPHET_AVAILABLE:
                models_to_eval.append('Prophet')
                preds_to_eval.append(prophet_pred)
            if TF_AVAILABLE:
                models_to_eval.append('LSTM')
                preds_to_eval.append(lstm_pred)

            for m_name, pred in zip(models_to_eval, preds_to_eval):
                rmse = root_mean_squared_error(actual, pred)
                mae = mean_absolute_error(actual, pred)
                mape = mean_absolute_percentage_error(actual, pred)
                da = directional_accuracy(actual, pred)
                metrics_list.append({
                    'Ticker': ticker,
                    'Model': m_name,
                    'RMSE': rmse,
                    'MAE': mae,
                    'MAPE': mape,
                    'Directional_Accuracy': da
                })
                
            # --- 5. Visualization ---
            plt.figure(figsize=(14,7))
            plt.plot(test_df.index, actual, label='Actual Price', color='black')
            plt.plot(test_df.index, arima_pred, label='ARIMA Predicted')
            if PROPHET_AVAILABLE:
                plt.plot(test_df.index, prophet_pred, label='Prophet Predicted')
            if TF_AVAILABLE:
                plt.plot(test_df.index, lstm_pred, label='LSTM Predicted')
            plt.title(f'{ticker} - Actual vs Predicted (Test Period)')
            plt.xlabel('Date')
            plt.ylabel('Price')
            plt.legend()
            plt.grid(True)
            plt.savefig(f'results/{ticker}_actual_vs_predicted.png')
            plt.close()
            
            print(f"Successfully forecasted {ticker}")
            
        except Exception as e:
            print(f"Error forecasting {ticker}: {e}")
            
    metrics_df = pd.DataFrame(metrics_list)
    metrics_df.to_csv("results/evaluation_metrics.csv", index=False)
    future_forecasts.to_csv("results/future_5day_forecasts.csv", index=False)
    
    print("\nPhase 2 Complete. Metrics and forecasts saved to 'results/' directory.")

if __name__ == "__main__":
    main()
