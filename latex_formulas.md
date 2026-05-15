# LaTeX Formulas for Capstone Report

## 1. ARIMA Model $(p,d,q)$
The standard formula for an Autoregressive Integrated Moving Average model:
```latex
\begin{equation}
y_t' = c + \phi_1 y'_{t-1} + \dots + \phi_p y'_{t-p} + \theta_1 \epsilon_{t-1} + \dots + \theta_q \epsilon_{t-q} + \epsilon_t
\end{equation}
```
Where:
- $y_t'$ is the differenced series (differenced $d$ times)
- $\phi_i$ are the parameters of the autoregressive (AR) part
- $\theta_i$ are the parameters of the moving average (MA) part
- $\epsilon_t$ is the white noise error term

## 2. Root Mean Squared Error (RMSE)
```latex
\begin{equation}
\text{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i - \hat{y}_i)^2}
\end{equation}
```
Where:
- $n$ is the number of observations
- $y_i$ is the actual value
- $\hat{y}_i$ is the predicted value

## 3. Mean Absolute Error (MAE)
```latex
\begin{equation}
\text{MAE} = \frac{1}{n}\sum_{i=1}^{n}|y_i - \hat{y}_i|
\end{equation}
```

## 4. Mean Absolute Percentage Error (MAPE)
```latex
\begin{equation}
\text{MAPE} = \frac{1}{n}\sum_{i=1}^{n}\left|\frac{y_i - \hat{y}_i}{y_i}\right| \times 100\%
\end{equation}
```

## 5. Sharpe Ratio
```latex
\begin{equation}
\text{Sharpe Ratio} = \frac{R_p - R_f}{\sigma_p}
\end{equation}
```
Where:
- $R_p$ is the expected portfolio return
- $R_f$ is the risk-free rate of return
- $\sigma_p$ is the portfolio standard deviation (volatility)

## 6. Inverse Volatility Allocation Weight
```latex
\begin{equation}
W_i = \frac{1/\sigma_i}{\sum_{j=1}^{N}(1/\sigma_j)}
\end{equation}
```
Where:
- $W_i$ is the weight of asset $i$
- $\sigma_i$ is the volatility of asset $i$
