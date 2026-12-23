"""Sequential reference state machine. Each public transition models one atomic step.

Replay event orders with python verify.py -v. No persistence or actual locking.
"""


def as_known(records, instant, cutoff):
    """Overlay only the visible assertions covering this valid instant."""
    visible = [(stamp, value) for start, end, stamp, value in records
               if start <= instant < end and stamp <= cutoff]
    if not visible:
        return None
    latest, result = max(visible, key=lambda row: row[0])
    if any(value != result for stamp, value in visible if stamp == latest):
        raise ValueError("ambiguous assertion at latest visible stamp")
    return result


def focal(values, passes):
    """Apply a radius-one sum repeatedly with zero at each outside edge."""
    for _ in range(passes):
        padded = [0] + values + [0]
        values = [sum(padded[i:i+3]) for i in range(len(values))]
    return values


def tiled(values, cut, halo):
    result = []
    for lo, hi in [(0, cut), (cut, len(values))]:
        start = max(0, lo-halo)
        chunk = values[start:hi+halo]
        result.extend(focal(chunk, 2)[lo-start:hi-start])
    return result


class Ledger:
    def __init__(self, expected):
        self.expected = frozenset(expected)
        self.objects = {}
        self.receipts = {}
        self.sealed = False
        self.generation = 1
        self.epoch = 0
        self.pending = set()
        self.cleared = 0
        self.approved = []
        self.conflicts = set()
        self.quarantine = set()
        self.dispositions = {}

    def stage(self, version, digest):
        if version in self.objects:
            raise ValueError("version reuse")
        self.objects[version] = ("live", digest)

    def release(self, key, version, reason):
        """Model an authorized retention decision, independent of approval."""
        if not reason.strip() or (key, version) not in self.quarantine:
            raise ValueError("missing disposition or hold")
        self.quarantine.remove((key, version))
        self.dispositions[key, version] = reason

    def reclaim(self, version, lease=False, hold=False):
        status, digest = self.objects[version]
        if any(v == version for _, v in self.quarantine):
            return False
        if lease or hold or status != "live" or version in self.receipts.values():
            return False
        self.objects[version] = ("tombstone", digest)
        return True

    def delete(self, version):
        status, digest = self.objects[version]
        if status not in ("tombstone", "deleted"):
            raise ValueError("unfenced deletion")
        self.objects[version] = ("deleted", digest)

    def accept(self, key, version, generation, trusted=True):
        if not trusted or key not in self.expected:
            return "reject"
        status, digest = self.objects[version]
        if key in self.receipts:
            if self.objects[self.receipts[key]][1] == digest:
                return "lookup"
            if status != "live":
                return "reject"
            if (key, version) not in self.dispositions:
                self.quarantine.add((key, version))
            if (key, digest) not in self.conflicts:
                self.conflicts.add((key, digest))
                self.change()
            return "quarantine"
        if self.sealed or generation != self.generation or status != "live":
            return "reject"
        self.receipts[key] = version
        return "accepted"

    def seal(self):
        if self.sealed or self.conflicts or self.receipts.keys() != self.expected:
            return False
        self.sealed = True
        return True

    def change(self):
        self.epoch += 1
        self.pending.add(self.epoch)

    def review(self, epoch, unaffected):
        self.pending.remove(epoch)
        # Impact on this recommendation requires a fresh recommendation.
        if not unaffected:
            self.cleared = None
        elif not self.pending and self.cleared is not None:
            self.cleared = self.epoch

    def approve(self, epoch, authorized=True):
        if (not authorized or not self.sealed or self.pending or self.conflicts
                or epoch != self.epoch or self.cleared != epoch or self.approved):
            return False
        self.approved.append(epoch)
        return True

    def current(self):
        return bool(self.approved and not self.conflicts and not self.pending and self.cleared == self.epoch)
