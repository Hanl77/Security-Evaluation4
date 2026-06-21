#!/usr/bin/env python3
"""
==========================================================================
Monte Carlo Security & Liveness Simulation for Threshold Cryptography
==========================================================================

Scheme: Multi-Party Computation Identity-Based Matching Encryption
        with Non-Repudiable Traceability for Smart Vehicle Platooning

System Model:
  - N distributed authority nodes (DAs)
  - (k, N) threshold cryptography: any >= k nodes can reconstruct secret
  - Each DA has independent probability p of being compromised per time unit

Failure Modes:
  - Secrecy Failure:     X >= k  (attacker reaches threshold)
  - Liveness Failure:    X > N-k (insufficient honest nodes)
  - System Survival:     X < k AND X <= N-k

Author: AI Assistant
Date: 2026-06-21
==========================================================================
"""

import numpy as np
import csv
import os
import time
from datetime import datetime


# ============================================================================
# Configuration
# ============================================================================

# Parameter space
N_MIN = 4
N_MAX = 20
N_VALUES = list(range(N_MIN, N_MAX + 1))

# Attack probabilities
P_VALUES = [0.15, 0.25]

# Monte Carlo samples per (N, k, p) combination
MC_SAMPLES = 100_000

# Multi-round simulation parameters
MULTI_ROUND_STEPS = 50  # Number of time steps
MULTI_ROUND_RUNS = 10_000  # Number of independent runs

# Output directory
OUTPUT_DIR = "simulation_results"

# Random seed for reproducibility
RANDOM_SEED = 42


# ============================================================================
# Core Simulation Functions
# ============================================================================

def run_basic_simulation(N_values, k_ratio_values, p_values, mc_samples):
    """
    Basic Monte Carlo simulation: sweep (N, k, p) space.

    For each N, test k from 1 to N.
    For each (N, k), test all p values.
    Returns detailed results for each combination.
    """
    print("=" * 70)
    print("PHASE 1: Basic Monte Carlo Simulation")
    print("=" * 70)
    print(f"N range: [{N_MIN}, {N_MAX}]")
    print(f"P values: {p_values}")
    print(f"MC samples per combination: {mc_samples:,}")
    total_combos_per_p = sum(len(range(1, N+1)) for N in N_values)
    print(f"Total combinations: {total_combos_per_p} * {len(p_values)} = {total_combos_per_p * len(p_values)}")
    print()

    results = []
    total_combos = sum(len(range(1, N+1)) for N in N_values) * len(p_values)
    completed = 0
    start_time = time.time()

    for N in N_values:
        for k in range(1, N + 1):
            for p in p_values:
                # Vectorized simulation: generate all samples at once
                # X ~ Binomial(N, p)
                X = np.random.binomial(N, p, size=mc_samples)

                # Calculate failure probabilities
                secrecy_failure = np.mean(X >= k)
                liveness_failure = np.mean(X > N - k)
                system_survival = np.mean((X < k) & (X <= N - k))

                # Additional statistics
                mean_compromised = np.mean(X)
                std_compromised = np.std(X)
                max_compromised = np.max(X)
                min_compromised = np.min(X)

                # Percentiles
                percentiles = np.percentile(X, [25, 50, 75, 90, 95, 99])

                results.append({
                    'N': N,
                    'k': k,
                    'p': p,
                    'secrecy_failure': secrecy_failure,
                    'liveness_failure': liveness_failure,
                    'system_survival': system_survival,
                    'mean_compromised': mean_compromised,
                    'std_compromised': std_compromised,
                    'min_compromised': min_compromised,
                    'max_compromised': max_compromised,
                    'percentile_25': percentiles[0],
                    'percentile_50': percentiles[1],
                    'percentile_75': percentiles[2],
                    'percentile_90': percentiles[3],
                    'percentile_95': percentiles[4],
                    'percentile_99': percentiles[5],
                    'mc_samples': mc_samples
                })

                completed += 1
                if completed % 50 == 0:
                    elapsed = time.time() - start_time
                    progress = completed / total_combos * 100
                    print(f"  Progress: {progress:.1f}% ({completed}/{total_combos}) - "
                          f"Elapsed: {elapsed:.1f}s")

    elapsed = time.time() - start_time
    print(f"\nPhase 1 completed in {elapsed:.2f}s")
    print(f"Total data points: {len(results)}")
    return results


def run_multi_round_simulation(N_values, p_values, steps, runs):
    """
    Multi-round simulation: track system state over time.

    Models the scenario where compromised nodes accumulate over time.
    Each round, each surviving honest node has probability p of being compromised.
    """
    print("\n" + "=" * 70)
    print("PHASE 2: Multi-Round Simulation")
    print("=" * 70)
    print(f"Time steps: {steps}")
    print(f"Independent runs: {runs:,}")
    print()

    results = []
    start_time = time.time()

    for N in N_values:
        for p in p_values:
            # For each N and p, find optimal k and simulate
            # Track: time to secrecy failure, time to liveness failure

            # Initialize: all nodes honest
            # State matrix: runs x steps, storing number of compromised nodes
            compromised = np.zeros((runs, steps), dtype=np.int32)

            for t in range(steps):
                if t == 0:
                    # First round: each node compromised with prob p
                    compromised[:, t] = np.random.binomial(N, p, size=runs)
                else:
                    # Subsequent rounds: previously compromised stay compromised
                    # Remaining honest nodes can be newly compromised
                    honest = N - compromised[:, t-1]
                    new_compromised = np.random.binomial(
                        np.maximum(honest, 0), p, size=runs
                    )
                    compromised[:, t] = compromised[:, t-1] + new_compromised

            # For each k, calculate metrics
            for k in range(1, N + 1):
                # Time to secrecy failure (first t where X >= k)
                secrecy_mask = compromised >= k
                # Find first True in each row
                secrecy_failure_time = np.full(runs, steps + 1, dtype=np.int32)
                for t in range(steps):
                    newly_failed = secrecy_mask[:, t] & (secrecy_failure_time == steps + 1)
                    secrecy_failure_time[newly_failed] = t + 1

                # Time to liveness failure (first t where X > N - k)
                liveness_mask = compromised > N - k
                liveness_failure_time = np.full(runs, steps + 1, dtype=np.int32)
                for t in range(steps):
                    newly_failed = liveness_mask[:, t] & (liveness_failure_time == steps + 1)
                    liveness_failure_time[newly_failed] = t + 1

                # Overall failure time (min of both)
                overall_failure_time = np.minimum(secrecy_failure_time, liveness_failure_time)

                # Survival rate at each time step
                survival_rate = np.mean(
                    (compromised < k) & (compromised <= N - k), axis=0
                )

                # Expected time to failure (for those that failed)
                failed_mask = overall_failure_time <= steps
                if np.any(failed_mask):
                    mean_failure_time = np.mean(overall_failure_time[failed_mask])
                    median_failure_time = np.median(overall_failure_time[failed_mask])
                else:
                    mean_failure_time = steps + 1
                    median_failure_time = steps + 1

                # Probability of survival through all steps
                final_survival_rate = survival_rate[-1]

                results.append({
                    'N': N,
                    'k': k,
                    'p': p,
                    'steps': steps,
                    'runs': runs,
                    'mean_failure_time': mean_failure_time,
                    'median_failure_time': median_failure_time,
                    'final_survival_rate': final_survival_rate,
                    'survival_at_step_10': survival_rate[9] if steps >= 10 else None,
                    'survival_at_step_20': survival_rate[19] if steps >= 20 else None,
                    'survival_at_step_30': survival_rate[29] if steps >= 30 else None,
                    'secrecy_failure_prob': np.mean(secrecy_failure_time <= steps),
                    'liveness_failure_prob': np.mean(liveness_failure_time <= steps),
                    'mean_compromised_final': np.mean(compromised[:, -1]),
                    'std_compromised_final': np.std(compromised[:, -1]),
                })

            print(f"  N={N:2d}, p={p:.2f} - Completed")

    elapsed = time.time() - start_time
    print(f"\nPhase 2 completed in {elapsed:.2f}s")
    print(f"Total data points: {len(results)}")
    return results


def find_optimal_k(basic_results):
    """
    For each (N, p), find the optimal k that maximizes system survival.
    Also find the k that balances secrecy and liveness.
    """
    print("\n" + "=" * 70)
    print("PHASE 3: Optimal k Analysis")
    print("=" * 70)

    optimal_results = []

    for N in N_VALUES:
        for p in P_VALUES:
            # Filter results for this N and p
            filtered = [r for r in basic_results if r['N'] == N and r['p'] == p]

            # Find k with maximum survival rate
            best_survival = max(filtered, key=lambda x: x['system_survival'])

            # Find k where secrecy_failure ≈ liveness_failure (balanced)
            min_diff = float('inf')
            balanced_k = None
            for r in filtered:
                diff = abs(r['secrecy_failure'] - r['liveness_failure'])
                if diff < min_diff:
                    min_diff = diff
                    balanced_k = r

            # Calculate security margin: k - 1 (max tolerable compromised)
            # Liveness margin: N - k (max tolerable offline)
            for r in filtered:
                r['security_margin'] = r['k'] - 1
                r['liveness_margin'] = r['N'] - r['k']
                r['margin_ratio'] = r['security_margin'] / r['N']

            optimal_results.append({
                'N': N,
                'p': p,
                'optimal_k_survival': best_survival['k'],
                'max_survival_rate': best_survival['system_survival'],
                'optimal_k_balanced': balanced_k['k'] if balanced_k else None,
                'balanced_secrecy_failure': balanced_k['secrecy_failure'] if balanced_k else None,
                'balanced_liveness_failure': balanced_k['liveness_failure'] if balanced_k else None,
                'security_margin': best_survival['security_margin'],
                'liveness_margin': best_survival['liveness_margin'],
                'margin_ratio': best_survival['margin_ratio'],
                'best_k_secrecy_failure': best_survival['secrecy_failure'],
                'best_k_liveness_failure': best_survival['liveness_failure'],
            })

            print(f"  N={N:2d}, p={p:.2f}: "
                  f"Optimal k={best_survival['k']} "
                  f"(survival={best_survival['system_survival']:.4f}), "
                  f"Balanced k={balanced_k['k'] if balanced_k else 'N/A'}")

    print(f"\nPhase 3 completed")
    return optimal_results


def run_sensitivity_analysis(N_fixed=10, p_range=None, mc_samples=50_000):
    """
    Sensitivity analysis: how does survival rate change with p?
    Fixed N, sweep p from 0.05 to 0.50.
    """
    print("\n" + "=" * 70)
    print("PHASE 4: Sensitivity Analysis")
    print("=" * 70)

    if p_range is None:
        p_range = np.arange(0.05, 0.55, 0.05)

    results = []
    start_time = time.time()

    for p in p_range:
        for k in range(1, N_fixed + 1):
            X = np.random.binomial(N_fixed, p, size=mc_samples)

            secrecy_failure = np.mean(X >= k)
            liveness_failure = np.mean(X > N_fixed - k)
            system_survival = np.mean((X < k) & (X <= N_fixed - k))

            results.append({
                'N': N_fixed,
                'k': k,
                'p': round(p, 2),
                'secrecy_failure': secrecy_failure,
                'liveness_failure': liveness_failure,
                'system_survival': system_survival,
            })

    elapsed = time.time() - start_time
    print(f"  N fixed at {N_fixed}")
    print(f"  P range: [{p_range[0]:.2f}, {p_range[-1]:.2f}]")
    print(f"  Total data points: {len(results)}")
    print(f"  Completed in {elapsed:.2f}s")

    return results


def run_threshold_comparison(N_values=None, p=0.20, mc_samples=50_000):
    """
    Compare different threshold ratios (k/N) across system sizes.
    Fixed p, sweep N and k/N ratio.
    """
    print("\n" + "=" * 70)
    print("PHASE 5: Threshold Ratio Comparison")
    print("=" * 70)

    if N_values is None:
        N_values = [6, 10, 14, 18]

    ratios = [0.3, 0.4, 0.5, 0.6, 0.7, 0.8]
    results = []

    for N in N_values:
        for ratio in ratios:
            k = max(1, int(N * ratio))

            X = np.random.binomial(N, p, size=mc_samples)

            secrecy_failure = np.mean(X >= k)
            liveness_failure = np.mean(X > N - k)
            system_survival = np.mean((X < k) & (X <= N - k))

            results.append({
                'N': N,
                'k': k,
                'k_ratio': ratio,
                'p': p,
                'secrecy_failure': secrecy_failure,
                'liveness_failure': liveness_failure,
                'system_survival': system_survival,
                'security_margin': k - 1,
                'liveness_margin': N - k,
            })

        print(f"  N={N:2d} - Completed")

    print(f"\nTotal data points: {len(results)}")
    return results


# ============================================================================
# Data Export Functions
# ============================================================================

def export_to_csv(data, filename, output_dir):
    """Export list of dicts to CSV file."""
    if not data:
        return

    filepath = os.path.join(output_dir, filename)
    keys = data[0].keys()

    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        writer.writerows(data)

    print(f"  Exported: {filepath} ({len(data)} rows)")


def generate_latex_tables(basic_results, optimal_results, output_dir):
    """Generate LaTeX tables for direct inclusion in paper."""

    # Table 1: Secrecy Failure Probability for different (N, k, p)
    latex_content = []
    latex_content.append("% Table 1: Secrecy Failure Probability")
    latex_content.append("\\begin{table}[htbp]")
    latex_content.append("\\centering")
    latex_content.append("\\caption{Secrecy Failure Probability $P_{\\mathrm{sec}}(N, k, p)$}")
    latex_content.append("\\label{tab:secrecy_failure}")
    latex_content.append("\\begin{tabular}{c|cccccc}")
    latex_content.append("\\toprule")

    for p in P_VALUES:
        latex_content.append(f"\\multicolumn{{7}}{{c}}{{\\textbf{{p = {p}}}}} \\\\")
        latex_content.append("$N$ & $k=2$ & $k=3$ & $k=4$ & $k=5$ & $k=6$ & $k=7$ \\\\")
        latex_content.append("\\midrule")

        for N in [6, 10, 14, 18]:
            row = f"${N}$"
            for k in range(2, 8):
                matching = [r for r in basic_results
                           if r['N'] == N and r['k'] == k and r['p'] == p]
                if matching:
                    val = matching[0]['secrecy_failure']
                    row += f" & {val:.4f}"
                else:
                    row += " & -"
            row += " \\\\"
            latex_content.append(row)

        latex_content.append("\\midrule")

    latex_content.append("\\bottomrule")
    latex_content.append("\\end{tabular}")
    latex_content.append("\\end{table}")
    latex_content.append("")

    # Table 2: System Survival Rate
    latex_content.append("% Table 2: System Survival Rate")
    latex_content.append("\\begin{table}[htbp]")
    latex_content.append("\\centering")
    latex_content.append("\\caption{System Survival Rate $P_{\\mathrm{surv}}(N, k, p)$}")
    latex_content.append("\\label{tab:system_survival}")
    latex_content.append("\\begin{tabular}{c|cccccc}")
    latex_content.append("\\toprule")

    for p in P_VALUES:
        latex_content.append(f"\\multicolumn{{7}}{{c}}{{\\textbf{{p = {p}}}}} \\\\")
        latex_content.append("$N$ & $k=2$ & $k=3$ & $k=4$ & $k=5$ & $k=6$ & $k=7$ \\\\")
        latex_content.append("\\midrule")

        for N in [6, 10, 14, 18]:
            row = f"${N}$"
            for k in range(2, 8):
                matching = [r for r in basic_results
                           if r['N'] == N and r['k'] == k and r['p'] == p]
                if matching:
                    val = matching[0]['system_survival']
                    row += f" & {val:.4f}"
                else:
                    row += " & -"
            row += " \\\\"
            latex_content.append(row)

        latex_content.append("\\midrule")

    latex_content.append("\\bottomrule")
    latex_content.append("\\end{tabular}")
    latex_content.append("\\end{table}")
    latex_content.append("")

    # Table 3: Optimal k for each N and p
    latex_content.append("% Table 3: Optimal Threshold Selection")
    latex_content.append("\\begin{table}[htbp]")
    latex_content.append("\\centering")
    latex_content.append("\\caption{Optimal Threshold $k^*$ for Maximum System Survival}")
    latex_content.append("\\label{tab:optimal_k}")
    latex_content.append("\\begin{tabular}{c|cc|cc|cc}")
    latex_content.append("\\toprule")
    latex_content.append(" & \\multicolumn{2}{c|}{$p=0.15$} & \\multicolumn{2}{c|}{$p=0.25$} & \\multicolumn{2}{c}{$p=0.20$} \\\\")
    latex_content.append("$N$ & $k^*$ & $P_{\\mathrm{surv}}$ & $k^*$ & $P_{\\mathrm{surv}}$ & $k^*$ & $P_{\\mathrm{surv}}$ \\\\")
    latex_content.append("\\midrule")

    for N in N_VALUES:
        row = f"${N}$"
        for p in P_VALUES:
            matching = [r for r in optimal_results
                       if r['N'] == N and r['p'] == p]
            if matching:
                row += f" & {matching[0]['optimal_k_survival']} & {matching[0]['max_survival_rate']:.4f}"
            else:
                row += " & - & -"
        row += " \\\\"
        latex_content.append(row)

    latex_content.append("\\bottomrule")
    latex_content.append("\\end{tabular}")
    latex_content.append("\\end{table}")

    # Write to file
    latex_path = os.path.join(output_dir, "latex_tables.tex")
    with open(latex_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(latex_content))

    print(f"  LaTeX tables exported: {latex_path}")


def generate_summary_statistics(basic_results, output_dir):
    """Generate summary statistics file."""
    summary_lines = []
    summary_lines.append("=" * 70)
    summary_lines.append("MONTE CARLO SIMULATION SUMMARY STATISTICS")
    summary_lines.append("=" * 70)
    summary_lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    summary_lines.append(f"Random Seed: {RANDOM_SEED}")
    summary_lines.append(f"MC Samples per combination: {MC_SAMPLES:,}")
    summary_lines.append("")

    for p in P_VALUES:
        summary_lines.append("-" * 70)
        summary_lines.append(f"Attack Probability p = {p}")
        summary_lines.append("-" * 70)
        summary_lines.append("")

        # Find optimal k for each N
        for N in N_VALUES:
            filtered = [r for r in basic_results if r['N'] == N and r['p'] == p]

            # Best k for survival
            best = max(filtered, key=lambda x: x['system_survival'])

            # Worst case (k=1)
            worst = [r for r in filtered if r['k'] == 1][0]

            summary_lines.append(f"N = {N:2d}:")
            summary_lines.append(f"  Optimal k = {best['k']} "
                               f"(survival rate = {best['system_survival']:.4f})")
            summary_lines.append(f"    Secrecy failure:   {best['secrecy_failure']:.4f}")
            summary_lines.append(f"    Liveness failure:  {best['liveness_failure']:.4f}")
            summary_lines.append(f"    Security margin:   {best['security_margin']} nodes")
            summary_lines.append(f"    Liveness margin:   {best['liveness_margin']} nodes")
            summary_lines.append(f"  Worst case (k=1):")
            summary_lines.append(f"    Secrecy failure:   {worst['secrecy_failure']:.4f}")
            summary_lines.append(f"    Liveness failure:  {worst['liveness_failure']:.4f}")
            summary_lines.append("")

    # Write to file
    summary_path = os.path.join(output_dir, "summary_statistics.txt")
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(summary_lines))

    print(f"  Summary statistics exported: {summary_path}")


# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Main execution function."""
    print("=" * 70)
    print("MONTE CARLO SECURITY & LIVENESS SIMULATION")
    print("Threshold Cryptography for Smart Vehicle Platooning")
    print("=" * 70)
    print(f"Start time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Random seed: {RANDOM_SEED}")
    print()

    # Set random seed
    np.random.seed(RANDOM_SEED)

    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    print(f"Output directory: {OUTPUT_DIR}")
    print()

    # =========================================================================
    # Phase 1: Basic Monte Carlo Simulation
    # =========================================================================
    basic_results = run_basic_simulation(
        N_values=N_VALUES,
        k_ratio_values=None,  # k ranges from 1 to N
        p_values=P_VALUES,
        mc_samples=MC_SAMPLES
    )
    export_to_csv(basic_results, "phase1_basic_simulation.csv", OUTPUT_DIR)

    # =========================================================================
    # Phase 2: Multi-Round Simulation
    # =========================================================================
    multi_round_results = run_multi_round_simulation(
        N_values=N_VALUES,
        p_values=P_VALUES,
        steps=MULTI_ROUND_STEPS,
        runs=MULTI_ROUND_RUNS
    )
    export_to_csv(multi_round_results, "phase2_multi_round_simulation.csv", OUTPUT_DIR)

    # =========================================================================
    # Phase 3: Optimal k Analysis
    # =========================================================================
    optimal_results = find_optimal_k(basic_results)
    export_to_csv(optimal_results, "phase3_optimal_k_analysis.csv", OUTPUT_DIR)

    # =========================================================================
    # Phase 4: Sensitivity Analysis
    # =========================================================================
    sensitivity_results = run_sensitivity_analysis(
        N_fixed=10,
        p_range=np.arange(0.05, 0.55, 0.05),
        mc_samples=50_000
    )
    export_to_csv(sensitivity_results, "phase4_sensitivity_analysis.csv", OUTPUT_DIR)

    # =========================================================================
    # Phase 5: Threshold Ratio Comparison
    # =========================================================================
    threshold_results = run_threshold_comparison(
        N_values=[6, 10, 14, 18],
        p=0.20,
        mc_samples=50_000
    )
    export_to_csv(threshold_results, "phase5_threshold_comparison.csv", OUTPUT_DIR)

    # =========================================================================
    # Generate LaTeX Tables and Summary
    # =========================================================================
    print("\n" + "=" * 70)
    print("GENERATING OUTPUT FILES")
    print("=" * 70)

    generate_latex_tables(basic_results, optimal_results, OUTPUT_DIR)
    generate_summary_statistics(basic_results, OUTPUT_DIR)

    # =========================================================================
    # Final Summary
    # =========================================================================
    print("\n" + "=" * 70)
    print("SIMULATION COMPLETE")
    print("=" * 70)
    print(f"End time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"\nOutput files in '{OUTPUT_DIR}/':")
    print("  1. phase1_basic_simulation.csv - Core (N, k, p) sweep results")
    print("  2. phase2_multi_round_simulation.csv - Time evolution results")
    print("  3. phase3_optimal_k_analysis.csv - Optimal threshold selection")
    print("  4. phase4_sensitivity_analysis.csv - Parameter sensitivity")
    print("  5. phase5_threshold_comparison.csv - Threshold ratio comparison")
    print("  6. latex_tables.tex - Ready-to-use LaTeX tables")
    print("  7. summary_statistics.txt - Human-readable summary")
    print()
    print("Total data points generated:")
    print(f"  Phase 1: {len(basic_results):,}")
    print(f"  Phase 2: {len(multi_round_results):,}")
    print(f"  Phase 3: {len(optimal_results):,}")
    print(f"  Phase 4: {len(sensitivity_results):,}")
    print(f"  Phase 5: {len(threshold_results):,}")
    print(f"  TOTAL: {len(basic_results) + len(multi_round_results) + len(optimal_results) + len(sensitivity_results) + len(threshold_results):,}")


if __name__ == "__main__":
    main()
