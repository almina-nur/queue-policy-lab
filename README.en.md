# Queue Policy Lab

[Türkçe](README.md) · [English](README.en.md)

A reproducible CPU job scheduling experiment. The simulator compares FIFO, earliest deadline first (EDF), and a tabular Q-learning policy on identical workloads.

## Run locally

Use Python 3.10 or newer. The project uses the standard library.

```sh
python -m unittest -v
python queue_lab.py
```

The default benchmark trains on 180 simulated workloads and evaluates the frozen policy on 20 held-out seeds in each scenario. Jobs belong to two classes and are served by one non-preemptive simulated worker. All policies choose among the heads of the class queues. EDF uses absolute deadlines. The learner observes capped queue lengths and bucketed slack and receives a penalty for latency and missed deadlines.

The scenarios have the same expected arrival count over 640 simulation ticks. The burst scenario concentrates arrivals at the beginning of each 80-tick cycle. The policies receive the same realized jobs in each seed and drain the remaining queue after the arrival window.

## Reference results

| Traffic | Policy | Deadline misses | p95 turnaround (ticks) |
| --- | --- | ---: | ---: |
| Steady | FIFO | 53.63% | 43 |
| Steady | EDF | 42.54% | 43 |
| Steady | Q-learning | 28.54% | 60 |
| Bursty | FIFO | 69.15% | 54 |
| Bursty | EDF | 59.69% | 54 |
| Bursty | Q-learning | 45.35% | 77 |

Turnaround is measured from job arrival to completion. Results are pooled across the held-out workloads and recorded in [benchmark.json](benchmark.json), including misses by class.

The learned policy misses fewer deadlines in these workloads and has a worse latency tail. The comparison uses synthetic jobs, one training seed for the learner, and two arrival patterns. The time unit is a simulated tick. Results measure the configured workload and reward and provide no production latency estimate.
