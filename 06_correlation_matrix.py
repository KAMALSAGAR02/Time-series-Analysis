import pandas as pd
import os
import glob

def generate_correlation_matrix():
    print("Generating correlation matrix from historical data...")
    data_dir = "data"
    results_dir = "results"
    
    if not os.path.exists(results_dir):
        os.makedirs(results_dir)
        
    # Get all training or full CSVs
    files = glob.glob(os.path.join(data_dir, "*_train.csv"))
    if not files:
        files = glob.glob(os.path.join(data_dir, "*_full.csv"))
        
    if not files:
        print("No historical data files found in data/")
        return
        
    prices = pd.DataFrame()
    
    for file in files:
        ticker = os.path.basename(file).split('_')[0]
        try:
            df = pd.read_csv(file)
            if 'Date' in df.columns:
                df['Date'] = pd.to_datetime(df['Date'])
                df.set_index('Date', inplace=True)
                
            # Use 'Close' or 'Adj Close'
            col_to_use = 'Close'
            if 'Adj Close' in df.columns:
                col_to_use = 'Adj Close'
                
            prices[ticker] = df[col_to_use]
        except Exception as e:
            print(f"Error reading {file}: {e}")
            
    if not prices.empty:
        # Calculate daily returns
        returns = prices.pct_change().dropna()
        # Calculate correlation matrix
        corr_matrix = returns.corr()
        
        # Save to results
        output_file = os.path.join(results_dir, "correlation_matrix.csv")
        corr_matrix.to_csv(output_file)
        print(f"Correlation matrix successfully saved to {output_file}")
    else:
        print("Failed to build price dataframe.")

if __name__ == "__main__":
    generate_correlation_matrix()
