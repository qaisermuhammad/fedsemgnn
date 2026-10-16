# FedSemGNN

Research code accompanying **FedSemGNN: A scalable, semantic-aware federated RL framework for efficient 6G edge orchestration**, published in *Computer Networks*, volume 284, article 112315 (2026).

- [Publication and DOI](https://doi.org/10.1016/j.comnet.2026.112315)
- [Publisher page](https://www.sciencedirect.com/science/article/abs/pii/S1389128626003270)
- [Accepted manuscript](ACCEPTEDMANUSCRIPT/FedSemGNN_Accepted_Manuscript.pdf)
- [MIT license](LICENSE)

## Scope and evidence

This repository contains EdgeSimPy service-placement simulations, PPO baselines, graph and semantic encoders, federation utilities, experiment runners, and plotting scripts. The paper describes a hierarchical federated reinforcement-learning framework; the executable code has implementation and measurement limitations documented below.

The publication reports 39.08 ms latency and 0.72 MB communication overhead. These are **paper-reported results**, not results independently reproduced from this checkout. Raw experiment outputs are ignored by Git, and the multi-trial and scalability summaries are not included in the tracked files. Reproducing the paper requires resolving the runner limitations, recording the environment and actual simulated population, and retaining raw trials. Cross-paper speedup and energy comparisons cannot be established from this repository alone.

## Repository layout

| Path | Contents |
| --- | --- |
| [main.py](main.py) | Flat CLI dispatching one or all six algorithm scripts |
| [requirements.txt](requirements.txt) | Minimum dependency versions; not a tested lockfile |
| [src/algorithms/](src/algorithms/) | FedSemGNN, PPO implementations, and placement baselines |
| [src/core/](src/core/) | Configuration, continual semantics, federation, fault tolerance, and energy models |
| [src/utils/](src/utils/) | Encoders, graph/semantic helpers, CSV export, and instrumentation |
| [src/mobility/](src/mobility/) | Mobility tracking, analysis, and visualization |
| [src/power_model/](src/power_model/) | Analytical 6G edge power model |
| [experiments/](experiments/) | Multi-trial, scalability, sensitivity, and comprehensive runners |
| [scripts/](scripts/) | Analysis, graph generation, batch runners, and profiling |
| [tools/](tools/) | Topology generation and dataset validation/repair |
| [workloads/](workloads/) | Tracked JSON datasets and generation scripts |
| [tests/](tests/) | Legacy component and integration checks; see testing limitations |
| [visualizations/](visualizations/) | Plotting and architecture-diagram sources |
| [ACCEPTEDMANUSCRIPT/](ACCEPTEDMANUSCRIPT/) | Accepted manuscript |

The root directories `results/`, `logs/`, and `graphs/` are generated locally and ignored by Git. They may be absent in a fresh clone.

## Environment setup

Run commands from the repository root; many scripts use relative paths. Core dependencies include PyTorch, PyTorch Geometric, NumPy, pandas, NetworkX, and EdgeSimPy. Plotting and development dependencies are also listed in `requirements.txt`.

Create an environment if needed:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

The declared installation command is:

```bash
python -m pip install -r requirements.txt
```

**Dependency status:** a clean installation has not been validated. During the documentation audit on 2026-10-16, the existing local environment used Python 3.13.15, PyTorch 2.9.0+cu126, PyTorch Geometric 2.6.1, and EdgeSimPy 1.1.0. Its EdgeSimPy version is below the declared `edge-sim-py>=2.2.0` requirement, and pytest was absent. These observations describe that environment, not a supported compatibility matrix. [PPO.py](src/algorithms/PPO.py) also imports `tenacity`, which is not explicitly declared in `requirements.txt`. Some diagram scripts require the Python `graphviz` package and the external Graphviz executable. Resolve dependencies and record installed versions before treating runs as reproducible.

## Running simulations

Inspect entry points without starting a simulation:

```bash
python main.py --help
python src/algorithms/FedSemGNN.py --help
```

For an explicitly generated six-server topology and a short run:

```bash
python main.py --algorithm FedSemGNN --steps 5 --override-num-nodes 6 --use-generated-topology --topology-mode random --topology-degree 4
```

For a larger generated topology:

```bash
python main.py --algorithm FedSemGNN --steps 50 --override-num-nodes 100 --use-generated-topology --topology-mode random --topology-degree 8
```

Omitting `--algorithm` launches all six algorithms sequentially. Runners reuse per-algorithm output filenames; archive results before starting another run. Generated topologies are written alongside the configured dataset as `*.tmp_topo.json`; the original JSON is retained.

**Node counts:** `--override-num-nodes` changes configuration, but the active FedSemGNN script does not resize a loaded dataset unless `--use-generated-topology` is supplied. Check the actual `EdgeServer` count and exported `Num_Nodes`, rather than relying on the requested count or a dataset filename.

### Main CLI

Defaults below are declared in [main.py](main.py). Individual algorithm parsers and behavior differ.

| Option | Default | Behavior or limitation |
| --- | --- | --- |
| `--algorithm` | Omitted: all six | `FedSemGNN`, `FlatFedPPO`, `CentralizedPPO`, `HierFedPPO`, `HSQF`, `RandomPlacement` |
| `--steps` | `1000` | Requested simulation steps |
| `--override-num-nodes` | `1000` | Requested node count; use generated topology to control the active FedSemGNN population |
| `--use-generated-topology` | Off | Generate simulator entities instead of using the dataset population |
| `--topology-mode` | `ring` | `ring`, `random`, or `smallworld`; `ring` currently calls a random regular graph generator |
| `--topology-degree` | `4` | Connectivity parameter passed to the topology generator |
| `--config-override` | None | **Path to a JSON file**, forwarded when the dispatcher detects support |
| `--encoder` | `gnn` | Parsed but not forwarded or applied by `main.py`; it does not select the linear ablation |
| `--6g-edge-mode` | Off | Initializes parent power-model settings; the all-algorithm branch also forwards flags that some children do not accept |
| `--edge-server-load` | `0.7` | Load factor for the optional power model |
| `--deployment-scenario` | None | `smart_city`, `metropolitan`, or `national`; logged by the parent |
| `--power-model-config` | None | Custom configuration loaded by the parent power-model instance |
| `--research-output-dir` | `results/6g_research` | Parent research output/configuration directory |
| `--tune` | Off | Runs the small tuning grid defined in `main.py`, using 100 steps per run |

The positional subcommands shown in the CLI help epilog (`setup`, `experiment`, `tests`, etc.) are obsolete and are not accepted by the parser. Inspect child output and fresh metrics: `main.py` reports child failures but does not propagate their nonzero exit status.

### FedSemGNN overrides

Create a JSON file, for example `config_override.json`:

```json
{
  "semantic_match_threshold": 0.3,
  "priority_threshold_slope": 0.0,
  "ewc_lambda": 0.4,
  "online_lr": 0.0001,
  "semantic_dim": 16,
  "sync_interval": 10,
  "inter_sync": 50,
  "buffer_capacity": 20000
}
```

Then pass its path:

```bash
python main.py --algorithm FedSemGNN --steps 5 --override-num-nodes 6 --use-generated-topology --config-override config_override.json
```

The FedSemGNN parser also recognizes `learning_rate`, `entropy_coef`, `smoothing_window`, and `dropout`. Recognizing a key does not establish that the active placement path uses it: PPO settings, for example, do not turn the graph-similarity placement routine into PPO training.

The direct FedSemGNN entry point accepts `--seed` (default `42`), whereas `main.py` does not. Seeding occurs after graph-model construction, and only in the native-dataset mobility branch. It therefore does not fully control model initialization or generated-topology runs.

## Current implementation

### Active FedSemGNN path

[src/algorithms/FedSemGNN.py](src/algorithms/FedSemGNN.py) defines its own encoder inside the executable entry point:

1. Combine five server resource features with semantic features, adapting the result to 21 input dimensions.
2. Apply two PyTorch Geometric `GraphConv` layers, `21 -> 32 -> 16`, with ReLU between them.
3. Project service semantics through an MLP, `semantic_dim -> 32 -> 16 -> 16`.
4. Select a cluster and server by cosine similarity, then request service provisioning.
5. Feed placement feedback to the online semantic learner and export step metrics.

The entry point initializes one singleton cluster per server. Its GNN adjacency is fully connected for up to 64 servers; larger populations use a sparse ring-derived graph plus random long-range edges. This adjacency is constructed separately from the simulator's network links.

The placement routine does not instantiate a PPO policy or perform two-level PPO averaging. Its synchronization block estimates communication from encoder/projection tensor sizes. Federation/PPO implementations elsewhere in the repository should not be taken as evidence that this executable path performs the complete paper architecture.

### Supporting components

| Component | Implementation |
| --- | --- |
| Continual semantics | [online_semantic_learning.py](src/core/online_semantic_learning.py): default `128 -> 64 -> 64 -> 16` encoder, dropout `0.1`, EWC lambda `0.4`, learning rate `1e-4` |
| Semantic routing | [semantic_utils.py](src/utils/semantic_utils.py): online extraction with hash-based fallback paths |
| Separate GCN utility | [gcn_encoder.py](src/utils/gcn_encoder.py): two `GCNConv` layers, ReLU, cached normalization, and a separate linear encoder; not the active script's `GraphConv` class |
| PPO | [PPO.py](src/algorithms/PPO.py) and [ppo_semantic.py](src/algorithms/ppo_semantic.py): actor/critic, replay, clipping, and averaging utilities |
| Federation and resilience | [extreme_scale_federated.py](src/core/extreme_scale_federated.py) and [multi_cluster_fault_tolerance.py](src/core/multi_cluster_fault_tolerance.py) |
| Energy | [hardware_energy_modeling.py](src/core/hardware_energy_modeling.py) and [edge_6g_power.py](src/power_model/edge_6g_power.py): analytical/simulated models |

[PPO.py](src/algorithms/PPO.py) clips training gradients and adds Gaussian noise during federated averaging. This alone does not establish a quantified differential-privacy guarantee: the code provides no privacy-budget accounting for those operations, and the active FedSemGNN placement routine does not call that averaging method.

### Algorithm entry points and metrics

| CLI name | Source | Output under `results/` |
| --- | --- | --- |
| `FedSemGNN` | [FedSemGNN.py](src/algorithms/FedSemGNN.py) | `fedsemgnn_metrics.csv` |
| `FlatFedPPO` | [flat_fedppo.py](src/algorithms/flat_fedppo.py) | `flat_fedppo_metrics.csv` |
| `CentralizedPPO` | [centralized_ppo.py](src/algorithms/centralized_ppo.py) | `centralized_ppo_metrics.csv` |
| `HierFedPPO` | [hier_fedppo.py](src/algorithms/hier_fedppo.py) | `hier_fedppo_metrics.csv` |
| `HSQF` | [hsqf.py](src/algorithms/hsqf.py) | `hsqf_metrics.csv` |
| `RandomPlacement` | [random_place.py](src/algorithms/random_place.py) | `random_place_metrics.csv` |

`CentralizedPPO` wraps FlatFedPPO with `FEDSEMGNN_CENTRALIZED=true` to use a single agent and disable federated averaging/communication. Algorithm labels alone do not guarantee identical rewards, measurements, mobility, or optimization treatment; inspect their implementations before making controlled comparisons.

## Configuration and datasets

The normal scripts import [src/core/config.py](src/core/config.py). Important declared defaults are:

| Setting | Value |
| --- | --- |
| Simulation input | `workloads/scale_1000_nodes_connected.json` |
| Tick duration / configured maximum nodes | 1 second / 1,000 |
| PPO learning rate / clipping / entropy / update epochs | `0.001` / `0.2` / `0.01` / `4` |
| Federation intra/inter intervals / configured clusters | `10` / `50` / `10` |
| Semantic dimension / match threshold / priority slope | `16` / `0.3` / `0.0` |
| DP noise scale / gradient clip norm | `1.0` / `0.5` |
| Extreme-scale compression ratio / quantization / top-k ratio | `0.1` / `8` bits / `0.1` |

These are configuration values, not proof of execution. For example, the active FedSemGNN communication estimate uses its separate `COMPRESSION_RATIO = 0.5` constant.

[config_1000_nodes.py](src/core/config_1000_nodes.py) is a separate configuration module; it is not automatically selected by requesting 1,000 nodes. It declares 20 clusters, PPO learning rate `1e-4`, batch size `32`, two epochs, clipping `0.15`, compression ratio `0.05`, 4-bit quantization, and semantic dimension `32`. Its input path `extreme_scale_dataset_1000.json` is not provided in the tracked repository.

Actual entity counts in the tracked JSON files, checked on 2026-10-16:

| Dataset | EdgeServer | Service | User |
| --- | ---: | ---: | ---: |
| [dataset.json](workloads/dataset.json) | 600 | 600 | 600 |
| [scale_1000_nodes.json](workloads/scale_1000_nodes.json) | 1,002 | 1,002 | 1,002 |
| [scale_1000_nodes_connected.json](workloads/scale_1000_nodes_connected.json) | 1,002 | 1,002 | 1,002 |

There is no tracked six-server base dataset. Several generation/repair scripts still reference `sample_dataset3.json`, which is absent. Use [tools/topology_generator.py](tools/topology_generator.py) through the generated-topology CLI for explicit populations, or inspect a maintenance script's paths before running it. Repair scripts can overwrite dataset files.

## Experiments and figures

These commands describe available runners, not a verified paper-reproduction pipeline. They can take substantial time and overwrite previous output.

| Command | Behavior and output |
| --- | --- |
| `python experiments/run_multi_trial.py` | Five trials per algorithm, 1,000 requested steps; archives trials and writes `results/multi_trial/multi_trial_summary.csv` |
| `python experiments/run_scalability.py` | FedSemGNN sweep; writes `results/scalability/scalability_results.csv` |
| `python experiments/run_parameter_sensitivity.py --help` | Lists threshold, EWC, semantic dimension, intra-sync interval, replay-buffer, trial, seed, and output options |
| `python experiments/run_comprehensive.py` | Five-phase suite with comparisons, scalability, and sensitivity; final 200-node phase is conditional on its remaining time budget |
| `python experiments/gen_multi_trial_figure.py` | Reads archived trial CSVs to generate the multi-trial figure |
| `python scripts/graphs/generate_all_graphs.py` | Generates plots from available per-algorithm result CSVs into `graphs/` |

The standalone scalability runner declares these `(requested nodes, steps)` pairs: `(6, 50)`, `(25, 50)`, `(50, 50)`, `(100, 30)`, `(200, 20)`, `(500, 10)`, `(1000, 5)`, `(2000, 3)`, `(5000, 2)`. It generates topologies only above six nodes, so its six-node case loads the configured native dataset instead. Short runs at large scales test execution/timing, not policy convergence.

The comprehensive runner uses a different seven-point sweep up to 1,000 nodes and a different CSV schema, despite writing the same scalability summary path. Its nominal six-node phase also omits a node override and topology generation. Its sensitivity keys `semantic_threshold`, `local_sync_interval`, and `replay_buffer_capacity` differ from the keys consumed by the active FedSemGNN parser.

The multi-trial runner declares `NODES = 6` but never forwards that value. It varies the environment variable `FEDSEMGNN_SEED`, which the active FedSemGNN script does not read. Its trials therefore cannot be assumed to be independent seeded six-node experiments.

For the dedicated sensitivity runner, a small threshold-only sweep is:

```bash
python experiments/run_parameter_sensitivity.py --steps 5 --tau 0.1,0.3 --ewc none --trials 2
```

This runner writes `results/sensitivity/summary.csv`, `summary_trials.csv`, and per-setting trial directories. It invokes FedSemGNN directly and supplies `--seed`, subject to the seeding limitations above. It has no generated-topology option; its node override alone does not resize the native dataset. It does not expose K2 or DP-noise sweeps.

[experiments/gen_scalability_figure.py](experiments/gen_scalability_figure.py) expects the **comprehensive runner's** schema and falls back to embedded historical values when no usable CSV is loaded. A generated figure alone is therefore not evidence of a fresh experiment. Other visualization scripts also contain illustrative or embedded values; check data provenance before using their output as measured results.

## Metric interpretation

[src/utils/utils.py](src/utils/utils.py) exports `Step`, `Reward`, `Latency_ms`, `Fidelity_pct`, `Power_W`, `Migrations`, `Bytes_step_MB`, `Bytes_cum_MB`, `Num_Nodes`, and coordinate columns. Some callers add diagnostics; optional fields may be empty.

For the active FedSemGNN path:

- `Latency_ms` starts from service CPU demand divided by target-server CPU capacity, converted to milliseconds, then multiplied by fixed optimization factors. It is **not measured end-to-end orchestration wall time**. Console step timings and runner wall time are separate observations.
- `Fidelity_pct` is the percentage of service/server semantic vectors meeting a cosine-similarity threshold. It is not an independently labeled task-correctness score.
- `Power_W` comes from a simulator/analytical model. Hardware energy/counter values are simulated, not physical RAPL or device measurements.
- Communication columns estimate synchronization bytes from tensor sizes and compression assumptions, rather than capturing network traffic. FedSemGNN divides by `1024 * 1024` despite the `MB` suffix.
- `Migrations` sums servers' `ongoing_migrations`; summing that value over steps is not necessarily a count of distinct migration events.
- `Num_Nodes` is the actual server count in the active FedSemGNN exporter; other callers may fall back to configured counts. Verify populations per algorithm.

Do not infer energy per completed task without a validated task-throughput measurement and a consistent measurement interval. Configured speedup factors and simulated power do not establish physical deployment performance.

## Testing and documentation verification

After installing pytest and resolving dependencies, inspect test collection before running simulations:

```bash
python -m pytest tests/ --collect-only -q
python -m pytest tests/ -v
```

The legacy suite is not currently a reliable passing acceptance gate. Some tests import modules using old root-level paths (`FedSemGNN`, `extreme_scale_federated`, etc.), reference the absent `physical_testbed_preparation` module, or inspect pre-existing output files. Several return Boolean values instead of asserting failures, and the final integration script can substitute mock functionality after failed imports. Fix these issues before treating a successful pytest exit as proof of integration correctness.

The 2026-10-16 documentation audit checked the project Markdown inventory, local links, CLI declarations/help, configuration values, tracked dataset counts, runner commands, metric calculations, and ignore rules. It did not rerun the paper's experiment campaign or validate a clean dependency installation. Dependency-owned Markdown inside virtual environments is outside the project documentation scope.
