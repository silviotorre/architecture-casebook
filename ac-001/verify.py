"""AC-001: synthetic state model, no network or external actions.

Use a single lock as the serialisation boundary. This models ordering only.
Run python -m unittest -v verify. For a failed case inspect the test's state
and grant revision with python -m pdb -m unittest verify.Tests.test_T02.
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, Lock
import unittest


class Model:
    def __init__(self):
        self.lock = Lock()
        self.now, self.expiry, self.revision = 0, 10, 7
        self.online = True
        self.calls, self.inputs, self.remaining = 0, 0, 5
        self.drafts = {}

    def valid(self, grant):
        return self.online and self.now < self.expiry and grant == self.revision

    def revoke(self):
        with self.lock:
            self.revision += 1

    def dispatch(self, grant, cost):
        with self.lock:
            if not self.valid(grant) or not 0 < cost <= self.remaining:
                return False
            self.remaining -= cost
            self.calls += 1
            return True

    def handoff(self, grant):
        with self.lock:
            if not self.valid(grant):
                return False
            self.inputs += 1
            return True

    def release(self, grant, key, digest):
        with self.lock:
            if not self.valid(grant):
                return None
            # Reconcile a lost acknowledgement before considering a new write.
            if key not in self.drafts:
                self.drafts[key] = (len(self.drafts) + 1, digest, grant)
            identifier, original, revision = self.drafts[key]
            return identifier if (original, revision) == (digest, grant) else None

    def visible(self, grant, key):
        with self.lock:
            return self.valid(grant) and key in self.drafts and self.drafts[key][2] == grant

    def follow_up(self, approved, digest, deadline, fresh_authority):
        return fresh_authority and self.now < deadline and approved == digest


class Tests(unittest.TestCase):
    def setUp(self):
        self.m = Model()
        self.key = ('reader', 'brief', 'week-1')

    def test_T01(self):
        self.m.now = self.m.expiry
        self.assertFalse(self.m.dispatch(7, 1))
        self.assertEqual(self.m.calls, 0)

    def test_T02(self):
        self.assertTrue(self.m.dispatch(7, 1))
        self.m.revoke()
        self.assertFalse(self.m.handoff(7))
        self.assertIsNone(self.m.release(7, self.key, 'a'))
        self.assertEqual((self.m.inputs, self.m.drafts), (0, {}))

    def test_T03(self):
        for first in ('release', 'revoke', 'outage'):
            with self.subTest(first=first):
                m = Model()
                if first == 'outage':
                    m.online = False
                if first == 'revoke':
                    m.revoke()
                result = m.release(7, self.key, 'a')
                if first == 'release':
                    self.assertEqual(result, 1)
                    self.assertTrue(m.visible(7, self.key))
                    m.revoke()
                else:
                    self.assertIsNone(result)
                self.assertFalse(m.visible(7, self.key))

    def test_T04(self):
        original = self.m.release(7, self.key, 'a')
        self.assertIsNotNone(original)
        self.assertEqual(self.m.release(7, self.key, 'a'), original)
        self.assertEqual(len(self.m.drafts), 1)

    def test_T05(self):
        self.m.release(7, self.key, 'a')
        self.assertIsNone(self.m.release(7, self.key, 'b'))
        self.assertEqual(self.m.drafts[self.key][1], 'a')
        self.m.revoke()
        self.assertIsNone(self.m.release(7, self.key, 'a'))
        self.assertIsNone(self.m.release(8, self.key, 'a'))

    def test_T06(self):
        self.assertTrue(self.m.follow_up('a', 'a', 1, True))
        self.assertFalse(self.m.follow_up('a', 'b', 1, True))
        self.assertFalse(self.m.follow_up('a', 'a', 1, False))
        self.m.now = 1
        self.assertFalse(self.m.follow_up('a', 'a', 1, True))

    def test_T07(self):
        start = Barrier(2)

        def reserve():
            start.wait(timeout=5)
            return self.m.dispatch(7, 3)

        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(reserve) for _ in range(2)]
            self.assertEqual(sum(job.result() for job in jobs), 1)
        self.assertFalse(self.m.dispatch(7, 3))
        self.assertEqual((self.m.calls, self.m.remaining), (1, 2))


if __name__ == "__main__":
    unittest.main()
