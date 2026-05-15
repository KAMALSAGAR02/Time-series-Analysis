import pandas as pd
import numpy as np
import os

def main():
    print("Task 7 & 8: Virtual Trading Performance Tracking")
    print("This script compares your model predictions against actual market outcomes on StockGro.")
    
    if not os.path.exists("results/final_portfolio_allocation.csv"):
        print("Error: Could not find 'results/final_portfolio_allocation.csv'. Run Task 5 first.")
        return
        
    alloc_df = pd.read_csv("results/final_portfolio_allocation.csv")
    forecasts = pd.read_csv("results/future_5day_forecasts.csv")
    
    # We will assume Day 1 is the first day of our forecast, Day 2 is the second day.
    # We ask the user to input the ACTUAL Day 1 closing prices and ACTUAL Day 2 closing prices they observed on StockGro.
    
    actual_data = []
    
    print("\nPlease enter the actual closing prices from StockGro for your chosen execution window.")
    
    for _, row in alloc_df.iterrows():
        ticker = row['Ticker']
        shares = row['Shares_to_Buy']
        predicted_day1 = forecasts[ticker].iloc[0]
        predicted_day2 = forecasts[ticker].iloc[1]
        
        try:
            actual_day1 = float(input(f"Enter Actual Day 1 Close Price for {ticker} (Predicted: {predicted_day1:.2f}): "))
            actual_day2 = float(input(f"Enter Actual Day 2 Close Price for {ticker} (Predicted: {predicted_day2:.2f}): "))
        except ValueError:
            print("Invalid input. Using predicted values as actuals for demonstration.")
            actual_day1 = predicted_day1
            actual_day2 = predicted_day2
            
        # Error metrics
        day1_error = abs((actual_day1 - predicted_day1) / actual_day1) * 100
        day2_error = abs((actual_day2 - predicted_day2) / actual_day2) * 100
        
        # Directional Accuracy (Did it go up or down as predicted?)
        pred_dir = np.sign(predicted_day2 - predicted_day1)
        actual_dir = np.sign(actual_day2 - actual_day1)
        dir_correct = pred_dir == actual_dir
        
        # Portfolio Contribution
        stock_return = (actual_day2 - actual_day1) / actual_day1
        pnl = shares * (actual_day2 - actual_day1)
        
        actual_data.append({
            'Ticker': ticker,
            'Shares': shares,
            'Pred_Day1': predicted_day1,
            'Actual_Day1': actual_day1,
            'Pred_Day2': predicted_day2,
            'Actual_Day2': actual_day2,
            'MAPE_Day2 (%)': day2_error,
            'Direction_Correct': dir_correct,
            'Stock_Return (%)': stock_return * 100,
            'PnL (INR)': pnl
        })
        
    perf_df = pd.DataFrame(actual_data)
    
    print("\n--- Performance Tracking Results ---")
    print(perf_df[['Ticker', 'Actual_Day1', 'Actual_Day2', 'MAPE_Day2 (%)', 'Direction_Correct', 'PnL (INR)']])
    
    total_invested = sum(perf_df['Shares'] * perf_df['Actual_Day1'])
    total_pnl = perf_df['PnL (INR)'].sum()
    portfolio_return = (total_pnl / total_invested) * 100 if total_invested > 0 else 0
    
    print(f"\nTotal Initial Investment (Day 1 Value): INR {total_invested:.2f}")
    print(f"Total Portfolio PnL: INR {total_pnl:.2f}")
    print(f"Total Portfolio Return: {portfolio_return:.2f}%")
    
    print("\nNext Steps for Reflection (Task 8):")
    print("1. Discuss if higher-confidence stocks actually performed better.")
    print("2. Assess if your volatility estimation was accurate based on the observed returns.")
    print("3. Write a short paragraph on what you would change in your model or strategy.")
    
    perf_df.to_csv("results/real_performance_tracking.csv", index=False)
    print("Results saved to 'results/real_performance_tracking.csv'")

if __name__ == "__main__":
    main()
