# FedSemGNN

**A scalable, semantic-aware federated RL framework for efficient 6G edge orchestration**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

FedSemGNN is a simulation codebase for service placement on 6G edge infrastructure. It combines graph-based topology encoding, continual semantic learning, and federated reinforcement-learning components on top of [EdgeSimPy](https://github.com/EdgeSimPy/EdgeSimPy), and includes five baseline algorithms, experiment runners, and plotting tools.

## Contents

- [Features](#features)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Command-line options](#command-line-options)
- [Algorithms](#algorithms)
- [Configuration](#configuration)
- [Datasets](#datasets)
- [Experiments and figures](#experiments-and-figures)
- [Output metrics](#output-metrics)
- [Repository structure](#repository-structure)
- [Implementation notes](#implementation-notes)
- [Tests](#tests)
- [Citation](#citation)
- [License](#license)

## Features

- **Topology encoding:** a two-layer graph neural network that embeds edge-server state and connectivity.
- **Continual semantic learning:** an online service encoder regularized with elastic weight consolidation (EWC).
- **Federated learning utilities:** PPO agents, intra- and inter-cluster synchronization, update compression, and noise injection.
- **Edge system models:** user mobility, fault tolerance, and analytical power and energy models.
- **Scalable topologies:** generated random-regular, random, and small-world networks of configurable size.

## Installation

Tested with Python 3.13, PyTorch 2.9.0, PyTorch Geometric 2.6.1, and EdgeSimPy 1.1.0.

**1. Clone the repository and create an environment**

```bash
git clone https://github.com/qaisermuhammad/fedsemgnn.git
cd fedsemgnn
python -m venv .venv
```

Activate it with `.\.venv\Scripts\Activate.ps1` on Windows PowerShell, or `source .venv/bin/activate` on Linux and macOS.

**2. Install the dependencies**

```bash
python -m pip install torch==2.9.0 torch-geometric==2.6.1
python -m pip install numpy pandas scipy scikit-learn networkx matplotlib seaborn tqdm tenacity psutil pytest "mesa>=1.0,<2.0" msgpack
python -m pip install --no-deps git+https://github.com/EdgeSimPy/EdgeSimPy.git@v1.1.0
```

EdgeSimPy is installed from GitHub because it is not published on PyPI. `--no-deps` avoids its pin to an older NetworkX release. Use these commands rather than `requirements.txt`, which contains entries that pip cannot resolve (`edge-sim-py` and `gym>=0.27.0`).

**3. Patch EdgeSimPy**

EdgeSimPy 1.1.0 needs two small guards to run these workloads. Without them, simulations stop after the first step with an `IndexError` or `KeyError`. Locate the installed package:

```bash
python -c "import edge_sim_py; print(edge_sim_py.__path__[0])"
```

In `components/user.py`, inside `User.step()`, add the first two lines below:

```python
            if str(app.id) not in self.access_patterns or not self.access_patterns[str(app.id)].history:
                continue
            last_access = self.access_patterns[str(app.id)].history[-1]
```

In `components/edge_server.py`, inside `EdgeServer.step()`, add the first two lines below:

```python
            if not registries_with_layer:
                continue
            registry = registries_with_layer[0]["object"]
```

Some diagram scripts in `visualizations/generators/` also require the `graphviz` Python package and the Graphviz executable.

## Quick start

Run all commands from the repository root.

```bash
# FedSemGNN on a generated 6-server topology
python main.py --algorithm FedSemGNN --steps 5 --override-num-nodes 6 --use-generated-topology --topology-mode random --topology-degree 4

# FedSemGNN on a generated 100-server topology
python main.py --algorithm FedSemGNN --steps 20 --override-num-nodes 100 --use-generated-topology --topology-mode random --topology-degree 8

# All six algorithms in sequence
python main.py --steps 5 --override-num-nodes 6 --use-generated-topology --topology-mode random --topology-degree 4
```

Metrics are written to `results/<algorithm>_metrics.csv`. Each run overwrites the previous file for that algorithm, so copy results you want to keep.

> **Setting the network size:** use `--override-num-nodes` together with `--use-generated-topology`. Without the second flag, the default dataset is loaded at its own size (1,002 servers). The `Num_Nodes` column records the size used.

## Command-line options

| Option | Default | Description |
| --- | --- | --- |
| `--algorithm` | all | `FedSemGNN`, `FlatFedPPO`, `CentralizedPPO`, `HierFedPPO`, `HSQF`, or `RandomPlacement` |
| `--steps` | `1000` | Number of simulation steps |
| `--override-num-nodes` | `1000` | Number of edge servers in a generated topology |
| `--use-generated-topology` | off | Generate a topology instead of loading the dataset |
| `--topology-mode` | `ring` | `ring` (random regular graph), `random`, or `smallworld` |
| `--topology-degree` | `4` | Connectivity of the generated topology |
| `--config-override` | none | Path to a JSON file of hyperparameter overrides |
| `--6g-edge-mode` | off | Enable the 6G edge power model |
| `--edge-server-load` | `0.7` | Load factor for the power model, from 0.0 to 1.0 |
| `--deployment-scenario` | none | Scenario label: `smart_city`, `metropolitan`, or `national` |
| `--power-model-config` | none | Path to a custom power-model configuration |
| `--research-output-dir` | `results/6g_research` | Output directory for 6G edge mode |
| `--tune` | off | Run the built-in hyperparameter grid |

`--encoder` is accepted but currently has no effect. Run `python main.py --help` for the full list. `main.py` exits with status 0 even when an algorithm fails, so check the console output for `run failed`.

## Algorithms

| Name | Source | Output file |
| --- | --- | --- |
| `FedSemGNN` | [FedSemGNN.py](src/algorithms/FedSemGNN.py) | `fedsemgnn_metrics.csv` |
| `FlatFedPPO` | [flat_fedppo.py](src/algorithms/flat_fedppo.py) | `flat_fedppo_metrics.csv` |
| `CentralizedPPO` | [centralized_ppo.py](src/algorithms/centralized_ppo.py) | `centralized_ppo_metrics.csv` |
| `HierFedPPO` | [hier_fedppo.py](src/algorithms/hier_fedppo.py) | `hier_fedppo_metrics.csv` |
| `HSQF` | [hsqf.py](src/algorithms/hsqf.py) | `hsqf_metrics.csv` |
| `RandomPlacement` | [random_place.py](src/algorithms/random_place.py) | `random_place_metrics.csv` |

## Configuration

Defaults are defined in [src/core/config.py](src/core/config.py):

| Setting | Default |
| --- | --- |
| Simulation input | `workloads/scale_1000_nodes_connected.json` |
| PPO learning rate / clipping / entropy / epochs | `0.001` / `0.2` / `0.01` / `4` |
| Intra-cluster / inter-cluster sync interval | `10` / `50` steps |
| Clusters | `10` |
| Semantic dimension / match threshold | `16` / `0.3` |
| Noise scale / gradient clip norm | `1.0` / `0.5` |

To override FedSemGNN settings for a run, create a JSON file such as `config_override.json`:

```json
{
  "semantic_match_threshold": 0.3,
  "ewc_lambda": 0.4,
  "online_lr": 0.0001,
  "semantic_dim": 16,
  "sync_interval": 10,
  "inter_sync": 50,
  "buffer_capacity": 20000
}
```

```bash
python main.py --algorithm FedSemGNN --steps 5 --override-num-nodes 6 --use-generated-topology --config-override config_override.json
```

## Datasets

| File | Edge servers | Services | Users |
| --- | ---: | ---: | ---: |
| [dataset.json](workloads/dataset.json) | 600 | 600 | 600 |
| [scale_1000_nodes.json](workloads/scale_1000_nodes.json) | 1,002 | 1,002 | 1,002 |
| [scale_1000_nodes_connected.json](workloads/scale_1000_nodes_connected.json) (default) | 1,002 | 1,002 | 1,002 |

Generated topologies are saved next to the input dataset as `*.tmp_topo.json`; the original file is not modified. Some scripts in [tools/](tools/) repair datasets in place, so back up your data before using them.

## Experiments and figures

| Command | Purpose | Output |
| --- | --- | --- |
| `python experiments/run_multi_trial.py` | Five trials per algorithm, 1,000 steps each | `results/multi_trial/` |
| `python experiments/run_scalability.py` | FedSemGNN at increasing network sizes | `results/scalability/` |
| `python experiments/run_parameter_sensitivity.py` | Hyperparameter sweeps | `results/sensitivity/` |
| `python experiments/run_comprehensive.py` | Combined comparison, scalability, and sensitivity suite | `results/` |

These runners can take hours at their default settings. A small sensitivity sweep on the default dataset:

```bash
python experiments/run_parameter_sensitivity.py --steps 1 --tau 0.1,0.3 --ewc none --trials 1
```

To plot the metrics in `results/`, add `scripts/data` to the Python path and run the graph generator. It clears existing images in `graphs/` first.

```bash
# Linux/macOS
PYTHONPATH=scripts/data python scripts/graphs/generate_all_graphs.py
```

```powershell
# Windows PowerShell
$env:PYTHONPATH = "scripts/data"; python scripts/graphs/generate_all_graphs.py
```

Some plotting scripts contain embedded or illustrative values. Check a script's data source before using its figures.

## Output metrics

| Column | Meaning |
| --- | --- |
| `Step` | Simulation step |
| `Reward` | Step reward |
| `Latency_ms` | Modeled latency from service CPU demand and server capacity |
| `Fidelity_pct` | Share of placements that meet the semantic similarity threshold |
| `Power_W` | Modeled infrastructure power |
| `Migrations` | Ongoing service migrations, summed over servers |
| `Bytes_step_MB`, `Bytes_cum_MB` | Estimated synchronization traffic, per step and cumulative |
| `Num_Nodes` | Number of edge servers |

## Repository structure

```text
├── main.py                 Command-line entry point
├── requirements.txt        Dependency list (see Installation)
├── src/
│   ├── algorithms/         FedSemGNN, PPO, and baselines
│   ├── core/               Configuration, semantic learning, federation, fault tolerance, energy
│   ├── mobility/           Mobility tracking and analysis
│   ├── power_model/        6G edge power model
│   └── utils/              Encoders, graph and semantic helpers, metrics export
├── experiments/            Multi-trial, scalability, and sensitivity runners
├── scripts/                Analysis, plotting, batch, and profiling scripts
├── tools/                  Topology generation and dataset utilities
├── workloads/              Input datasets
├── visualizations/         Plots and architecture diagrams
├── tests/                  Component and integration tests
└── ACCEPTEDMANUSCRIPT/     Accepted manuscript
```

`results/`, `logs/`, and `graphs/` are created locally and are not tracked by Git.

## Implementation notes

- **Placement policy:** the `FedSemGNN` entry point places services by cosine similarity between graph and semantic embeddings. It does not train a PPO policy. The PPO and federation modules are separate components.
- **Simulated metrics:** all metrics are modeled, not measured on hardware or a network. `Latency_ms` for FedSemGNN also includes fixed scaling factors for optimizations such as pruning and quantization.
- **Random seeds:** `src/algorithms/FedSemGNN.py` accepts `--seed` (default `42`), which applies only when the dataset is used, not a generated topology. `run_multi_trial.py` does not pass its seeds through to the algorithms.
- **Network size in runners:** `run_multi_trial.py` and `run_parameter_sensitivity.py` load the default 1,002-server dataset, whatever node count they display. The 6-node case in `run_scalability.py` does the same.
- **Privacy:** noise injection is provided without privacy-budget accounting, so it does not by itself give a formal differential-privacy guarantee.

## Tests

The tests need the source folders on the Python path.

```bash
# Linux/macOS
PYTHONPATH=.:src/core:src/algorithms python -m pytest tests/
```

```powershell
# Windows PowerShell
$env:PYTHONPATH = ".;src/core;src/algorithms"; python -m pytest tests/
```

Two tests in `tests/test_extreme_scale.py` currently fail: `test_asynchronous_updates` and `test_full_integration`.

## Citation

If you use this code in your research, please cite:

> Q. M. A. Rehman, M. Li, S. S. Rizvi, and S. J. Kwon, "FedSemGNN: A scalable, semantic-aware federated RL framework for efficient 6G edge orchestration," *Computer Networks*, vol. 284, art. no. 112315, 2026. https://doi.org/10.1016/j.comnet.2026.112315

```bibtex
@article{rehman2026fedsemgnn,
  title   = {{FedSemGNN}: A scalable, semantic-aware federated {RL} framework for efficient {6G} edge orchestration},
  author  = {Rehman, Qaiser Muhammad Abdur and Li, Mingchu and Rizvi, Sanam Shahla and Kwon, Se Jin},
  journal = {Computer Networks},
  volume  = {284},
  pages   = {112315},
  year    = {2026},
  issn    = {1389-1286},
  doi     = {10.1016/j.comnet.2026.112315},
  url     = {https://www.sciencedirect.com/science/article/abs/pii/S1389128626003270}
}
```

| Resource | Link |
| --- | --- |
| DOI | [10.1016/j.comnet.2026.112315](https://doi.org/10.1016/j.comnet.2026.112315) |
| Publisher page | [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S1389128626003270) |
| Accepted manuscript | [PDF](ACCEPTEDMANUSCRIPT/FedSemGNN_Accepted_Manuscript.pdf) |
| Citations | [Google Scholar](https://scholar.google.com/scholar?q=10.1016%2Fj.comnet.2026.112315) |

## License

The source code is released under the [MIT License](LICENSE).
