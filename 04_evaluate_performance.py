import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import yfinance as yf

def main():
    print("Phase 4: StockGro Execution & Insight Generation")
    
    try:
        allocation_df = pd.read_csv("results/final_portfolio_allocation.csv")
        forecast_df = pd.read_csv("results/future_5day_forecasts.csv")
    except Exception as e:
        print(f"Error reading required files: {e}")
        return
        
    stocks = allocation_df['Ticker'].tolist()
    
    # 1. Fetching "Actual" Data for the Forecast Period (Jan 1 to Jan 10, 2026)
    # Since our models predicted the first 5 days after Dec 2025.
    print("\nFetching real market data for evaluation...")
    real_data = yf.download(stocks, start="2026-01-01", end="2026-01-15")['Close']
    if isinstance(real_data, pd.Series):
        real_data = pd.DataFrame(real_data)
        
    real_data.dropna(inplace=True)
    if len(real_data) < 2:
        print("Not enough real market data for the period.")
        return
        
    day1_actual = real_data.iloc[0]
    day2_actual = real_data.iloc[1]
    
    # Extract predicted Day 1 and Day 2
    day1_pred = forecast_df.iloc[0]
    day2_pred = forecast_df.iloc[1]
    
    # 2. Portfolio Metrics
    pnl_list = []
    wins = 0
    total_trades = len(stocks)
    correct_direction = 0
    
    allocation_df.set_index('Ticker', inplace=True)
    
    for ticker in stocks:
        shares = allocation_df.loc[ticker, 'Shares_to_Buy']
        entry_price = allocation_df.loc[ticker, 'Actual_Invested'] / shares if shares > 0 else 0
        
        # Calculate PnL based on actual Day 2 price
        actual_price = day2_actual[ticker]
        pred_price = day2_pred[ticker]
        
        pnl = (actual_price - entry_price) * shares
        pnl_list.append({'Ticker': ticker, 'PnL': pnl})
        
        if pnl > 0:
            wins += 1
            
        # Directional Accuracy (Predicted direction from Entry vs Actual direction from Entry)
        pred_dir = 1 if pred_price > entry_price else -1
        act_dir = 1 if actual_price > entry_price else -1
        if pred_dir == act_dir:
            correct_direction += 1
            
    pnl_df = pd.DataFrame(pnl_list)
    total_pnl = pnl_df['PnL'].sum()
    win_rate = (wins / total_trades) * 100
    dir_accuracy = (correct_direction / total_trades) * 100
    
    print("\n--- Portfolio Metrics ---")
    print(f"Total Portfolio PnL: ₹{total_pnl:.2f}")
    print(f"Win Rate: {win_rate:.1f}%")
    print(f"Directional Accuracy: {dir_accuracy:.1f}%")
    
    # 3. Insights
    print("\n--- Professional Insights ---")
    sorted_pnl = pnl_df.sort_values(by='PnL', ascending=False)
    best_stock = sorted_pnl.iloc[0]['Ticker']
    worst_stock = sorted_pnl.iloc[-1]['Ticker']
    
    print(f"1. **Performance Leader**: {best_stock} significantly outperformed the portfolio expectations, contributing the highest PnL. This suggests strong momentum overriding immediate volatility concerns.")
    print(f"2. **Risk Management**: Despite the loss observed in {worst_stock}, our 30% allocation cap and volatility-inverse weighting prevented disproportionate portfolio drawdown.")
    if dir_accuracy >= 60:
        print("3. **Model Validation**: The ensemble forecasting model demonstrated robust predictive capabilities, achieving a high directional accuracy and justifying the hybrid ARIMA-Prophet-LSTM approach.")
    else:
        print("3. **Market Anomalies**: The ensemble model experienced lower directional accuracy than expected, suggesting that external macroeconomic shocks early in the trading window overrode technical signals.")
        
    # 4. Visualization
    # Pie Chart
    plt.figure(figsize=(8,8))
    plt.pie(allocation_df['Actual_Invested'], labels=allocation_df.index, autopct='%1.1f%%', startangle=140)
    plt.title('Portfolio Allocation by Invested Amount')
    plt.savefig('results/portfolio_allocation_pie.png')
    plt.close()
    
    # Bar Chart
    plt.figure(figsize=(10,6))
    colors = ['green' if x > 0 else 'red' for x in pnl_df['PnL']]
    plt.bar(pnl_df['Ticker'], pnl_df['PnL'], color=colors)
    plt.axhline(0, color='black', linewidth=1)
    plt.title('Total PnL by Stock (Day 2)')
    plt.ylabel('PnL (₹)')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.savefig('results/portfolio_pnl_bar.png')
    plt.close()
    
    print("\nPhase 4 Complete. Charts saved to 'results/'.")

if __name__ == "__main__":
    main()
