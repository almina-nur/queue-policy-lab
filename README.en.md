# Queue Policy Lab

[Türkçe README](README.md)

When jobs with deadlines share a CPU queue, how much latency can the scheduler trade for fewer missed deadlines? Queue Policy Lab compares FIFO, earliest deadline first (EDF), and tabular Q-learning on identical workloads with one simulated worker. In the reference experiment, Q-learning reduced deadline misses and increased p95 turnaround in both scenarios.

## Quick start

Use Python 3.10 or newer and Git. The project uses the Python standard library.

```sh
git clone https://github.com/almina-nur/queue-policy-lab.git
cd queue-policy-lab
python -m unittest -v
python queue_lab.py
```

The simulator prints its results as JSON. To save a local copy of the default experiment, use the command below. `--episodes` sets the number of training workloads and accepts values from 1 to 100000.

```sh
python queue_lab.py --episodes 180 > benchmark.local.json
```

## Architecture and data flow

```mermaid
flowchart LR
    A["Steady synthetic training workloads"] --> B["Simulator and Q-learning"] --> C["Frozen Q-table"]
    D["Held-out evaluation workloads"] --> E["One worker, two class queues"]
    C --> E
    F["FIFO and EDF"] --> E
    E --> G["Completion records"] --> H["JSON metrics"]
```

Each job has an arrival time, service duration, deadline, and class. The simulator maintains a separate FIFO queue for each class. A single worker runs each job to completion before selecting another. Each policy can only choose among the heads of nonempty queues.

| Policy | Selection rule |
| --- | --- |
| FIFO | Selects the queue head with the earliest arrival. |
| EDF | Selects the queue head with the earliest absolute deadline. |
| Q-learning | Uses each queue length capped at 4 and the head job’s slack grouped into 3-tick buckets. Slack is the deadline minus the current time and service duration. It uses EDF to break ties in Q-values. |

The reward is `-0.10 × turnaround - 6 × miss_indicator`. The discount for future rewards is `0.97 ** service_duration`. Evaluation disables exploration and keeps the Q-table frozen.

## Experiment design

- **Training.** The default 180 steady workloads use random seeds 0–179. The learner uses seed 7.
- **Evaluation.** Each scenario uses held-out seeds 100000–100019. All three policies receive the same jobs within each scenario and seed. New arrivals stop after 640 simulation ticks, and the simulation continues until the queues are empty.
- **Scenarios.** In the steady case, each tick has a 35% arrival probability. In the bursty case, that probability is 68% for the first 24 ticks of each 80-tick cycle and about 20.86% for the rest. Both scenarios have the same expected total number of jobs.
- **Metrics.** Turnaround runs from arrival to completion and is measured in ticks. Jobs completed after their deadline count as misses. For each scenario, p95 and miss rates are computed over pooled completions from 20 workloads.

## Reference results

| Arrivals | Policy | Deadline miss rate | Mean turnaround (ticks) | p95 (ticks) | Class 0 miss rate | Class 1 miss rate |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Steady | FIFO | 53.63% | 18.03 | 43 | 65.17% | 29.21% |
| Steady | EDF | 42.54% | 15.67 | 43 | 40.07% | 47.75% |
| Steady | Q-learning | 28.54% | 16.97 | 60 | 29.88% | 25.70% |
| Bursty | FIFO | 69.15% | 24.40 | 54 | 81.30% | 44.15% |
| Bursty | EDF | 59.69% | 21.14 | 54 | 54.81% | 69.74% |
| Bursty | Q-learning | 45.35% | 25.94 | 77 | 54.54% | 26.41% |

Each policy completed 4,436 jobs in the steady scenario and 4,448 in the bursty scenario. The full results are in [benchmark.json](benchmark.json).

**Under bursty arrivals**, Q-learning reduced the overall miss rate by 14.34 percentage points relative to EDF. The class 0 rate stayed close to EDF, and the class 1 rate fell from 69.74% to 26.41%. Over the same comparison, p95 turnaround rose from 54 to 77 ticks. The policy choice depends on how much weight the system places on meeting deadlines and limiting long waits.

## Repository layout and tests

| File | Contents |
| --- | --- |
| [queue_lab.py](queue_lab.py) | Workload generation, simulation, policies, training, and benchmark command |
| [test_queue_lab.py](test_queue_lab.py) | Tests for non-preemptive execution and queue draining, distinct FIFO and EDF decisions, and a frozen Q-table during evaluation |
| [benchmark.json](benchmark.json) | Reference output from the default experiment |

## Limitations and roadmap

The experiment uses synthetic jobs, a single worker, two job classes, and one training seed. Turnaround is measured in simulation ticks. Operating system scheduling and hardware latency require separate measurements.

- Train with multiple seeds and report variation across runs.
- Vary latency and deadline penalties independently and compare per-class outcomes.
- Evaluate additional arrival patterns and load levels.

## License

This project is released under the [MIT License](LICENSE).
