"""Synthetic production target. Policy as code and transactional single writer.
Run python experiment.py -v. Inspect SELECT * FROM audit ORDER BY seq
to debug decisions. Fixture setup represents trusted upstream evidence.
"""
import sqlite3

from verify import Release, Approval, decide


def connect(path):
    return sqlite3.connect(path, isolation_level=None, timeout=1)


def seed(db):
    """Populate an isolated production slot and independently issued records."""
    db.executescript("""
        CREATE TABLE slot(active TEXT, generation INTEGER, policy INTEGER);
        INSERT INTO slot VALUES ('B', 7, 3);
        CREATE TABLE builds(id TEXT PRIMARY KEY, maker TEXT, builder TEXT,
                            source TEXT, staged TEXT, healthy INTEGER, evidence TEXT);
        INSERT INTO builds VALUES ('A','dev','ci','rev1','A',1,'ev1'),
                                  ('B','dev','ci','rev2','B',1,'ev2'),
                                  ('C','dev','ci','rev3','C',0,'ev3');
        CREATE TABLE roles(person TEXT, role TEXT, epoch INTEGER,
                           enabled INTEGER, PRIMARY KEY(person,role));
        INSERT INTO roles VALUES ('ops','runops',1,1), ('duty','incident',1,1);
        CREATE TABLE grants(id TEXT PRIMARY KEY, artifact TEXT, maker TEXT,
            reviewer TEXT, epoch INTEGER, policy INTEGER, generation INTEGER,
            action TEXT, issued INTEGER, expires INTEGER, incident TEXT,
            source TEXT, evidence TEXT, receipt INTEGER);
        INSERT INTO grants VALUES ('p','C','dev','ops',1,3,7,'promote',0,60,'','rev3','ev3',NULL),
                                  ('e','C','dev','duty',1,3,7,'emergency',8,13,'INC1','rev3','ev3',NULL);
        CREATE TABLE audit(seq INTEGER PRIMARY KEY, grant_id TEXT, action TEXT,
            artifact TEXT, prior TEXT, generation INTEGER, runner TEXT,
            reviewer TEXT, policy INTEGER, tick INTEGER, result TEXT, incident TEXT);
        CREATE UNIQUE INDEX once_only ON audit(grant_id) WHERE result='allow';
        CREATE TABLE followup(grant_id TEXT PRIMARY KEY, incident TEXT, due INTEGER);
    """)


def transition_role(db, person, role, enabled):
    """Trusted fixture issuer. Retain tombstones and advance even on reinstatement."""
    change = db.execute("UPDATE roles SET enabled=?, epoch=epoch+1 WHERE person=? AND role=?",
                        (int(enabled), person, role))
    if change.rowcount != 1:
        raise ValueError("Unknown role binding")


def publish_policy(db):
    """Allocate a fresh identity even when restoring earlier policy content."""
    db.execute("UPDATE slot SET policy=policy+1")


def evaluate(db, key, runner, now):
    """Read only authoritative rows. Call inside the target write transaction."""
    grant = db.execute("SELECT * FROM grants WHERE id=?", (key,)).fetchone()
    active, generation, policy = db.execute("SELECT * FROM slot").fetchone()
    if not grant:
        return "missing", None
    (_, artifact, maker, reviewer, epoch, revision, expected, action, issued, expires,
     incident, source, evidence, receipt) = grant
    if db.execute("SELECT 1 FROM audit WHERE grant_id=? AND result='allow'", (key,)).fetchone():
        return "consumed", grant
    if expected != generation or active == artifact:
        return "generation", grant
    if any(type(value) is not int for value in (now, issued, expires, epoch)):
        return "missing", grant
    if action not in ('promote', 'rollback', 'emergency') or now < issued:
        return "scope", grant
    build = db.execute("SELECT * FROM builds WHERE id=?", (artifact,)).fetchone()
    if not build or build[1] != maker or build[2] != 'ci' or not build[3]:
        return "provenance", grant
    if not evidence or (source, evidence) != (build[3], build[6]):
        return "evidence", grant
    if action == 'emergency':
        if not incident or expires - issued > 5:
            return "emergency", grant
        role = 'incident'
    else:
        role = 'runops'
        if build[4] != artifact:
            return "stage", grant
        if action == 'rollback':
            last = db.execute("SELECT seq,tick,generation,prior,artifact FROM audit "
                              "WHERE result='allow' ORDER BY seq DESC LIMIT 1").fetchone()
            if not last or receipt != last[0] or issued <= last[1] or generation != last[2] + 1:
                return "receipt", grant
            if last[3:] != (artifact, active) or build[5] != 1:
                return "health", grant
    eligible = db.execute("SELECT person FROM roles WHERE person=? AND role=? AND epoch=? AND enabled=1",
                          (reviewer, role, epoch)).fetchone()
    release = Release(maker, artifact, 'production', revision)
    approval = Approval(release, reviewer, expires)
    return decide(release, approval, runner, set(eligible or ()), now, policy), grant


def apply(db, key, runner, clock):
    """Commit a desired-state change, receipt and emergency task together."""
    db.execute("BEGIN IMMEDIATE")
    try:
        now = clock()
        result, grant = evaluate(db, key, runner, now)
        prior, generation, policy = db.execute("SELECT * FROM slot").fetchone()
        artifact, reviewer, action, incident = (grant[1], grant[3], grant[7], grant[10]) if grant else (None,) * 4
        if result == 'allow':
            db.execute("UPDATE slot SET active=?, generation=generation+1", (artifact,))
            if action == 'emergency':
                db.execute("INSERT INTO followup VALUES (?,?,?)", (key, incident, now + 24))
        db.execute("INSERT INTO audit VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?)",
                   (key, action, artifact, prior, generation, runner, reviewer, policy, now, result, incident))
        db.commit()
        return result
    except BaseException:
        db.rollback()
        raise
