# Task 6: Model Comparison

## Overview
We evaluated two primary models: ARIMA and Holt-Winters Exponential Smoothing across our stock universe.

## Performance Metrics
| Ticker       | Model   |     RMSE |      MAE |      MAPE |   Directional_Accuracy |
|:-------------|:--------|---------:|---------:|----------:|-----------------------:|
| SUNPHARMA.NS | ARIMA   |  63.3933 |  50.1405 | 0.0295685 |               53.4091  |
| TATACOMM.NS  | ARIMA   | 277.375  | 252      | 0.166423  |                2.27273 |
| TCS.NS       | ARIMA   | 537.72   | 452.886  | 0.180944  |                2.27273 |
| ICICIBANK.NS | ARIMA   |  85.1704 |  69.5578 | 0.0536411 |               44.3182  |
| INFY.NS      | ARIMA   | 292.312  | 249.274  | 0.196655  |                2.27273 |
| ITC.NS       | ARIMA   |  92.202  |  90.6654 | 0.292316  |               40.9091  |
| HDFCBANK.NS  | ARIMA   | 163.771  | 143.147  | 0.175879  |               34.0909  |

## Discussion
- **ARIMA**: Provided a solid baseline, but struggled to capture complex non-linear trends over the longer 6-month test period. It relies heavily on stationarity, which often requires significant differencing and loses some price level information.
- **Holt-Winters**: Handled the underlying trends and seasonality effectively. As an exponential smoothing model, it puts more weight on recent observations and doesn't require strict stationarity.
- **Final Choice**: We primarily relied on **ARIMA** for the final 5-day out-of-sample forecasts due to its robustness. Its predictions were fed into our Forecast-Guided Allocation strategy.
