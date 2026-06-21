#!/usr/bin/env python3
"""
Generate comprehensive data tables for Origin plotting.
Creates formatted CSV files ready for Origin import.
"""

import csv
import os

OUTPUT_DIR = "origin_data"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Read the simulation results
def read_csv(filename):
    data = []
    with open(filename, 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)
    return data

# Generate comprehensive Origin data
def generate_origin_tables():
    # Read all data
    basic_data = read_csv("simulation_results/phase1_basic_simulation.csv")

    # ========================================================================
    # Table 1: Full parameter sweep for Origin
    # ========================================================================
    origin_file1 = os.path.join(OUTPUT_DIR, "full_parameter_sweep.csv")
    with open(origin_file1, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['N', 'k', 'p', 'Secrecy_Failure', 'Liveness_Failure',
                         'System_Survival', 'Mean_Compromised', 'Std_Compromised'])

        for row in basic_data:
            writer.writerow([
                row['N'], row['k'], row['p'],
                row['secrecy_failure'], row['liveness_failure'],
                row['system_survival'], row['mean_compromised'],
                row['std_compromised']
            ])

    print(f"Generated: {origin_file1}")

    # ========================================================================
    # Table 2: N vs k matrix for System Survival (p=0.15)
    # ========================================================================
    origin_file2 = os.path.join(OUTPUT_DIR, "survival_matrix_p015.csv")
    with open(origin_file2, 'w', newline='') as f:
        writer = csv.writer(f)

        # Get all N values and k values
        N_values = sorted(set(int(row['N']) for row in basic_data))
        k_values = sorted(set(int(row['k']) for row in basic_data))

        # Header
        header = ['N'] + [f'k={k}' for k in k_values]
        writer.writerow(header)

        for N in N_values:
            row_data = [N]
            for k in k_values:
                # Find matching data
                matching = [r for r in basic_data
                           if int(r['N']) == N and int(r['k']) == k and r['p'] == '0.15']
                if matching:
                    row_data.append(f"{float(matching[0]['system_survival']):.4f}")
                else:
                    row_data.append('')
            writer.writerow(row_data)

    print(f"Generated: {origin_file2}")

    # ========================================================================
    # Table 3: N vs k matrix for System Survival (p=0.25)
    # ========================================================================
    origin_file3 = os.path.join(OUTPUT_DIR, "survival_matrix_p025.csv")
    with open(origin_file3, 'w', newline='') as f:
        writer = csv.writer(f)

        header = ['N'] + [f'k={k}' for k in k_values]
        writer.writerow(header)

        for N in N_values:
            row_data = [N]
            for k in k_values:
                matching = [r for r in basic_data
                           if int(r['N']) == N and int(r['k']) == k and r['p'] == '0.25']
                if matching:
                    row_data.append(f"{float(matching[0]['system_survival']):.4f}")
                else:
                    row_data.append('')
            writer.writerow(row_data)

    print(f"Generated: {origin_file3}")

    # ========================================================================
    # Table 4: N vs k matrix for Secrecy Failure (p=0.15)
    # ========================================================================
    origin_file4 = os.path.join(OUTPUT_DIR, "secrecy_failure_matrix_p015.csv")
    with open(origin_file4, 'w', newline='') as f:
        writer = csv.writer(f)

        header = ['N'] + [f'k={k}' for k in k_values]
        writer.writerow(header)

        for N in N_values:
            row_data = [N]
            for k in k_values:
                matching = [r for r in basic_data
                           if int(r['N']) == N and int(r['k']) == k and r['p'] == '0.15']
                if matching:
                    row_data.append(f"{float(matching[0]['secrecy_failure']):.4f}")
                else:
                    row_data.append('')
            writer.writerow(row_data)

    print(f"Generated: {origin_file4}")

    # ========================================================================
    # Table 5: N vs k matrix for Liveness Failure (p=0.15)
    # ========================================================================
    origin_file5 = os.path.join(OUTPUT_DIR, "liveness_failure_matrix_p015.csv")
    with open(origin_file5, 'w', newline='') as f:
        writer = csv.writer(f)

        header = ['N'] + [f'k={k}' for k in k_values]
        writer.writerow(header)

        for N in N_values:
            row_data = [N]
            for k in k_values:
                matching = [r for r in basic_data
                           if int(r['N']) == N and int(r['k']) == k and r['p'] == '0.15']
                if matching:
                    row_data.append(f"{float(matching[0]['liveness_failure']):.4f}")
                else:
                    row_data.append('')
            writer.writerow(row_data)

    print(f"Generated: {origin_file5}")

    # ========================================================================
    # Table 6: Fixed N=10, k sweep (for line plots)
    # ========================================================================
    origin_file6 = os.path.join(OUTPUT_DIR, "fixed_N10_k_sweep.csv")
    with open(origin_file6, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['k', 'Secrecy_p015', 'Liveness_p015', 'Survival_p015',
                         'Secrecy_p025', 'Liveness_p025', 'Survival_p025'])

        for k in range(1, 11):
            matching_p015 = [r for r in basic_data
                            if int(r['N']) == 10 and int(r['k']) == k and r['p'] == '0.15']
            matching_p025 = [r for r in basic_data
                            if int(r['N']) == 10 and int(r['k']) == k and r['p'] == '0.25']

            row_data = [k]
            if matching_p015:
                row_data.extend([
                    f"{float(matching_p015[0]['secrecy_failure']):.4f}",
                    f"{float(matching_p015[0]['liveness_failure']):.4f}",
                    f"{float(matching_p015[0]['system_survival']):.4f}"
                ])
            else:
                row_data.extend(['', '', ''])

            if matching_p025:
                row_data.extend([
                    f"{float(matching_p025[0]['secrecy_failure']):.4f}",
                    f"{float(matching_p025[0]['liveness_failure']):.4f}",
                    f"{float(matching_p025[0]['system_survival']):.4f}"
                ])
            else:
                row_data.extend(['', '', ''])

            writer.writerow(row_data)

    print(f"Generated: {origin_file6}")

    # ========================================================================
    # Table 7: Fixed N=10, k sweep with standard deviation
    # ========================================================================
    origin_file7 = os.path.join(OUTPUT_DIR, "fixed_N10_k_sweep_with_std.csv")
    with open(origin_file7, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['k', 'Secrecy_p015', 'Secrecy_p015_std',
                         'Liveness_p015', 'Liveness_p015_std',
                         'Survival_p015', 'Survival_p015_std',
                         'Secrecy_p025', 'Secrecy_p025_std',
                         'Liveness_p025', 'Liveness_p025_std',
                         'Survival_p025', 'Survival_p025_std'])

        for k in range(1, 11):
            matching_p015 = [r for r in basic_data
                            if int(r['N']) == 10 and int(r['k']) == k and r['p'] == '0.15']
            matching_p025 = [r for r in basic_data
                            if int(r['N']) == 10 and int(r['k']) == k and r['p'] == '0.25']

            row_data = [k]
            if matching_p015:
                # Calculate standard error from binomial proportion
                n_samples = 100000
                sec = float(matching_p015[0]['secrecy_failure'])
                liv = float(matching_p015[0]['liveness_failure'])
                sur = float(matching_p015[0]['system_survival'])

                sec_std = (sec * (1-sec) / n_samples) ** 0.5
                liv_std = (liv * (1-liv) / n_samples) ** 0.5
                sur_std = (sur * (1-sur) / n_samples) ** 0.5

                row_data.extend([
                    f"{sec:.4f}", f"{sec_std:.4f}",
                    f"{liv:.4f}", f"{liv_std:.4f}",
                    f"{sur:.4f}", f"{sur_std:.4f}"
                ])
            else:
                row_data.extend(['', '', '', '', '', ''])

            if matching_p025:
                n_samples = 100000
                sec = float(matching_p025[0]['secrecy_failure'])
                liv = float(matching_p025[0]['liveness_failure'])
                sur = float(matching_p025[0]['system_survival'])

                sec_std = (sec * (1-sec) / n_samples) ** 0.5
                liv_std = (liv * (1-liv) / n_samples) ** 0.5
                sur_std = (sur * (1-sur) / n_samples) ** 0.5

                row_data.extend([
                    f"{sec:.4f}", f"{sec_std:.4f}",
                    f"{liv:.4f}", f"{liv_std:.4f}",
                    f"{sur:.4f}", f"{sur_std:.4f}"
                ])
            else:
                row_data.extend(['', '', '', '', '', ''])

            writer.writerow(row_data)

    print(f"Generated: {origin_file7}")

    # ========================================================================
    # Table 8: Optimal k analysis
    # ========================================================================
    origin_file8 = os.path.join(OUTPUT_DIR, "optimal_k_analysis.csv")
    with open(origin_file8, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['N', 'Optimal_k_p015', 'Max_Survival_p015',
                         'Optimal_k_p025', 'Max_Survival_p025',
                         'k_ratio_p015', 'k_ratio_p025'])

        for N in range(4, 21):
            matching_p015 = [r for r in basic_data
                            if int(r['N']) == N and r['p'] == '0.15']
            matching_p025 = [r for r in basic_data
                            if int(r['N']) == N and r['p'] == '0.25']

            if matching_p015:
                best_p015 = max(matching_p015, key=lambda x: float(x['system_survival']))
                opt_k_p015 = int(best_p015['k'])
                max_surv_p015 = float(best_p015['system_survival'])
                ratio_p015 = opt_k_p015 / N
            else:
                opt_k_p015 = ''
                max_surv_p015 = ''
                ratio_p015 = ''

            if matching_p025:
                best_p025 = max(matching_p025, key=lambda x: float(x['system_survival']))
                opt_k_p025 = int(best_p025['k'])
                max_surv_p025 = float(best_p025['system_survival'])
                ratio_p025 = opt_k_p025 / N
            else:
                opt_k_p025 = ''
                max_surv_p025 = ''
                ratio_p025 = ''

            writer.writerow([N, opt_k_p015, f"{max_surv_p015:.4f}" if max_surv_p015 else '',
                           opt_k_p025, f"{max_surv_p025:.4f}" if max_surv_p025 else '',
                           f"{ratio_p015:.2f}" if ratio_p015 else '',
                           f"{ratio_p025:.2f}" if ratio_p025 else ''])

    print(f"Generated: {origin_file8}")

    # ========================================================================
    # Table 9: Heatmap data (N vs k, survival rate)
    # ========================================================================
    origin_file9 = os.path.join(OUTPUT_DIR, "heatmap_survival_p015.csv")
    with open(origin_file9, 'w', newline='') as f:
        writer = csv.writer(f)

        # Write in matrix format for heatmap
        header = [''] + [f'k={k}' for k in range(1, 21)]
        writer.writerow(header)

        for N in range(4, 21):
            row_data = [f'N={N}']
            for k in range(1, 21):
                if k <= N:
                    matching = [r for r in basic_data
                               if int(r['N']) == N and int(r['k']) == k and r['p'] == '0.15']
                    if matching:
                        row_data.append(f"{float(matching[0]['system_survival']):.4f}")
                    else:
                        row_data.append('')
                else:
                    row_data.append('')
            writer.writerow(row_data)

    print(f"Generated: {origin_file9}")

    print("\n" + "="*60)
    print("All Origin data files generated successfully!")
    print("="*60)
    print("\nFiles in 'origin_data/':")
    for f in sorted(os.listdir(OUTPUT_DIR)):
        print(f"  - {f}")


if __name__ == "__main__":
    generate_origin_tables()
