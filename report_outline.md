# Quantitative Stock Forecasting Capstone: 10-Page Report Outline

This outline is structured to directly address the requirements of the IITG Capstone Problem Statement.

## Page 1: Title Page & Executive Summary
- **Title**: Advanced Quantitative Forecasting and Portfolio Optimization in the Indian Stock Market.
- **Author Information & Date**
- **Executive Summary**: A high-level overview of the project objectives, the ensemble model architecture (ARIMA, Prophet, LSTM), the risk-adjusted portfolio strategy, and the final PnL outcome achieved during the live trading window.

## Page 2: Introduction & Data Acquisition (Phase 1)
- **Problem Statement Overview**: Defining the challenge of short-term time series forecasting.
- **Stock Universe Selection**: Justification for selecting 5 diverse NSE stocks (e.g., HDFCBANK, INFY, RELIANCE, ITC, TCS) to ensure sectoral diversification.
- **Data Retrieval Methodology**: Utilizing `yfinance` to fetch historical data (Jan 2021 – Dec 2025).
- **Technical Indicators**: Explanation of 20-day MA, 50-day MA, and Log Returns used as baseline features.

## Page 3: Preprocessing & Statistical Validation (Phase 1 continued)
- **Data Cleaning**: Handling missing values, empty DataFrames, and structural inconsistencies.
- **Stationarity Testing**: Implementing the Augmented Dickey-Fuller (ADF) test; explaining why stationarity is crucial for ARIMA.
- **Data Splitting**: Rationale behind the chronological Train (Pre-July 2025) / Test (July-Dec 2025) split.
- **Normalization Pipeline**: Application of `MinMaxScaler` for Neural Network (LSTM) preparation.

## Page 4: Forecasting Models: ARIMA & Prophet (Phase 2)
- **ARIMA Model Architecture**: 
  - Explanation of the Auto-ARIMA process to find optimal $(p,d,q)$.
  - Strengths and limitations of ARIMA in capturing linear trends.
- **Prophet Model**:
  - Incorporating Indian market holidays (`holidays='IN'`).
  - Handling seasonality and sudden market shifts.
- *Include LaTeX formulas for ARIMA here.*

## Page 5: Deep Learning Forecasting: LSTM & Ensemble (Phase 2 continued)
- **LSTM Architecture**:
  - Detailed layout: 60-day lookback window, two LSTM layers, Dropout regularization to prevent overfitting, and Dense output layer.
- **Ensemble Approach**:
  - How the final 5-day forecast is derived by averaging predictions from ARIMA, Prophet, and LSTM to minimize individual model bias.

## Page 6: Model Evaluation Metrics
- **Error Metrics**: Defining and analyzing RMSE, MAE, and MAPE across the test data.
- **Directional Accuracy**: Why predicting the *direction* (up/down) is often more valuable than absolute price accuracy in short-term trading.
- *Include 'Actual vs Predicted' graph visualizations for the test period.*
- *Include LaTeX formulas for RMSE, MAE, and MAPE here.*

## Page 7: Volatility & Correlation Analysis (Phase 3)
- **Correlation Heatmap**: Displaying the log-returns correlation matrix to prove portfolio diversification.
- **Volatility Calculation**: Computing the Rolling 30-day Standard Deviation for each asset.
- **Risk-Adjusted Return**: Calculating the Sharpe Ratio.
- *Include LaTeX formula for the Sharpe Ratio here.*

## Page 8: Portfolio Construction Strategy (Phase 3 continued)
- **Strategy B Application**: Explaining the Inverse-Volatility Weighting strategy ($W_i = 1/\sigma_i$).
- **Risk Management**: Justification for the 30% Maximum Allocation Cap per stock.
- **Capital Allocation**: The final capital distribution of the ₹10,00,000 budget into exact fractional/integer shares.

## Page 9: Live Trading Execution & Performance Metrics (Phase 4)
- **StockGro Execution**: Simulating the live trading window (e.g., Jan 2026 for this dataset).
- **Day 1 vs Day 2 Analysis**: Comparing Predicted Prices vs Actual Market Prices.
- **Portfolio Metrics**: 
  - Total Portfolio PnL (₹).
  - Win Rate (%).
  - Portfolio Directional Accuracy (%).
- *Include Portfolio Allocation Pie Chart and PnL Bar Graph.*

## Page 10: Conclusion & Professional Insights
- **Insights Generation**: Three deep, professional insights derived from the execution phase (e.g., sector stability, model reliability under stress, effectiveness of the 30% cap).
- **Limitations & Future Work**: Discussing transaction costs, slippage, bid-ask spread, and potential inclusion of fundamental/sentiment data in future models.
- **References**: Mentioning libraries used (TensorFlow, Statsmodels, Prophet, Scikit-Learn).
