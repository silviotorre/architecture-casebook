"""Run python experiment.py -v. Each case uses a disposable two-connection target.
The intentionally stale baseline stays in the test harness.
"""
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from delivery import apply, connect, evaluate, publish_policy, seed, transition_role


class Delivery(unittest.TestCase):
    def setUp(self):
        self.fresh_target()

    def fresh_target(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        path = Path(tmp.name) / "target.db"
        self.db = connect(path)
        self.admin = connect(path)
        self.addCleanup(self.db.close)
        self.addCleanup(self.admin.close)
        seed(self.db)

    def send(self, key='p', tick=10, runner='release-bot'):
        return apply(self.db, key, runner, lambda: tick)

    def state(self):
        return self.db.execute("SELECT active, generation FROM slot").fetchone()

    def revoke(self):
        transition_role(self.admin, 'ops', 'runops', False)

    def issue_rollback(self):
        # Trusted RunOps approval after a committed transition, never pre-seeded.
        self.admin.execute("""INSERT INTO grants
            SELECT 'r', b.id, b.maker, 'ops', r.epoch, s.policy, s.generation,
                   'rollback', 11, 30, '', b.source, b.evidence, a.seq
            FROM audit a JOIN builds b ON b.id=a.prior CROSS JOIN slot s CROSS JOIN roles r
            WHERE a.result='allow' AND a.generation=s.generation-1 AND a.artifact=s.active
              AND a.tick<11 AND r.person='ops' AND r.role='runops' AND r.enabled=1""")

    def test_interleavings(self):
        # C = preliminary check, R = committed revocation, W = write.
        outcomes = {}
        for mode in ('cached', 'target'):
            for order in ('RCW', 'CRW', 'CWR'):
                self.fresh_target()  # Never rewind authority epochs within a target.
                for event in order:
                    if event == 'R':
                        self.revoke()
                    elif event == 'C':
                        allowed = evaluate(self.db, 'p', 'release-bot', 9)[0] == 'allow'
                    elif allowed:
                        if mode == 'target':
                            self.send()
                        else:
                            self.db.execute("UPDATE slot SET active='C',generation=8")
                outcomes[mode, order] = self.state()[0]
        self.assertEqual(outcomes, {(mode, order): 'C' if order == 'CWR' or
                         (mode == 'cached' and order == 'CRW') else 'B'
                         for mode in ('cached', 'target') for order in ('RCW', 'CRW', 'CWR')})

    def test_regrant(self):
        self.revoke()
        transition_role(self.admin, 'ops', 'runops', True)
        self.assertEqual(self.send(), 'missing')

    def test_separation(self):
        self.assertEqual(self.send(runner='ops'), 'executor')
        self.db.execute("UPDATE grants SET reviewer='duty' WHERE id='p'")
        self.assertEqual(self.send(), 'missing')
        self.assertEqual(self.state(), ('B', 7))

    def test_provenance(self):
        for column, value in [('builder','other'), ('source',''), ('maker','other'), ('staged','A')]:
            with self.subTest(column=column):
                old = self.db.execute(f"SELECT {column} FROM builds WHERE id='C'").fetchone()[0]
                self.db.execute(f"UPDATE builds SET {column}=? WHERE id='C'", (value,))
                self.assertEqual(self.send(), 'stage' if column == 'staged' else 'provenance')
                self.db.execute(f"UPDATE builds SET {column}=? WHERE id='C'", (old,))
        self.assertEqual(self.state(), ('B', 7))

    def test_policy_change(self):
        publish_policy(self.admin)
        self.assertEqual(self.send(), 'policy')

    def test_emergency(self):
        # Construct a separate fixture with no staging result at review time.
        self.db.execute("UPDATE builds SET staged=NULL, evidence='unstaged' WHERE id='C'")
        self.db.execute("UPDATE grants SET evidence='unstaged' WHERE artifact='C'")
        self.assertEqual(self.send(), 'stage')
        self.assertEqual(self.send('e'), 'allow')
        self.assertEqual(self.db.execute("SELECT * FROM followup").fetchall(), [('e','INC1',34)])
        self.assertEqual(self.send('e'), 'consumed')

    def test_limits(self):
        self.assertEqual(self.send('e', 7), 'scope')
        self.assertEqual(self.send('e', 13), 'authority')
        self.db.execute("UPDATE grants SET expires=14 WHERE id='e'")
        self.assertEqual(self.send('e'), 'emergency')
        self.db.execute("UPDATE grants SET expires=13,incident='' WHERE id='e'")
        self.assertEqual(self.send('e'), 'emergency')
        self.assertEqual(self.state(), ('B', 7))

    def test_rollback(self):
        self.issue_rollback()
        self.assertEqual(self.send('r'), 'missing')
        self.assertEqual(self.send(), 'allow')
        self.issue_rollback()
        self.assertEqual(self.send('r', 12), 'allow')
        self.assertEqual(self.state(), ('B', 9))
        self.assertEqual(self.db.execute("SELECT prior,artifact FROM audit WHERE result='allow' ORDER BY seq").fetchall(),
                         [('B','C'),('C','B')])

    def test_unhealthy(self):
        self.send()
        self.issue_rollback()
        self.db.execute("UPDATE builds SET healthy=0 WHERE id='B'")
        self.assertEqual(self.send('r', 12), 'health')
        self.assertEqual(self.state(), ('C', 8))

    def test_wrong_predecessor(self):
        self.send()
        self.issue_rollback()
        self.db.execute("UPDATE grants SET artifact='A',source='rev1',evidence='ev1' WHERE id='r'")
        self.assertEqual(self.send('r', 12), 'health')

    def test_incident_reinstatement(self):
        transition_role(self.admin, 'duty', 'incident', False)
        transition_role(self.admin, 'duty', 'incident', True)
        self.assertEqual(self.send('e'), 'missing')
        self.assertEqual(self.state(), ('B', 7))

    def test_policy_restore(self):
        publish_policy(self.admin)
        self.assertEqual(self.send(), 'policy')
        publish_policy(self.admin)  # Original content restored under revision 5.
        self.assertEqual(self.db.execute("SELECT policy FROM slot").fetchone(), (5,))
        self.assertEqual(self.send(), 'policy')

    def test_rollback_order(self):
        self.send()
        self.issue_rollback()
        for issued in (0, 10):
            self.admin.execute("UPDATE grants SET issued=? WHERE id='r'", (issued,))
            self.assertEqual(self.send('r', 12), 'receipt')
        self.assertEqual(self.state(), ('C', 8))

    def test_wrong_receipt(self):
        self.send()
        self.issue_rollback()
        self.admin.execute("UPDATE grants SET receipt=999 WHERE id='r'")
        self.assertEqual(self.send('r', 12), 'receipt')

    def test_evidence_rebinding(self):
        self.admin.execute("UPDATE builds SET source='rev4' WHERE id='C'")
        self.assertEqual(self.send(), 'evidence')
        self.admin.execute("UPDATE builds SET source='rev3', evidence='new' WHERE id='C'")
        self.assertEqual(self.send(), 'evidence')
        self.assertEqual(self.send('e'), 'evidence')
        self.assertEqual(self.state(), ('B', 7))

    def test_pending_revocation(self):
        self.db.execute("PRAGMA busy_timeout=0")
        self.admin.execute("BEGIN IMMEDIATE")
        self.revoke()
        with self.assertRaisesRegex(sqlite3.OperationalError, "locked"):
            self.send()
        self.admin.commit()
        self.assertEqual(self.send(), 'missing')
        self.assertEqual(self.state(), ('B', 7))

    def test_emergency_revoked(self):
        transition_role(self.admin, 'duty', 'incident', False)
        self.assertEqual(self.send('e'), 'missing')
        self.assertEqual(self.state(), ('B', 7))

    def test_emergency_provenance(self):
        self.db.execute("UPDATE builds SET builder='unknown' WHERE id='C'")
        self.assertEqual(self.send('e'), 'provenance')

    def test_missing_time(self):
        self.db.execute("UPDATE grants SET expires=NULL WHERE id='e'")
        self.assertEqual(self.send('e'), 'missing')

    def test_receipt_failure(self):
        self.db.execute("CREATE TRIGGER fail BEFORE INSERT ON audit BEGIN SELECT RAISE(ABORT,'offline'); END")
        with self.assertRaises(sqlite3.IntegrityError):
            self.send('e')
        self.assertEqual(self.state(), ('B', 7))
        self.assertEqual(self.db.execute("SELECT * FROM followup").fetchall(), [])

    def test_replay(self):
        self.assertEqual(self.send(), 'allow')
        self.assertEqual(self.send(), 'consumed')
        self.assertEqual(self.state(), ('C', 8))
        self.assertEqual(self.db.execute("SELECT result FROM audit ORDER BY seq").fetchall(),
                         [('allow',), ('consumed',)])


if __name__ == '__main__':
    unittest.main()
