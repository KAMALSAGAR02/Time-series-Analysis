import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

def calculate_sharpe_ratio(returns, risk_free_rate=0.07):
    # Annualized Sharpe Ratio. Assuming 252 trading days.
    annualized_return = returns.mean() * 252
    annualized_vol = returns.std() * np.sqrt(252)
    if annualized_vol == 0:
        return 0
    return (annualized_return - risk_free_rate) / annualized_vol

def main():
    print("Phase 3: Volatility, Correlation, & Portfolio Construction")
    os.makedirs('results', exist_ok=True)
    
    stocks = ['SUNPHARMA.NS', 'TATACOMM.NS', 'TCS.NS', 'ICICIBANK.NS', 'INFY.NS', 'ITC.NS', 'HDFCBANK.NS']
    
    log_returns_df = pd.DataFrame()
    volatility_data = []
    last_prices = {}
    
    print("\nLoading data and computing Volatility & Sharpe Ratio...")
    for ticker in stocks:
        try:
            full_df = pd.read_csv(f"data/{ticker}_full.csv", index_col='Date', parse_dates=True)
            log_returns_df[ticker] = full_df['Log_Return']
            last_prices[ticker] = full_df['Close'].iloc[-1]
            
            # 2. Volatility: Rolling 30-day Std Dev
            rolling_vol = full_df['Log_Return'].rolling(window=30).std().iloc[-1] * np.sqrt(252) # Annualized
            
            # Sharpe Ratio
            sharpe = calculate_sharpe_ratio(full_df['Log_Return'])
            
            volatility_data.append({
                'Ticker': ticker,
                'Volatility_Index': rolling_vol,
                'Sharpe_Ratio': sharpe
            })
        except Exception as e:
            print(f"Error loading {ticker}: {e}")
            
    # --- 1. Correlation Analysis ---
    print("\nGenerating Correlation Heatmap...")
    corr_matrix = log_returns_df.corr()
    plt.figure(figsize=(8,6))
    sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', fmt=".2f", vmin=-1, vmax=1)
    plt.title('Log Returns Correlation Heatmap')
    plt.tight_layout()
    plt.savefig('results/correlation_heatmap.png')
    plt.close()
    
    vol_df = pd.DataFrame(volatility_data)
    
    # --- 3. Allocation (Strategy B) ---
    print("\nCalculating Capital Allocation...")
    # Weights inversely proportional to volatility (W_i = 1 / sigma_i)
    vol_df['Inv_Volatility'] = 1.0 / vol_df['Volatility_Index']
    
    # Initial weights
    vol_df['Weight'] = vol_df['Inv_Volatility'] / vol_df['Inv_Volatility'].sum()
    
    # Maximum Allocation Cap of 30%
    MAX_CAP = 0.30
    
    # Apply Cap iteratively
    while any(vol_df['Weight'] > MAX_CAP + 1e-5):
        # Cap the weights
        vol_df.loc[vol_df['Weight'] > MAX_CAP, 'Weight'] = MAX_CAP
        # Distribute remaining weight proportionally to uncapped stocks
        capped_mask = vol_df['Weight'] == MAX_CAP
        remaining_weight = 1.0 - vol_df.loc[capped_mask, 'Weight'].sum()
        uncapped_sum = vol_df.loc[~capped_mask, 'Inv_Volatility'].sum()
        vol_df.loc[~capped_mask, 'Weight'] = (vol_df.loc[~capped_mask, 'Inv_Volatility'] / uncapped_sum) * remaining_weight

    # --- 4. Deliverable ---
    capital = 1000000 # INR 10,00,000 budget
    
    vol_df['Allocated_Amount'] = vol_df['Weight'] * capital
    vol_df['Last_Price'] = vol_df['Ticker'].map(last_prices)
    vol_df['Shares_to_Buy'] = np.floor(vol_df['Allocated_Amount'] / vol_df['Last_Price'])
    vol_df['Actual_Invested'] = vol_df['Shares_to_Buy'] * vol_df['Last_Price']
    
    final_allocation = vol_df[['Ticker', 'Sharpe_Ratio', 'Volatility_Index', 'Weight', 'Shares_to_Buy', 'Actual_Invested']]
    final_allocation.to_csv('results/final_portfolio_allocation.csv', index=False)
    
    total_invested = final_allocation['Actual_Invested'].sum()
    print(f"\nTotal Invested: INR {total_invested:.2f}")
    print(f"Remaining Cash: INR {capital - total_invested:.2f}")
    
    print("\nPhase 3 Complete. Allocation and heatmap saved to 'results/'.")

if __name__ == "__main__":
    main()
