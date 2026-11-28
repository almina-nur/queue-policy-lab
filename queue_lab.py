"""Compare FIFO, earliest deadline first, and Q-learning on a simulated CPU queue."""

import argparse
import json
import math
import random
from collections import deque
from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class Job:
    arrival: int
    duration: int
    deadline: int
    kind: int


@dataclass(frozen=True)
class Completion:
    job: Job
    finished: int

    @property
    def latency(self):
        return self.finished - self.job.arrival

    @property
    def late(self):
        return self.finished > self.job.deadline


def workload(seed, horizon=640, burst=False):
    rng = random.Random(seed)
    jobs = []
    normal_rate = 0.35
    peak_rate = 0.68
    off_peak_rate = (normal_rate * 80 - peak_rate * 24) / 56
    for now in range(horizon):
        # Keep the same expected arrival rate over a full 80-tick cycle.
        rate = normal_rate
        if burst:
            rate = peak_rate if now % 80 < 24 else off_peak_rate
        if rng.random() < rate:
            kind = rng.choice((0, 0, 1))
            duration = rng.randint(1, 3) if kind == 0 else rng.randint(3, 6)
            slack = rng.randint(5, 9) if kind == 0 else rng.randint(16, 26)
            jobs.append(Job(now, duration, now + duration + slack, kind))
    return jobs


class Queue:
    """One non-preemptive worker with two per-class FIFO queues."""

    def __init__(self, jobs):
        self.jobs = iter(sorted(jobs, key=lambda job: job.arrival))
        self.next_job = next(self.jobs, None)
        self.now = 0
        self.pending = (deque(), deque())

    def admit(self):
        if not any(self.pending) and self.next_job is not None:
            self.now = max(self.now, self.next_job.arrival)
        while self.next_job is not None and self.next_job.arrival <= self.now:
            self.pending[self.next_job.kind].append(self.next_job)
            self.next_job = next(self.jobs, None)

    def actions(self):
        return tuple(index for index, queue in enumerate(self.pending) if queue)

    def state(self):
        features = []
        for queue in self.pending:
            if queue:
                job = queue[0]
                slack = job.deadline - self.now - job.duration
                features.extend((min(len(queue), 4), min(3, max(-1, slack // 3))))
            else:
                features.extend((0, 0))
        return tuple(features)

    def dispatch(self, action):
        job = self.pending[action].popleft()
        self.now += job.duration
        return Completion(job, self.now)


def fifo(queue, actions):
    return min(actions, key=lambda action: queue.pending[action][0].arrival)


def earliest_deadline(queue, actions):
    return min(actions, key=lambda action: queue.pending[action][0].deadline)


class QPolicy:
    def __init__(self, seed=7):
        self.values = {}
        self.rng = random.Random(seed)

    def choose(self, queue, actions, epsilon=0):
        if epsilon and self.rng.random() < epsilon:
            return self.rng.choice(actions)
        state = queue.state()
        fallback = earliest_deadline(queue, actions)
        return max(actions, key=lambda action: (self.values.get((state, action), 0), action == fallback))

    def learn(self, state, action, completed, next_queue, actions):
        best_next = max((self.values.get((next_queue.state(), choice), 0) for choice in actions), default=0)
        reward = -0.10 * completed.latency - 6 * completed.late
        discount = 0.97 ** completed.job.duration
        key = (state, action)
        current = self.values.get(key, 0.0)
        self.values[key] = current + 0.12 * (reward + discount * best_next - current)


def run(jobs, choose, learner=None):
    queue = Queue(jobs)
    queue.admit()
    results = []
    while actions := queue.actions():
        state = queue.state()
        action = choose(queue, actions)
        completed = queue.dispatch(action)
        results.append(completed)
        queue.admit()
        if learner is not None:
            learner.learn(state, action, completed, queue, queue.actions())
    return results


def train(episodes):
    policy = QPolicy()
    for seed in range(episodes):
        epsilon = max(0.05, 0.5 * (1 - seed / episodes))
        run(workload(seed), lambda queue, actions: policy.choose(queue, actions, epsilon), policy)
    return policy


def summarize(results):
    latencies = sorted(item.latency for item in results)
    return {
        "jobs": len(results),
        "deadline_miss_rate": round(mean(item.late for item in results), 4),
        "mean_latency_ticks": round(mean(latencies), 2),
        "p95_latency_ticks": latencies[math.ceil(0.95 * len(latencies)) - 1],
        "miss_rate_by_class": {
            str(kind): round(mean(item.late for item in results if item.job.kind == kind), 4)
            for kind in (0, 1)
        },
    }


def benchmark(episodes=180):
    policy = train(episodes)
    start = 100_000
    test_seeds = range(start, start + 20)
    scenarios = {}
    for name, burst in (("steady", False), ("bursty", True)):
        workloads = [workload(seed, burst=burst) for seed in test_seeds]
        scenarios[name] = {
            label: summarize([row for jobs in workloads for row in run(jobs, choose)])
            for label, choose in (("fifo", fifo), ("edf", earliest_deadline), ("q_learning", policy.choose))
        }
    return {"training_episodes": episodes, "test_seed_start": start, "test_seeds": 20, "scenarios": scenarios}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episodes", type=int, default=180)
    args = parser.parse_args()
    if not 1 <= args.episodes <= 100_000:
        parser.error("--episodes must be between 1 and 100000")
    print(json.dumps(benchmark(args.episodes), indent=2))


if __name__ == "__main__":
    main()
