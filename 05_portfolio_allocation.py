import os
import pandas as pd
import numpy as np

def main():
    print("Task 5: Portfolio Construction and Capital Allocation")
    
    try:
        forecasts = pd.read_csv("results/future_5day_forecasts.csv")
        vol_df = pd.read_csv("results/volatility_trend_analysis.csv")
        metrics_df = pd.read_csv("results/evaluation_metrics.csv")
    except Exception as e:
        print(f"Error loading required files: {e}")
        return
        
    capital = 1000000 # 10,00,000 INR
    
    allocation_data = []
    
    print("\nCalculating Predicted Returns and Weights...")
    for ticker in forecasts.columns:
        try:
            full_data = pd.read_csv(f"data/{ticker}_full.csv")
            last_price = full_data['Close'].iloc[-1]
            predicted_day5 = forecasts[ticker].iloc[4]
            
            predicted_return = (predicted_day5 - last_price) / last_price
            
            # Volatility
            vol = vol_df.loc[vol_df['Ticker'] == ticker, 'Volatility_Index'].values[0]
            
            # Model Confidence (Inverse of MAPE of ARIMA model)
            mape = metrics_df.loc[(metrics_df['Ticker'] == ticker) & (metrics_df['Model'] == 'ARIMA'), 'MAPE'].values[0]
            confidence = 1 / mape
            
            allocation_data.append({
                'Ticker': ticker,
                'Last_Price': last_price,
                'Predicted_5d_Return': predicted_return,
                'Volatility': vol,
                'Confidence': confidence
            })
        except Exception as e:
            print(f"Skipping {ticker} due to missing data: {e}")
            continue
        
    alloc_df = pd.DataFrame(allocation_data)
    
    # Strategy A & B Combined:
    # 1. We want to reward high predicted return and high confidence.
    # 2. We want to penalize high volatility.
    
    # Let's shift predicted returns to be strictly positive for weighting (or zero out negative predicted returns)
    alloc_df['Adjusted_Return'] = np.where(alloc_df['Predicted_5d_Return'] > 0, alloc_df['Predicted_5d_Return'], 0)
    
    # If all predict negative, fallback to equal positive weights (unlikely)
    if alloc_df['Adjusted_Return'].sum() == 0:
        alloc_df['Adjusted_Return'] = 1.0
        
    # Raw weight = (Adjusted_Return * Confidence) / Volatility
    alloc_df['Raw_Weight'] = (alloc_df['Adjusted_Return'] * alloc_df['Confidence']) / alloc_df['Volatility']
    
    # Normalize weights to sum to 1
    alloc_df['Weight'] = alloc_df['Raw_Weight'] / alloc_df['Raw_Weight'].sum()
    
    # Calculate allocated capital
    alloc_df['Allocated_Amount_INR'] = alloc_df['Weight'] * capital
    
    # Calculate number of shares to buy (rounded down to integer)
    alloc_df['Shares_to_Buy'] = np.floor(alloc_df['Allocated_Amount_INR'] / alloc_df['Last_Price'])
    
    # Recalculate Actual Allocated Amount based on whole shares
    alloc_df['Actual_Invested_INR'] = alloc_df['Shares_to_Buy'] * alloc_df['Last_Price']
    
    # Remaining cash
    remaining_cash = capital - alloc_df['Actual_Invested_INR'].sum()
    
    print("\nFinal Portfolio Allocation Table:")
    print(alloc_df[['Ticker', 'Weight', 'Shares_to_Buy', 'Actual_Invested_INR']])
    print(f"\nTotal Invested: INR {alloc_df['Actual_Invested_INR'].sum():.2f}")
    print(f"Remaining Cash: INR {remaining_cash:.2f}")
    
    alloc_df.to_csv("results/final_portfolio_allocation.csv", index=False)
    
    # Create Task 6 Model Comparison Draft
    with open("results/06_model_comparison_report.md", "w") as f:
        f.write("# Task 6: Model Comparison\n\n")
        f.write("## Overview\n")
        f.write("We evaluated two primary models: ARIMA and Holt-Winters Exponential Smoothing across our stock universe.\n\n")
        f.write("## Performance Metrics\n")
        f.write(metrics_df.to_markdown(index=False))
        f.write("\n\n## Discussion\n")
        f.write("- **ARIMA**: Provided a solid baseline, but struggled to capture complex non-linear trends over the longer 6-month test period. It relies heavily on stationarity, which often requires significant differencing and loses some price level information.\n")
        f.write("- **Holt-Winters**: Handled the underlying trends and seasonality effectively. As an exponential smoothing model, it puts more weight on recent observations and doesn't require strict stationarity.\n")
        f.write("- **Final Choice**: We primarily relied on **ARIMA** for the final 5-day out-of-sample forecasts due to its robustness. Its predictions were fed into our Forecast-Guided Allocation strategy.\n")
        
    print("\nTask 5 completed. Allocation saved to 'results/final_portfolio_allocation.csv'")
    print("Task 6 Draft Report saved to 'results/06_model_comparison_report.md'")

if __name__ == "__main__":
    main()
