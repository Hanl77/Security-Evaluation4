# Monte Carlo Security & Liveness Simulation for Threshold Cryptography

[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

## Overview

This repository contains Monte Carlo simulation code for evaluating the security and liveness properties of a $(k, N)$ threshold cryptography scheme designed for smart vehicle platooning.

The system employs distributed authority nodes (DAs) with threshold secret sharing, where any $k$ or more compromised nodes can reconstruct the master secret. We analyze two failure modes:
- **Secrecy failure**: $X \geq k$ (attacker reaches threshold)
- **Liveness failure**: $X > N-k$ (insufficient honest nodes)

## Features

- Vectorized Monte Carlo simulation using NumPy
- Comprehensive parameter sweep: $N \in [4, 20]$, $k \in [1, N]$
- Two attack scenarios: $p = 0.15$ (moderate) and $p = 0.25$ (strong)
- 100,000 samples per configuration
- Multi-round time evolution simulation
- Optimal threshold selection analysis
- LaTeX table generation for IEEE publications
- Origin-compatible data export

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/threshold-security-simulation.git
cd threshold-security-simulation

# Install dependencies
pip install -r requirements.txt
```

### Run Simulation

```bash
# Run the complete Monte Carlo simulation
python src/monte_carlo_simulation.py

# Generate Origin-compatible data files
python src/generate_origin_data.py
```

### Output

Results are saved in `simulation_results/` and `origin_data/` directories:

| File | Description |
|------|-------------|
| `phase1_basic_simulation.csv` | Core (N, k, p) sweep results |
| `phase2_multi_round_simulation.csv` | Time evolution results |
| `phase3_optimal_k_analysis.csv` | Optimal threshold selection |
| `latex_tables_v3.tex` | LaTeX tables for IEEE paper |
| `security_evaluation_final.tex` | Paper section with tables |

## Results Summary

Key findings from the simulation:

| N | Optimal k* | P_surv (p=0.15) | P_surv (p=0.25) |
|---|------------|-----------------|-----------------|
| 10 | 5 | 0.990 ± 0.0003 | 0.923 ± 0.0008 |
| 15 | 8 | 0.999 ± 0.0001 | 0.983 ± 0.0004 |
| 20 | 10 | 1.000 ± 0.0001 | 0.987 ± 0.0004 |

**Optimal threshold ratio converges to $k^*/N \approx 0.50$ for large $N$.**

## Citation

If you use this code in your research, please cite:

```bibtex
@article{threshold2026,
  title={A Multi-Party Computation Identity-Based Matching Encryption with Non-Repudiable Traceability for Smart Vehicle Platooning},
  author={Han Luo and Menglong Qi and Jie Tian and Jintian Lu},
  journal={IEEE Internet of Things Journal},
  year={2026}
}
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contact

For questions or issues, please open a GitHub issue or contact:
- Jintian Lu: lujd6@mail2.sysu.edu.cn
