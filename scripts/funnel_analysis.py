"""
Funnel Analysis & Drop-Off Detection (Assignment 2.33)
Manufacturing Intelligence Platform (MIP)

This script automates user sign-up funnel analysis.
It performs the following:
1. Data generation (if dataset is missing)
2. Loads and validates the funnel dataset
3. Task 1 & 2: Calculates transition metrics (users lost, drop-off rate, completion rate)
4. Task 3: Creates and saves a visual funnel bar chart to output/funnel_chart.png
5. Task 4: Performs business impact analysis ($100/customer) and ranks bottlenecks
6. Task 5: Runs a simulation for a 10% improvement in the highest-impact bottleneck
7. Exports a comprehensive textual report to output/funnel_analysis.txt
"""

import os
import sys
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
    Generates a synthetic signup funnel dataset if missing.
    Stages: Sign Up -> Email Entered -> Password Created -> Email Verified -> Payment Added -> First Purchase
    """
    print(f"Generating synthetic signup funnel dataset at '{filepath}'...")
    
    stages = [
        '1_Sign Up',
        '2_Email Entered',
        '3_Password Created',
        '4_Email Verified',
        '5_Payment Added',
        '6_First Purchase'
    ]
    
    # Counts are structured to match assignment requirements
    user_counts = [10000, 8500, 7200, 4320, 1728, 1210]
    
    df = pd.DataFrame({
        'stage': stages,
        'user_count': user_counts
    })
    
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"✓ Synthetic funnel dataset created at: {filepath}")
    print("-" * 60)


def load_and_validate_data(filepath):
    """
    Loads daily funnel data, validates schemas, and checks that counts decrease.
    """
    if not os.path.exists(filepath):
        generate_synthetic_data(filepath)
        
    df = pd.read_csv(filepath)
    
    # Validate required columns
    required_cols = ['stage', 'user_count']
    for col in required_cols:
        if col not in df.columns:
            raise ValueError(f"Required column '{col}' is missing.")
            
    # Validate counts are decreasing
    counts = df['user_count'].values
    for i in range(len(counts) - 1):
        if counts[i] < counts[i + 1]:
            raise ValueError(f"Invalid funnel: stage '{df.iloc[i]['stage']}' ({counts[i]}) "
                             f"has fewer users than stage '{df.iloc[i+1]['stage']}' ({counts[i+1]}).")
            
    print(f"Loaded funnel data containing {len(df)} stages.")
    print("-" * 60)
    
    return df


def calculate_funnel_transitions(df):
    """
    Task 1 & 2: Computes users lost, drop-off rate, and completion rate between consecutive stages.
    Identifies the biggest absolute drop and highest drop-off rate.
    """
    print("=== Tasks 1 & 2: Funnel Transitions ===")
    
    transitions = []
    
    for i in range(len(df) - 1):
        prev_stage = df.iloc[i]['stage']
        curr_stage = df.iloc[i + 1]['stage']
        prev_count = df.iloc[i]['user_count']
        curr_count = df.iloc[i + 1]['user_count']
        
        users_lost = int(prev_count - curr_count)
        drop_off_rate = (users_lost / prev_count) * 100
        completion_rate = (curr_count / prev_count) * 100
        
        transitions.append({
            'transition_name': f"{prev_stage} -> {curr_stage}",
            'previous_users': prev_count,
            'current_users': curr_count,
            'users_lost': users_lost,
            'drop_off_rate_pct': round(drop_off_rate, 2),
            'completion_rate_pct': round(completion_rate, 2)
        })
        
    transitions_df = pd.DataFrame(transitions)
    
    # Identify bottlenecks
    biggest_abs_drop_row = transitions_df.loc[transitions_df['users_lost'].idxmax()]
    highest_drop_rate_row = transitions_df.loc[transitions_df['drop_off_rate_pct'].idxmax()]
    
    print("\nTransition Analysis Table:")
    print(transitions_df.to_string(index=False))
    print(f"\nBiggest Absolute Drop   : {biggest_abs_drop_row['transition_name']} (-{biggest_abs_drop_row['users_lost']} users)")
    print(f"Highest Drop-Off Rate   : {highest_drop_rate_row['transition_name']} ({highest_drop_rate_row['drop_off_rate_pct']:.2f}% drop-off)")
    print("-" * 60)
    
    return transitions_df, biggest_abs_drop_row, highest_drop_rate_row


def plot_funnel(df, output_path):
    """
    Task 3: Renders a bar chart showing user count at every stage.
    """
    print("=== Task 3: Funnel Visualization ===")
    
    # Clean stage names for clean visual labels (remove index prefixes if present)
    display_labels = [s.split('_')[-1] if '_' in s else s for s in df['stage']]
    counts = df['user_count'].values
    
    plt.figure(figsize=(10, 6))
    
    # Generate horizontal bar plot to represent funnel flow
    bars = plt.barh(display_labels[::-1], counts[::-1], color='#34495e', alpha=0.9, height=0.6)
    
    # Annotate bars with counts
    for bar in bars:
        width = bar.get_width()
        plt.text(width + 100, bar.get_y() + bar.get_height()/2, f"{int(width):,}", 
                 ha='left', va='center', fontsize=11, fontweight='bold', color='#2c3e50')
        
    # Styling and Labels
    plt.title('Daily Sign-Up Funnel Performance', fontsize=14, fontweight='bold', pad=20)
    plt.xlabel('User Count', fontsize=12)
    plt.ylabel('Funnel Stage', fontsize=12)
    plt.grid(axis='x', linestyle='--', alpha=0.5)
    
    # Adjust limits to make room for annotations
    plt.xlim(0, max(counts) * 1.15)
    plt.tight_layout()
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=150)
    plt.close()
    
    print(f"✓ Funnel bar chart saved to: {output_path}")
    print("-" * 60)


def analyze_business_impact(df, transitions_df):
    """
    Task 4: Computes the financial implications of funnel drop-offs.
    Revenue per customer = $100.
    For each transition, calculates the Expected Downstream Revenue Impact.
    E.g. if we lose users at a stage, the revenue impact is calculated as:
    Revenue Impact = (Users Lost) * (Conversion Rate from Next Stage to Purchase) * $100.
    Ranks the bottlenecks by expected revenue impact.
    """
    print("=== Task 4: Business Impact Analysis ===")
    
    # Total purchases
    final_purchases = df.iloc[-1]['user_count']
    revenue_per_customer = 100.0
    
    impacts = []
    
    for i in range(len(transitions_df)):
        row = transitions_df.iloc[i]
        users_lost = row['users_lost']
        next_stage_index = i + 1
        
        # Next stage users
        next_stage_users = df.iloc[next_stage_index]['user_count']
        
        # Downstream conversion rate from the next stage to final purchase
        # (How likely is a user at the next stage to make a final purchase?)
        downstream_conv_rate = final_purchases / next_stage_users
        
        # Financial impacts
        # 1. Expected Revenue Impact (adjusted by downstream probability)
        expected_revenue_impact = users_lost * downstream_conv_rate * revenue_per_customer
        # 2. Maximum Potential Revenue Impact (if all lost converted, i.e. 100% downstream)
        max_revenue_impact = users_lost * revenue_per_customer
        
        impacts.append({
            'transition_name': row['transition_name'],
            'users_lost': users_lost,
            'downstream_prob_pct': round(downstream_conv_rate * 100, 2),
            'expected_revenue_impact': round(expected_revenue_impact, 2),
            'max_revenue_impact': round(max_revenue_impact, 2)
        })
        
    impacts_df = pd.DataFrame(impacts)
    
    # Rank bottlenecks by expected revenue impact (highest gets rank 1)
    impacts_df['impact_rank'] = impacts_df['expected_revenue_impact'].rank(ascending=False, method='min').astype(int)
    impacts_sorted = impacts_df.sort_values(by='expected_revenue_impact', ascending=False)
    
    highest_impact_row = impacts_sorted.iloc[0]
    
    print("\nBusiness Impact Summary Table (Sorted by Expected Impact):")
    print(impacts_sorted.to_string(index=False))
    print(f"\nHighest-Priority Bottleneck: {highest_impact_row['transition_name']}")
    print(f"  - Users Lost: {highest_impact_row['users_lost']}")
    print(f"  - Expected Downstream Revenue Impact: ${highest_impact_row['expected_revenue_impact']:,.2f}")
    print("-" * 60)
    
    return impacts_sorted, highest_impact_row


def simulate_improvement(df, highest_impact_row):
    """
    Task 5: Simulates the outcome of a 10% completion rate improvement at the highest-impact bottleneck.
    Calculates conversions and revenue increase for:
    - 10% Absolute Improvement (e.g. baseline completion 60% -> 70%)
    - 10% Relative Improvement (e.g. baseline completion 60% -> 66%)
    """
    print("=== Task 5: Bottleneck Optimization Simulation ===")
    
    # Extract bottleneck transition details
    transition = highest_impact_row['transition_name']
    prev_stage_name = transition.split(' -> ')[0]
    next_stage_name = transition.split(' -> ')[1]
    
    # Find indices
    prev_idx = df[df['stage'] == prev_stage_name].index[0]
    next_idx = df[df['stage'] == next_stage_name].index[0]
    
    # Baseline user count at previous stage
    prev_users = df.loc[prev_idx, 'user_count']
    next_users_baseline = df.loc[next_idx, 'user_count']
    
    # Baseline completion rate
    baseline_completion_rate = (next_users_baseline / prev_users)
    
    # Downstream conversion rate from next stage to purchase
    purchase_idx = len(df) - 1
    final_purchases_baseline = df.iloc[-1]['user_count']
    downstream_conv_rate = final_purchases_baseline / next_users_baseline
    
    # --- 1. Absolute Improvement of 10% (+10.0%) ---
    abs_completion_rate_new = baseline_completion_rate + 0.10
    next_users_abs_new = prev_users * abs_completion_rate_new
    abs_purchases_new = next_users_abs_new * downstream_conv_rate
    
    abs_additional_conversions = abs_purchases_new - final_purchases_baseline
    abs_additional_revenue = abs_additional_conversions * 100.0
    
    # --- 2. Relative Improvement of 10% (1.10 * baseline) ---
    rel_completion_rate_new = baseline_completion_rate * 1.10
    next_users_rel_new = prev_users * rel_completion_rate_new
    rel_purchases_new = next_users_rel_new * downstream_conv_rate
    
    rel_additional_conversions = rel_purchases_new - final_purchases_baseline
    rel_additional_revenue = rel_additional_conversions * 100.0
    
    simulation = {
        'bottleneck_stage': transition,
        'prev_stage_users': int(prev_users),
        'next_stage_users': int(next_users_baseline),
        'users_lost': int(prev_users - next_users_baseline),
        'baseline_completion_pct': round(baseline_completion_rate * 100, 2),
        'downstream_conv_pct': round(downstream_conv_rate * 100, 2),
        'baseline_purchases': final_purchases_baseline,
        
        'abs_completion_pct_new': round(abs_completion_rate_new * 100, 2),
        'abs_conversions_new': round(abs_purchases_new, 1),
        'abs_additional_conversions': round(abs_additional_conversions, 1),
        'abs_additional_revenue': round(abs_additional_revenue, 2),
        
        'rel_completion_pct_new': round(rel_completion_rate_new * 100, 2),
        'rel_conversions_new': round(rel_purchases_new, 1),
        'rel_additional_conversions': round(rel_additional_conversions, 1),
        'rel_additional_revenue': round(rel_additional_revenue, 2)
    }
    
    print(f"Simulation of 10% Completion Rate Improvement for '{transition}':")
    print(f"  Baseline Completion Rate: {simulation['baseline_completion_pct']}%")
    print("\n  [Absolute Improvement of +10.0%]")
    print(f"    New Completion Rate: {simulation['abs_completion_pct_new']}%")
    print(f"    Additional Final Purchases: +{simulation['abs_additional_conversions']} users")
    print(f"    Expected Additional Revenue: ${simulation['abs_additional_revenue']:,.2f}")
    
    print("\n  [Relative Improvement of +10.0%]")
    print(f"    New Completion Rate: {simulation['rel_completion_pct_new']}%")
    print(f"    Additional Final Purchases: +{simulation['rel_additional_conversions']} users")
    print(f"    Expected Additional Revenue: ${simulation['rel_additional_revenue']:,.2f}")
    print("-" * 60)
    
    return simulation


def generate_insights_and_report(df, transitions_df, impacts_sorted, simulation, report_path):
    """
    Compiles results into output/funnel_analysis.txt.
    """
    print("=== Compiling Final Funnel Report ===")
    
    # 1. Formatting Stage counts
    stage_counts_str = ""
    for idx, row in df.iterrows():
        stage_counts_str += f"- {row['stage'].split('_')[-1]:<20}: {row['user_count']:,} users\n"
        
    # 2. Formatting transitions table
    transitions_str = f"{'Transition Stage':<45} | {'Prev Users':<10} | {'Curr Users':<10} | {'Users Lost':<10} | {'Drop-Off %':<10} | {'Completion %':<10}\n"
    transitions_str += "-" * 107 + "\n"
    for idx, row in transitions_df.iterrows():
        t_name = row['transition_name'].replace('1_', '').replace('2_', '').replace('3_', '').replace('4_', '').replace('5_', '').replace('6_', '')
        transitions_str += f"{t_name:<45} | {row['previous_users']:<10,} | {row['current_users']:<10,} | {row['users_lost']:<10,} | {row['drop_off_rate_pct']:<10.2f}% | {row['completion_rate_pct']:<10.2f}%\n"
        
    # 3. Formatting impact table
    impacts_str = f"{'Transition Stage':<45} | {'Users Lost':<10} | {'Downstream %':<12} | {'Expected Loss ($)':<18} | {'Max Loss ($)':<12} | {'Rank':<5}\n"
    impacts_str += "-" * 110 + "\n"
    for idx, row in impacts_sorted.iterrows():
        t_name = row['transition_name'].replace('1_', '').replace('2_', '').replace('3_', '').replace('4_', '').replace('5_', '').replace('6_', '')
        impacts_str += f"{t_name:<45} | {row['users_lost']:<10,} | {row['downstream_prob_pct']:<12.2f}% | ${row['expected_revenue_impact']:<16,.2f} | ${row['max_revenue_impact']:<11,.2f} | {row['impact_rank']:<5}\n"

    # Highest impact bottleneck details
    h_impact_transition = simulation['bottleneck_stage'].replace('1_', '').replace('2_', '').replace('3_', '').replace('4_', '').replace('5_', '').replace('6_', '')
    
    report_text = f"""============================================================
USER SIGN-UP FUNNEL ANALYSIS & DROP-OFF REPORT
Manufacturing Intelligence Platform (MIP)
============================================================

1. FUNNEL STAGE USER COUNTS
{stage_counts_str}
2. CONSECUTIVE STAGE TRANSITIONS
{transitions_str}
3. BUSINESS REVENUE IMPACT ANALYSIS (LTV = $100/Customer)
- Expected Revenue Loss represents the downstream likelihood of a user at that
  stage converting to final purchase, multiplying the user loss by that likelihood.
- Maximum Revenue Loss represents the absolute upper bound (if 100% converted).

{impacts_str}
4. HIGHEST-PRIORITY BOTTLENECK ANALYSIS
- Target Funnel Transition: {h_impact_transition}
- Users Lost at Stage      : {simulation['users_lost']:,}
- Baseline Completion Rate : {simulation['baseline_completion_pct']}% (Drop-off Rate: {100 - simulation['baseline_completion_pct']:.2f}%)
- Downstream Purchase Prob : {simulation['downstream_conv_pct']}%
- Expected Revenue Loss    : ${impacts_sorted.iloc[0]['expected_revenue_impact']:,.2f} (Max Loss: ${impacts_sorted.iloc[0]['max_revenue_impact']:,.2f})

5. ROOT CAUSES & STRATEGIC RECOMMENDATIONS
- Observed Friction: A drop-off of {100 - simulation['baseline_completion_pct']:.2f}% indicates high friction at this step.
- Potential Root Causes:
  * For "Password Created -> Email Verified" (40% drop-off): Verification emails are hitting spam/junk folders,
    the verification link template is poorly designed, or verification takes too long to arrive.
  * For "Email Verified -> Payment Added" (60% drop-off): Forcing credit card registration before users can explore
    the platform, lack of regional payment options, or trust/security concerns regarding financial logging.
- Recommended Action:
  * Optimize Verification Flow: Use double opt-in validation systems, ensure clean transactional email IP reputability,
    and add helper text on the dashboard instructing users to check spam/junk folders.
  * Adjust Payment Gateways: Delay credit card verification by implementing a 7-day free trial sandbox, allowing
    users to interact with sample data dashboards before entering credit card information.
- Measurable Success Criteria: Reduce drop-off rate at the bottleneck by at least 15% absolute over the next 30 days.

6. OPTIMIZATION SIMULATION (10% COMPLETION RATE IMPROVEMENT)
If we optimize the {h_impact_transition} stage's completion rate by 10% (from {simulation['baseline_completion_pct']}%):

[A. Absolute Improvement (+10.0% absolute increase to {simulation['abs_completion_pct_new']}%) ]
- New Expected Total Purchases: {simulation['abs_conversions_new']} users (Baseline: {simulation['baseline_purchases']})
- Additional Purchases Generated: +{simulation['abs_additional_conversions']} customers
- Expected Revenue Expansion   : +${simulation['abs_additional_revenue']:,.2f}

[B. Relative Improvement (+10.0% relative increase to {simulation['rel_completion_pct_new']}%) ]
- New Expected Total Purchases: {simulation['rel_conversions_new']} users (Baseline: {simulation['baseline_purchases']})
- Additional Purchases Generated: +{simulation['rel_additional_conversions']} customers
- Expected Revenue Expansion   : +${simulation['rel_additional_revenue']:,.2f}
"""

    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report_text)
        
    print(f"✓ Funnel analysis report written to: {report_path}")
    print("=" * 60)
    print(report_text)


def main():
    """
    Main pipeline execution.
    """
    raw_data_path = os.path.join('data', 'raw', 'user_funnel.csv')
    chart_path = os.path.join('output', 'funnel_chart.png')
    report_path = os.path.join('output', 'funnel_analysis.txt')
    
    # 1. Load/Prep data
    df = load_and_validate_data(raw_data_path)
    
    # 2. Task 1 & 2: Calculate transitions
    transitions_df, biggest_abs_drop, highest_drop_rate = calculate_funnel_transitions(df)
    
    # 3. Task 3: Generate visual chart
    plot_funnel(df, chart_path)
    
    # 4. Task 4: Financial analysis & rank bottlenecks
    impacts_sorted, highest_impact_row = analyze_business_impact(df, transitions_df)
    
    # 5. Task 5: Simulation and recommendations
    simulation = simulate_improvement(df, highest_impact_row)
    
    # 6. Generate report
    generate_insights_and_report(df, transitions_df, impacts_sorted, simulation, report_path)
    
    print("\n✓ SUCCESS: Funnel analysis pipeline completed successfully.")


if __name__ == '__main__':
    main()
