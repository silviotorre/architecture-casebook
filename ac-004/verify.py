"""Synthetic delivery gate. Revalidate authority at the final decision.
Run with -v. Inspect decide() with pdb for the first failing predicate.
The caller supplies trusted identity and approval records from a single snapshot.
"""
from dataclasses import dataclass, replace
import unittest


@dataclass(frozen=True)
class Release:
    author: str
    artifact: str
    target: str
    policy: int


@dataclass(frozen=True)
class Approval:
    release: Release
    reviewer: str
    expires: int


def decide(candidate, approval, runner, reviewers, now, current_policy=None):
    """Fail closed for missing evidence. Return the first denial for audit."""
    if not approval or not reviewers:
        return "missing"
    if candidate.target != "production" or candidate != approval.release:
        return "scope"
    # Reject absent revisions and avoid Python's True == 1 coercion.
    if type(current_policy) is not int or type(candidate.policy) is not int or type(approval.release.policy) is not int:
        return "policy"
    if candidate.policy != current_policy:
        return "policy"
    if not candidate.author or not candidate.artifact or not approval.reviewer:
        return "identity"
    if runner != "release-bot" or runner in (candidate.author, approval.reviewer):
        return "executor"
    if candidate.author == approval.reviewer:
        return "self-review"
    if approval.reviewer not in reviewers or now >= approval.expires:
        return "authority"
    return "allow"


class Gate(unittest.TestCase):
    def setUp(self):
        self.release = Release("maker", "build-A", "production", 3)
        self.args = dict(candidate=self.release, approval=Approval(self.release, "reviewer", 20),
                         runner="release-bot", reviewers={"reviewer"}, now=19, current_policy=3)

    def check(self, expected, **changes):
        self.assertEqual(decide(**(self.args | changes)), expected)

    def test_valid(self):
        self.check("allow")

    def test_self_review(self):
        self.check("self-review", approval=Approval(self.release, "maker", 20), reviewers={"maker"})

    def test_binding(self):
        for change in (dict(artifact="build-B"), dict(target="test"), dict(policy=4), dict(author="other")):
            with self.subTest(change=change):
                self.check("scope", candidate=replace(self.release, **change))

    def test_revocation(self):
        self.check("authority", reviewers={"other"})

    def test_stale_policy(self):
        self.check("policy", current_policy=4)

    def test_missing_policy(self):
        self.check("policy", current_policy=None)
        release = replace(self.release, policy=None)
        self.check("policy", candidate=release, approval=Approval(release, "reviewer", 20))

    def test_policy_type(self):
        self.check("policy", current_policy=3.0)
        self.check("policy", approval=Approval(replace(self.release, policy=3.0), "reviewer", 20))

    def test_expiry(self):
        self.check("authority", now=20)

    def test_missing(self):
        self.check("missing", approval=None)
        self.check("missing", reviewers=None)

    def test_executor(self):
        self.check("executor", runner="maker")
        self.check("executor", runner="reviewer")


if __name__ == "__main__":
    unittest.main()
