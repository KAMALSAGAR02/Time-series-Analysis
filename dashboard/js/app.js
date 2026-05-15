// Configuration
Chart.defaults.color = '#94a3b8';
Chart.defaults.font.family = "'Inter', sans-serif";

const chartColors = [
    '#7b61ff', '#00d2ff', '#10b981', '#f59e0b', '#ef4444', '#ec4899', '#8b5cf6'
];

// State
let appData = {
    allocation: null,
    forecasts: null,
    riskTrend: null,
    correlation: null,
    realPerformance: null,
    modelMetrics: null
};

let charts = {};

// Initialization
document.addEventListener('DOMContentLoaded', () => {
    loadData();
});

async function fetchCSV(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error(`Could not load ${path}`);
    const csvText = await response.text();
    return new Promise((resolve) => {
        Papa.parse(csvText, {
            header: true,
            dynamicTyping: true,
            skipEmptyLines: true,
            complete: (results) => resolve(results.data)
        });
    });
}

async function fetchForecastsRaw(path) {
    const response = await fetch(path);
    if (!response.ok) throw new Error(`Could not load ${path}`);
    const csvText = await response.text();
    return new Promise((resolve) => {
        Papa.parse(csvText, {
            header: true,
            dynamicTyping: true,
            skipEmptyLines: true,
            complete: (results) => resolve(results)
        });
    });
}

async function loadData() {
    try {
        const [allocation, riskTrend, correlation, forecasts, realPerf, metrics] = await Promise.all([
            fetchCSV('../results/final_portfolio_allocation.csv'),
            fetchCSV('../results/volatility_trend_analysis.csv'),
            fetchCSV('../results/correlation_matrix.csv'),
            fetchForecastsRaw('../results/future_5day_forecasts.csv'),
            fetchCSV('../results/real_performance_tracking.csv').catch(() => null), // might not exist initially
            fetchCSV('../results/model_metrics.csv').catch(() => null) // might not exist
        ]);

        appData.allocation = allocation;
        appData.riskTrend = riskTrend;
        appData.correlation = correlation;
        appData.forecasts = forecasts;
        appData.realPerformance = realPerf;
        appData.modelMetrics = metrics;

        updateUserPortfolio();
        initAllocationChart();
        initVolatilityChart();
        initCorrelationHeatmap();
        initForecastChart();
        initInteractiveTracker();
        initRiskReturnChart();
        
        if (appData.realPerformance) initPerformanceChart();
        if (appData.modelMetrics) initMetricsChart();

        // Show dashboard, hide loader
        document.getElementById('loader').classList.add('hidden');
        document.getElementById('dashboard-grid').classList.remove('hidden');
        document.getElementById('user-column').classList.remove('hidden');

    } catch (error) {
        console.error("Error loading data:", error);
        document.getElementById('loader').innerHTML = `<p style="color:var(--danger)">Error loading data. Make sure python -m http.server is running.</p>`;
    }
}

function updateUserPortfolio() {
    let totalAmount = 0;
    
    // If realPerformance exists, use it to calculate total invested
    if (appData.realPerformance) {
        totalAmount = appData.realPerformance.reduce((sum, row) => sum + ((row.Shares * row.Actual_Day1) || 0), 0);
    } else if (appData.allocation) {
        totalAmount = appData.allocation.reduce((sum, row) => sum + (row.Allocated_Amount_INR || 0), 0);
    }
    
    document.getElementById('total-allocated').textContent = `₹${totalAmount.toLocaleString(undefined, {maximumFractionDigits: 0})}`;

    if (!appData.realPerformance) return;

    // Real Performance Sum
    const totalPnL = appData.realPerformance.reduce((sum, row) => sum + (row['PnL (INR)'] || 0), 0);
    const pnlEl = document.getElementById('total-pnl');
    pnlEl.textContent = `${totalPnL >= 0 ? '+' : ''}₹${totalPnL.toLocaleString(undefined, {maximumFractionDigits: 0})}`;
    
    if (totalPnL >= 0) {
        pnlEl.classList.add('text-success');
    } else {
        pnlEl.classList.add('text-danger');
    }

    // Populate Holdings List
    const listEl = document.getElementById('holdings-list');
    listEl.innerHTML = '';

    appData.realPerformance.forEach(row => {
        const pnl = row['PnL (INR)'] || 0;
        const isPositive = pnl >= 0;
        const colorClass = isPositive ? 'text-success' : 'text-danger';
        const sign = isPositive ? '+' : '';

        const item = document.createElement('div');
        item.className = 'holding-item';
        item.innerHTML = `
            <div>
                <div class="holding-name">${row.Ticker.replace('.NS', '')}</div>
                <div class="holding-shares">${row.Shares} Shares</div>
            </div>
            <div class="holding-pnl ${colorClass}">
                ${sign}₹${pnl.toLocaleString(undefined, {maximumFractionDigits: 1})}
            </div>
        `;
        listEl.appendChild(item);
    });
}

const defaultPortfolio = {
    'SUNPHARMA.NS': { qty: 75, avg: 1823.93, ltp: 1823.85 },
    'TATACOMM.NS': { qty: 108, avg: 1624.24, ltp: 1630.57 },
    'TCS.NS': { qty: 68, avg: 2188.84, ltp: 2195.03 },
    'ICICIBANK.NS': { qty: 80, avg: 1230.33, ltp: 1231.24 },
    'INFY.NS': { qty: 80, avg: 1094.40, ltp: 1096.89 },
    'ITC.NS': { qty: 200, avg: 300.71, ltp: 301.06 },
    'HDFCBANK.NS': { qty: 100, avg: 742.04, ltp: 742.21 }
};

function initInteractiveTracker() {
    const tbody = document.getElementById('tracker-tbody');
    tbody.innerHTML = '';
    
    // Get fields from forecasts, or use default keys if not available
    let fields = [];
    if (appData.forecasts && appData.forecasts.meta && appData.forecasts.meta.fields) {
        fields = appData.forecasts.meta.fields;
    } else {
        fields = Object.keys(defaultPortfolio);
    }

    fields.forEach(ticker => {
        const tr = document.createElement('tr');
        tr.style.borderBottom = '1px solid rgba(255,255,255,0.05)';
        
        const def = defaultPortfolio[ticker] || { qty: 0, avg: 0, ltp: 0 };
        
        tr.innerHTML = `
            <td style="padding: 10px; font-weight: 500;">${ticker.replace('.NS', '')}</td>
            <td style="padding: 10px;"><input type="number" id="qty-${ticker}" value="${def.qty}" min="0"></td>
            <td style="padding: 10px;"><input type="number" id="buy-${ticker}" value="${def.avg}" step="0.01"></td>
            <td style="padding: 10px;"><input type="number" id="day1-${ticker}" value="${def.avg}" step="0.01"></td>
            <td style="padding: 10px;"><input type="number" id="day2-${ticker}" value="${def.ltp}" step="0.01"></td>
        `;
        tbody.appendChild(tr);
    });

    document.getElementById('calc-perf-btn').addEventListener('click', calculatePerformance);
    document.getElementById('download-csv-btn').addEventListener('click', downloadCSV);
    
    // If no realPerformance exists yet, calculate it initially from the defaults
    if (!appData.realPerformance) {
        calculatePerformance();
    }
}

function calculatePerformance() {
    let performanceData = [];
    
    let fields = [];
    if (appData.forecasts && appData.forecasts.meta && appData.forecasts.meta.fields) {
        fields = appData.forecasts.meta.fields;
    } else {
        fields = Object.keys(defaultPortfolio);
    }
    
    let total_squared_error = 0;
    let total_abs_error = 0;
    let total_mape_sum = 0;
    let total_predictions = 0;
    let total_correct_dir = 0;
    let total_invested = 0;
    let total_pnl = 0;
    
    fields.forEach(ticker => {
        const qtyInput = document.getElementById(`qty-${ticker}`);
        const buyInput = document.getElementById(`buy-${ticker}`);
        const day1Input = document.getElementById(`day1-${ticker}`);
        const day2Input = document.getElementById(`day2-${ticker}`);
        
        if (!qtyInput || !buyInput || !day1Input || !day2Input) return;
        
        const qty = parseFloat(qtyInput.value) || 0;
        const buy = parseFloat(buyInput.value) || 0;
        const day1 = parseFloat(day1Input.value) || 0;
        const day2 = parseFloat(day2Input.value) || 0;
        
        let predicted_day1 = day1; 
        let predicted_day2 = day2;
        if (appData.forecasts && appData.forecasts.data && appData.forecasts.data.length >= 2) {
            predicted_day1 = appData.forecasts.data[0][ticker] || day1;
            predicted_day2 = appData.forecasts.data[1][ticker] || day2;
        }
        
        const error = day2 - predicted_day2;
        const day2_mape = day2 === 0 ? 0 : Math.abs(error / day2) * 100;
        const pred_dir = Math.sign(predicted_day2 - predicted_day1);
        const actual_dir = Math.sign(day2 - day1);
        const dir_correct = pred_dir === actual_dir;
        
        const stock_return = buy === 0 ? 0 : ((day2 - buy) / buy) * 100;
        const pnl = qty * (day2 - buy);
        
        total_squared_error += Math.pow(error, 2);
        total_abs_error += Math.abs(error);
        total_mape_sum += day2_mape;
        total_predictions += 1;
        if (dir_correct) total_correct_dir += 1;
        
        total_invested += qty * buy;
        total_pnl += pnl;
        
        performanceData.push({
            'Ticker': ticker,
            'Shares': qty,
            'Pred_Day1': predicted_day1,
            'Actual_Day1': day1,
            'Pred_Day2': predicted_day2,
            'Actual_Day2': day2,
            'MAPE_Day2 (%)': day2_mape,
            'Direction_Correct': dir_correct,
            'Stock_Return (%)': stock_return,
            'PnL (INR)': pnl
        });
    });
    
    appData.realPerformance = performanceData;
    
    // Overall Metrics Update
    const rmse = total_predictions > 0 ? Math.sqrt(total_squared_error / total_predictions) : 0;
    const mae = total_predictions > 0 ? total_abs_error / total_predictions : 0;
    const mape = total_predictions > 0 ? total_mape_sum / total_predictions : 0;
    const dir_acc = total_predictions > 0 ? (total_correct_dir / total_predictions) * 100 : 0;
    const port_return = total_invested > 0 ? (total_pnl / total_invested) * 100 : 0;
    
    document.getElementById('summary-rmse').innerHTML = `RMSE = <span style="color:#f0f0f5">${rmse.toFixed(2)}</span>`;
    document.getElementById('summary-mae').innerHTML = `MAE = <span style="color:#f0f0f5">${mae.toFixed(2)}</span>`;
    document.getElementById('summary-mape').innerHTML = `MAPE = <span style="color:#f0f0f5">${mape.toFixed(2)}%</span>`;
    document.getElementById('summary-dir-acc').innerHTML = `Directional Accuracy = <span style="color:#10b981">${dir_acc.toFixed(1)}%</span>`;
    document.getElementById('summary-port-return').innerHTML = `Portfolio Return = <span class="${port_return >= 0 ? 'text-success' : 'text-danger'}">${port_return >= 0 ? '+' : ''}${port_return.toFixed(2)}%</span>`;
    
    updateUserPortfolio();
    
    if (charts.performance) {
        charts.performance.destroy();
    }
    initPerformanceChart();
}

function downloadCSV() {
    if (!appData.realPerformance || appData.realPerformance.length === 0) {
        alert("No performance data to download.");
        return;
    }
    
    const csv = Papa.unparse(appData.realPerformance);
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);
    link.setAttribute("href", url);
    link.setAttribute("download", "real_performance_tracking.csv");
    link.style.visibility = 'hidden';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

function initPerformanceChart() {
    const ctx = document.getElementById('performanceChart').getContext('2d');
    
    const labels = appData.realPerformance.map(r => r.Ticker.replace('.NS', ''));
    const actualReturns = appData.realPerformance.map(r => r['Stock_Return (%)']);
    // We could plot actual vs predicted prices, but stock returns are easier to compare on one scale.
    // We'll just plot the Actual Returns as a bar chart for now to show performance.
    
    charts.performance = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Actual Return (%)',
                data: actualReturns,
                backgroundColor: actualReturns.map(v => v >= 0 ? 'rgba(16, 185, 129, 0.7)' : 'rgba(239, 68, 68, 0.7)'),
                borderRadius: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { display: false } },
            scales: {
                y: { grid: { color: 'rgba(255,255,255,0.05)' } },
                x: { grid: { display: false } }
            }
        }
    });
}

function initMetricsChart() {
    const ctx = document.getElementById('metricsChart').getContext('2d');
    
    const labels = appData.modelMetrics.map(r => r.Ticker.replace('.NS', ''));
    const arimaMape = appData.modelMetrics.map(r => r.ARIMA_MAPE);
    const hwMape = appData.modelMetrics.map(r => r.HW_MAPE);
    
    charts.metrics = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'ARIMA MAPE (%)',
                    data: arimaMape,
                    backgroundColor: 'rgba(123, 97, 255, 0.8)',
                    borderRadius: 4
                },
                {
                    label: 'Holt-Winters MAPE (%)',
                    data: hwMape,
                    backgroundColor: 'rgba(0, 210, 255, 0.8)',
                    borderRadius: 4
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { position: 'top', labels: { color: '#f0f0f5' } } },
            scales: {
                y: { 
                    title: { display: true, text: 'Error Rate (Lower is Better)', color: '#94a3b8' },
                    grid: { color: 'rgba(255,255,255,0.05)' } 
                },
                x: { grid: { display: false } }
            }
        }
    });
}

function initAllocationChart() {
    const ctx = document.getElementById('allocationChart').getContext('2d');
    const labels = appData.allocation.map(row => row.Ticker.replace('.NS', ''));
    const data = appData.allocation.map(row => (row.Weight * 100).toFixed(2));

    charts.allocation = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: chartColors,
                borderWidth: 0,
                hoverOffset: 4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: { legend: { position: 'right', labels: { color: '#f0f0f5' } } },
            cutout: '70%'
        }
    });
}

function initVolatilityChart() {
    const ctx = document.getElementById('volatilityTrendChart').getContext('2d');
    const labels = appData.riskTrend.map(row => row.Ticker.replace('.NS', ''));
    const volatility = appData.riskTrend.map(row => row.Volatility_Index);
    const trend = appData.riskTrend.map(row => row.Trend_Strength);

    charts.riskTrend = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [
                {
                    label: 'Volatility Index',
                    data: volatility,
                    backgroundColor: 'rgba(123, 97, 255, 0.7)',
                    yAxisID: 'y'
                },
                {
                    label: 'Trend Strength',
                    data: trend,
                    type: 'line',
                    borderColor: '#00d2ff',
                    backgroundColor: '#00d2ff',
                    borderWidth: 2,
                    tension: 0.4,
                    yAxisID: 'y1'
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: { mode: 'index', intersect: false },
            scales: {
                y: { type: 'linear', display: true, position: 'left', grid: { color: 'rgba(255,255,255,0.05)' } },
                y1: { type: 'linear', display: true, position: 'right', grid: { drawOnChartArea: false } },
                x: { grid: { display: false } }
            }
        }
    });
}

function initCorrelationHeatmap() {
    const container = document.getElementById('correlationContainer');
    container.innerHTML = ''; 
    
    const table = document.createElement('div');
    table.style.display = 'grid';
    
    const keys = Object.keys(appData.correlation[0]).filter(k => k && k !== 'Unnamed: 0' && k !== '');
    
    table.style.gridTemplateColumns = `100px repeat(${keys.length}, 1fr)`;
    table.style.gap = '2px';
    table.style.padding = '10px';
    table.style.height = '100%';
    table.style.overflow = 'auto';

    table.appendChild(createHeatmapCell('', true));
    keys.forEach(k => table.appendChild(createHeatmapCell(k.replace('.NS', ''), true)));

    appData.correlation.forEach((row, i) => {
        const rowKey = row['Unnamed: 0'] || keys[i] || `Stock ${i+1}`;
        table.appendChild(createHeatmapCell(rowKey.replace('.NS', ''), true));
        
        keys.forEach(k => {
            const val = row[k];
            table.appendChild(createHeatmapCell(val));
        });
    });

    container.appendChild(table);
}

function createHeatmapCell(value, isHeader = false) {
    const div = document.createElement('div');
    div.style.display = 'flex';
    div.style.alignItems = 'center';
    div.style.justifyContent = 'center';
    div.style.padding = '8px 4px';
    div.style.fontSize = '0.75rem';
    div.style.borderRadius = '4px';
    
    if (isHeader) {
        div.textContent = value;
        div.style.fontWeight = '600';
        div.style.color = '#f0f0f5';
        div.style.textAlign = 'right';
        div.style.justifyContent = 'flex-end';
        div.style.paddingRight = '12px';
    } else {
        const numVal = parseFloat(value);
        div.textContent = numVal.toFixed(2);
        
        let r, g, b, a;
        if (numVal > 0) {
            r = 16; g = 185; b = 129; 
            a = numVal * 0.8;
        } else {
            r = 239; g = 68; b = 68; 
            a = Math.abs(numVal) * 0.8;
        }
        div.style.backgroundColor = `rgba(${r}, ${g}, ${b}, ${a})`;
        div.style.color = a > 0.4 ? '#fff' : '#cbd5e1';
    }
    
    return div;
}

function initRiskReturnChart() {
    const ctx = document.getElementById('riskReturnChart').getContext('2d');
    
    if (!appData.allocation || !appData.riskTrend) return;

    const dataPoints = appData.allocation.map(row => {
        const ticker = row.Ticker;
        const volRow = appData.riskTrend.find(r => r.Ticker === ticker);
        return {
            x: volRow ? volRow.Volatility_Index * 100 : 0, // Risk
            y: row.Predicted_5d_Return * 100, // Return
            ticker: ticker.replace('.NS', '')
        };
    });

    charts.riskReturn = new Chart(ctx, {
        type: 'scatter',
        data: {
            datasets: [{
                label: 'Risk vs Return',
                data: dataPoints,
                backgroundColor: '#00d2ff',
                borderColor: '#7b61ff',
                borderWidth: 2,
                pointRadius: 6,
                pointHoverRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const pt = context.raw;
                            return `${pt.ticker}: Risk ${pt.x.toFixed(2)}%, Return ${pt.y.toFixed(2)}%`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: { display: true, text: 'Volatility / Risk (%)', color: '#94a3b8' },
                    grid: { color: 'rgba(255,255,255,0.05)' }
                },
                y: {
                    title: { display: true, text: 'Predicted 5-Day Return (%)', color: '#94a3b8' },
                    grid: { color: 'rgba(255,255,255,0.05)' }
                }
            }
        }
    });
}

function initForecastChart() {
    const ctx = document.getElementById('forecastChart').getContext('2d');
    const selector = document.getElementById('forecast-selector');
    const fields = appData.forecasts.meta.fields;
    
    fields.forEach(field => {
        const opt = document.createElement('option');
        opt.value = field;
        opt.textContent = field.replace('.NS', '');
        selector.appendChild(opt);
    });

    selector.addEventListener('change', (e) => updateForecastChart(e.target.value));

    function updateForecastChart(ticker) {
        if (!ticker) return;
        
        const prices = appData.forecasts.data.map(row => row[ticker]).filter(v => v !== null && v !== undefined);
        const labels = prices.map((_, i) => `Day +${i+1}`);

        if (charts.forecast) {
            charts.forecast.data.labels = labels;
            charts.forecast.data.datasets[0].data = prices;
            charts.forecast.data.datasets[0].label = `${ticker.replace('.NS', '')} Predicted Price`;
            charts.forecast.update();
        } else {
            const gradient = ctx.createLinearGradient(0, 0, 0, 400);
            gradient.addColorStop(0, 'rgba(123, 97, 255, 0.5)');
            gradient.addColorStop(1, 'rgba(123, 97, 255, 0.0)');

            charts.forecast = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: `${ticker.replace('.NS', '')} Predicted Price`,
                        data: prices,
                        borderColor: '#7b61ff',
                        backgroundColor: gradient,
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: '#00d2ff',
                        pointBorderColor: '#fff'
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false } },
                    scales: {
                        x: { grid: { display: false } },
                        y: { grid: { color: 'rgba(255,255,255,0.05)' } }
                    }
                }
            });
        }
    }
    
    if (fields.length > 0) {
        selector.value = fields[0];
        updateForecastChart(fields[0]);
    }
}
