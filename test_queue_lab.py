import unittest

from queue_lab import Job, QPolicy, earliest_deadline, fifo, run, workload


class QueueTest(unittest.TestCase):
    def test_simulator_drains_jobs_and_preserves_non_preemptive_service(self):
        jobs = [Job(0, 5, 8, 1), Job(1, 2, 4, 0), Job(20, 1, 22, 0)]
        complete = run(jobs, earliest_deadline)
        self.assertEqual([item.finished for item in complete], [5, 7, 21])
        self.assertEqual([item.late for item in complete], [False, True, False])

    def test_fifo_and_edf_behave_differently(self):
        jobs = [Job(0, 1, 20, 0), Job(0, 2, 2, 1)]
        self.assertEqual(run(jobs, fifo)[0].job.kind, 0)
        self.assertEqual(run(jobs, earliest_deadline)[0].job.kind, 1)

    def test_evaluation_never_updates_policy(self):
        jobs = workload(11)
        policy = QPolicy()
        run(jobs, policy.choose, policy)
        before = policy.values.copy()
        self.assertEqual(run(jobs, policy.choose), run(jobs, policy.choose))
        self.assertEqual(policy.values, before)


if __name__ == "__main__":
    unittest.main()
