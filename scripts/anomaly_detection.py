"""
Anomaly Detection & Risk Identification (Assignment 2.36)
Manufacturing Intelligence Platform (MIP)

This script automates threshold-based and statistical (rolling z-score) anomaly detection.
It performs the following:
1. Data generation (if missing)
2. Loads daily business metrics (revenue, transaction_count, signup_rate)
3. Task 2: Runs threshold-based checks (min/max boundaries)
4. Task 3 & 4: Calculates 30-day historical lookback z-scores and classifies severities
5. Task 5: Exports a CSV audit log to output/anomaly_audit_log.csv
6. Task 6: Renders a line chart with rolling bands and highlights, saved to output/anomaly_revenue_chart.png
7. Task 7: Generates a text findings report to output/anomaly_report.txt
"""

import os
import sys
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Headless plotting
import matplotlib.pyplot as plt

# Ensure standard output supports UTF-8 encoding
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')


def generate_synthetic_data(filepath):
    """
    Generates 60 days of daily business metrics with seeded anomalies.
    """
    print(f"Generating synthetic daily business metrics at '{filepath}'...")
    np.random.seed(42)
    
    dates = pd.date_range(start='2026-05-01', end='2026-06-29')
    n_days = len(dates)
    
    # Baseline normal data
    revenue = np.random.normal(loc=10000.0, scale=1000.0, size=n_days)
    tx_count = np.random.normal(loc=200.0, scale=20.0, size=n_days).astype(int)
    signup_rate = np.random.normal(loc=0.05, scale=0.01, size=n_days)
    
    df = pd.DataFrame({
        'date': dates,
        'revenue': np.round(revenue, 2),
        'transaction_count': tx_count,
        'signup_rate': np.round(signup_rate, 4)
    })
    
    # Introduce targeted anomalies (from day 30 onwards to fit in rolling window)
    # 1. Day 40 (2026-06-10): Revenue spikes to $25,000.00 (Z-score ~ 15.0, CRITICAL, violates Static Max)
    idx_rev_spike = df[df['date'] == '2026-06-10'].index[0]
    df.loc[idx_rev_spike, 'revenue'] = 25000.00
    
    # 2. Day 45 (2026-06-15): Transaction count drops to 140 (Z-score ~ -3.0, CRITICAL, within static bounds)
    idx_tx_drop = df[df['date'] == '2026-06-15'].index[0]
    df.loc[idx_tx_drop, 'transaction_count'] = 140
    
    # 3. Day 50 (2026-06-20): Signup rate drops to 0.025 (Z-score ~ -2.5, HIGH, violates Static Min)
    idx_signup_drop = df[df['date'] == '2026-06-20'].index[0]
    df.loc[idx_signup_drop, 'signup_rate'] = 0.025
    
    # 4. Day 55 (2026-06-25): Revenue drops to $4,500.00 (Z-score ~ -5.5, CRITICAL, violates Static Min)
    idx_rev_drop = df[df['date'] == '2026-06-25'].index[0]
    df.loc[idx_rev_drop, 'revenue'] = 4500.00
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"✓ Synthetic daily metrics created at: {filepath}")
    print("-" * 60)


def load_data(filepath):
    """
    Loads daily business metrics.
    """
    df = pd.read_csv(filepath)
    df['date'] = pd.to_datetime(df['date'])
    return df


def detect_anomalies_pipeline(df, audit_log_path):
    """
    Executes threshold-based and statistical anomaly detection.
    Lookback window is 30 days.
    """
    print("=== Processing Anomaly Detection Pipeline ===")
    
    # 1. Define Static Thresholds (Task 2)
    static_thresholds = {
        'revenue': {'min': 5000.0, 'max': 20000.0},
        'transaction_count': {'min': 100, 'max': 300},
        'signup_rate': {'min': 0.03, 'max': 0.07}
    }
    
    audit_entries = []
    
    # We run analysis day-by-day starting from day 30 (index 30, which has 30 prior records for lookback)
    for t in range(30, len(df)):
        current_row = df.iloc[t]
        current_date = current_row['date']
        
        # Historical baseline window (past 30 days, excluding current day)
        baseline = df.iloc[t-30:t]
        
        for metric in ['revenue', 'transaction_count', 'signup_rate']:
            val = current_row[metric]
            
            # --- A. Static Threshold Check ---
            limits = static_thresholds[metric]
            threshold_violation = False
            threshold_type = None
            if val < limits['min']:
                threshold_violation = True
                threshold_type = 'Min Violation'
            elif val > limits['max']:
                threshold_violation = True
                threshold_type = 'Max Violation'
                
            # --- B. Statistical Z-Score Check (Task 3) ---
            mean_30 = baseline[metric].mean()
            std_30 = baseline[metric].std()
            
            if std_30 > 0:
                z_score = (val - mean_30) / std_30
            else:
                z_score = 0.0
                
            abs_z = abs(z_score)
            
            # Flag if beyond 2 standard deviations
            statistical_anomaly = abs_z > 2.0
            
            if threshold_violation or statistical_anomaly:
                # Classify severity (Task 4)
                if abs_z > 3.0:
                    severity = "CRITICAL"
                elif abs_z > 2.0:
                    severity = "HIGH"
                elif abs_z > 1.5:
                    severity = "MEDIUM"
                else:
                    severity = "LOW"
                    
                # If it's a threshold violation but not statistical (e.g. z-score <= 1.5), default to LOW/MEDIUM
                if not statistical_anomaly and severity == "LOW":
                    severity = "MEDIUM"  # Static threshold violation is at least MEDIUM
                    
                expected_min = mean_30 - 2.0 * std_30
                expected_max = mean_30 + 2.0 * std_30
                
                # Format expected range string
                if metric == 'signup_rate':
                    range_str = f"[{expected_min*100:.2f}%, {expected_max*100:.2f}%]"
                else:
                    range_str = f"[{expected_min:,.2f}, {expected_max:,.2f}]"
                    
                audit_entries.append({
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'anomaly_date': current_date.strftime('%Y-%m-%d'),
                    'metric': metric,
                    'value': round(val, 4),
                    'expected_range': range_str,
                    'z_score': round(z_score, 2),
                    'severity': severity,
                    'investigation_status': 'OPEN',
                    'detection_method': 'Both' if (threshold_violation and statistical_anomaly) else ('Threshold' if threshold_violation else 'Statistical')
                })
                
    audit_df = pd.DataFrame(audit_entries)
    
    # Save audit log (Task 5)
    os.makedirs(os.path.dirname(audit_log_path), exist_ok=True)
    audit_df.to_csv(audit_log_path, index=False)
    print(f"✓ Anomaly audit log saved to: {audit_log_path}")
    print(audit_df.to_string(index=False))
    print("-" * 60)
    
    return audit_df


def plot_revenue_anomalies(df, audit_df, output_path):
    """
    Task 6: Generates a time-series plot showing raw daily revenue, 7-day average,
    expected range, and highlighted anomalies.
    """
    print("=== Task 6: Rendering Anomaly Revenue Chart ===")
    
    # Calculate 7-day rolling average
    df_copy = df.copy()
    df_copy['rolling_7'] = df_copy['revenue'].rolling(window=7, min_periods=1).mean()
    
    # Calculate rolling expected range (mean ± 2 std dev) using a 30-day window
    df_copy['rolling_mean_30'] = df_copy['revenue'].rolling(window=30).mean()
    df_copy['rolling_std_30'] = df_copy['revenue'].rolling(window=30).std()
    
    df_copy['expected_min'] = df_copy['rolling_mean_30'] - 2.0 * df_copy['rolling_std_30']
    df_copy['expected_max'] = df_copy['rolling_mean_30'] + 2.0 * df_copy['rolling_std_30']
    
    plt.figure(figsize=(12, 6))
    
    # Plot raw data, rolling average, and expected band
    plt.plot(df_copy['date'], df_copy['revenue'], label='Daily Revenue', color='#7f8c8d', alpha=0.6, linewidth=1.5)
    plt.plot(df_copy['date'], df_copy['rolling_7'], label='7-Day Rolling Avg', color='#2980b9', linewidth=2)
    
    # Expected band (only plot where valid, i.e., index >= 29)
    valid_band = df_copy.dropna(subset=['expected_min', 'expected_max'])
    plt.fill_between(valid_band['date'], valid_band['expected_min'], valid_band['expected_max'],
                     color='#2ecc71', alpha=0.15, label='Expected Range (±2 Std Dev)')
                     
    # Highlight Revenue anomalies
    rev_anom = audit_df[audit_df['metric'] == 'revenue']
    for idx, row in rev_anom.iterrows():
        a_date = pd.to_datetime(row['anomaly_date'])
        a_val = row['value']
        sev = row['severity']
        
        # Color codes: CRITICAL = red, HIGH = orange, MEDIUM = yellow
        marker_color = '#e74c3c' if sev == 'CRITICAL' else ('#e67e22' if sev == 'HIGH' else '#f1c40f')
        
        plt.scatter(a_date, a_val, color=marker_color, edgecolors='black', s=100, zorder=5)
        plt.text(a_date, a_val + 800, f"{sev}\n${a_val:,.0f}", ha='center', va='bottom',
                 fontsize=9, fontweight='bold', color=marker_color,
                 bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', boxstyle='round,pad=0.2'))
                 
    plt.title('Daily Revenue Anomaly Auditing Timeline (MIP Platform)', fontsize=13, fontweight='bold', pad=15)
    plt.xlabel('Date', fontsize=11)
    plt.ylabel('Revenue ($)', fontsize=11)
    plt.grid(True, linestyle='--', alpha=0.4)
    plt.legend(loc='upper left')
    
    # Set y-limits with padding
    plt.ylim(0, max(df_copy['revenue']) * 1.15)
    plt.tight_layout()
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()
    
    print(f"✓ Revenue anomalies plot saved to: {output_path}")
    print("-" * 60)


def generate_report(audit_df, report_path):
    """
    Task 7: Generates a text summary report in output/anomaly_report.txt.
    """
    print("=== Task 7: Generating Anomaly Summary Report ===")
    
    critical_alerts = audit_df[audit_df['severity'] == 'CRITICAL']
    high_alerts = audit_df[audit_df['severity'] == 'HIGH']
    medium_alerts = audit_df[audit_df['severity'] == 'MEDIUM']
    
    def get_info(date_str, metric_name):
        subset = audit_df[(audit_df['anomaly_date'] == date_str) & (audit_df['metric'] == metric_name)]
        if len(subset) > 0:
            return f"Severity: {subset.iloc[0]['severity']} | Z-Score: {subset.iloc[0]['z_score']}"
        return "N/A"
        
    info_06_10 = get_info('2026-06-10', 'revenue')
    info_06_15 = get_info('2026-06-15', 'transaction_count')
    info_06_20 = get_info('2026-06-20', 'signup_rate')
    info_06_25 = get_info('2026-06-25', 'revenue')
    
    # Format audit records into a clean text table
    table_str = f"{'Date':<12} | {'Metric':<20} | {'Value':<12} | {'Expected Range':<28} | {'Z-Score':<8} | {'Severity':<10} | {'Status':<6}\n"
    table_str += "-" * 107 + "\n"
    for idx, row in audit_df.iterrows():
        val_str = f"{row['value']*100:.2f}%" if row['metric'] == 'signup_rate' else f"{row['value']:,.2f}"
        table_str += f"{row['anomaly_date']:<12} | {row['metric']:<20} | {val_str:<12} | {row['expected_range']:<28} | {row['z_score']:<8} | {row['severity']:<10} | {row['investigation_status']:<6}\n"

    report_text = f"""======================================================================
MIP ANOMALY DETECTION & RISK AUDIT REPORT
======================================================================

1. EXECUTIVE SUMMARY
- Total Detected Alerts: {len(audit_df)}
  * CRITICAL Severity : {len(critical_alerts)}
  * HIGH Severity     : {len(high_alerts)}
  * MEDIUM Severity   : {len(medium_alerts)}
  * LOW Severity      : {len(audit_df[audit_df['severity'] == 'LOW'])}

- Purpose: Monitors key business metrics (Revenue, Transaction Counts, Signup Rates)
  using static thresholds and 30-day lookback statistical standard deviations.

2. DETECTED ALERTS AUDIT LOG
{table_str}

3. DETAILED ANOMALY FINDINGS
- 2026-06-10 (Revenue): Revenue spiked to $25,000.00 ({info_06_10}). Violates static max limit ($20,000.00) and historical deviation bounds.
- 2026-06-15 (Transaction Count): Transaction count dropped to 140 ({info_06_15}). While inside static limits (100-300), this represents a highly abnormal statistical deviation.
- 2026-06-20 (Signup Rate): Signup rate dropped to 2.50% ({info_06_20}). Violates static min limit (3.00%) and is statistically abnormal.
- 2026-06-25 (Revenue): Revenue dropped to $4,500.00 ({info_06_25}). Violates static min limit ($5,000.00) and statistical bounds.

4. BUSINESS INTERPRETATION & RISKS
- The 2026-06-10 revenue spike indicates a potential contract billing duplication or large customer onboarding.
- The 2026-06-15 transaction count drop is critical because it processed normally in static bounds but is highly anomalous historically, indicating silent failures.
- The 2026-06-20 signup drop points to potential marketing campaign exhaustion or signup page DNS latency.
- The 2026-06-25 revenue drop suggests payment processing gateway blackouts or bulk customer contract deactivations.

5. RECOMMENDED ACTIONS
- Action 1: Investigate transaction database logs for 2026-06-10 to confirm whether the $25,000.00 revenue spike is a duplicate charge or a valid transaction.
- Action 2: Audit database connectivity logs for 2026-06-15 to identify why transaction counts fell programmatically despite remaining within static boundaries.
- Action 3: Review frontend error logs and DNS analytics for 2026-06-20 to verify if signup latency caused user sign-up page bounces.
- Action 4: Interface with billing providers to verify if the 2026-06-25 revenue drop was caused by payment processor downtime.
"""

    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
    print(f"✓ Anomaly report written to: {report_path}")
    print(report_text)
    print("=" * 60)


def main():
    raw_data_path = os.path.join('data', 'raw', 'anomaly_metrics.csv')
    audit_log_path = os.path.join('output', 'anomaly_audit_log.csv')
    chart_path = os.path.join('output', 'anomaly_revenue_chart.png')
    report_path = os.path.join('output', 'anomaly_report.txt')
    
    # 1. Load or Generate synthetic metrics data
    if not os.path.exists(raw_data_path):
        generate_synthetic_data(raw_data_path)
    df = load_data(raw_data_path)
    
    # 2. Run detection pipeline
    audit_df = detect_anomalies_pipeline(df, audit_log_path)
    
    # 3. Create chart
    plot_revenue_anomalies(df, audit_df, chart_path)
    
    # 4. Generate text report
    generate_report(audit_df, report_path)
    
    print("\n✓ SUCCESS: Anomaly detection pipeline executed successfully.")


if __name__ == '__main__':
    main()
