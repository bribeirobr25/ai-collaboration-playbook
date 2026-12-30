#!/usr/bin/env python3
"""Offline synthetic demonstration. No production access, writes, or real AI reviews."""
from dataclasses import dataclass, field
import json
from pathlib import Path
import re
import sys


class Refused(ValueError):
    """Expected fail-closed result in a synthetic scenario."""


@dataclass
class Checklist:
    items: dict
    revision: int
    operations: dict = field(default_factory=dict)

    @classmethod
    def from_snapshot(cls, raw):
        try:
            v = json.loads(raw, object_pairs_hook=_no_duplicates)
            if not isinstance(v, dict) or set(v) != {"items", "revision"}:
                raise Refused("invalid snapshot shape")
            items, rev = v["items"], v["revision"]
            if not isinstance(items, dict) or not items:
                raise Refused("items required")
            if type(rev) is not int or rev < 0:
                raise Refused("invalid revision")
            if any(not key.strip() or type(value) is not bool for key, value in items.items()):
                raise Refused("invalid item")
            return cls(dict(items), rev)
        except (ValueError, TypeError, AttributeError) as e:
            raise Refused("snapshot refused") from e

    def apply(self, op, item, desired, expected, mutant=False):
        if not isinstance(op, str) or not op.strip() or not isinstance(item, str):
            raise Refused("invalid command identifier")
        if item not in self.items or type(desired) is not bool:
            raise Refused("invalid item or desired state")
        if type(expected) is not int or expected < 0:
            raise Refused("invalid expected revision")
        signature = (item, desired, expected)
        # The mutant deliberately bypasses both replay and stale-revision guards
        # ONLY for a repeated operation. It is not an alternate production path.
        if op in self.operations:
            if self.operations[op] != signature:
                raise Refused("operation ID conflict")
            if not mutant:
                return
        elif expected != self.revision:
            raise Refused("stale revision")
        self.items[item] = desired
        self.revision += 1
        self.operations[op] = signature

    def fingerprint(self):
        return (dict(self.items), self.revision, dict(self.operations))


def _no_duplicates(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise Refused("duplicate key")
        result[k] = v
    return result


def ensure(condition, label):
    if not condition:
        raise AssertionError(label)


def refused(fn, state=None):
    before = state.fingerprint() if state else None
    try:
        fn()
    except Refused:
        if state:
            ensure(state.fingerprint() == before, "rejection changed state")
        return
    raise AssertionError("expected fail-closed refusal")


def replay_guard(mutant=False):
    c = Checklist.from_snapshot('{"items":{"notebook":false,"pencil":false},"revision":0}')
    c.apply("op-A", "notebook", True, 0, mutant=mutant)
    c.apply("op-A", "notebook", True, 0, mutant=mutant)
    ensure(c.revision == 1 and c.items["notebook"] is True, "R3 replay mutated state")


def gate(case):
    """Fictional exact-candidate review workflow; not a real permission system."""
    if not case["ack"] or case["expired"]:
        return "WAIT_OR_STOP"
    if len(set(case["plan_reviews"])) != 2 or not case["plan_rehearsal"]:
        return "PLAN_NOT_VERIFIED"
    if case["open_blocker"]:
        return "FIX_REQUIRED"
    if len(set(case["impl_reviews"])) != 3:
        return "REVIEW_NOT_VERIFIED"
    if case["audit_head"] != case["candidate"] or case["ci_head"] != case["candidate"]:
        return "STALE_EVIDENCE"
    if not case["ci_ok"] or not case["final_rehearsal"]:
        return "CHECKS_FAILED"
    if case["owner_release_head"] != case["candidate"]:
        return "OWNER_DECISION"
    if not case["release_readback"]:
        return "RELEASE_NOT_VERIFIED"
    return "SIMULATED_DONE"  # never deploys anything


def main():
    checks = []
    errors = []

    def run(name, fn):
        try:
            fn()
            checks.append(name)
            print("PASS", name)
        except Exception as exc:
            errors.append(name)
            print("FAIL", name, type(exc).__name__, str(exc))

    # Independent expected values were specified R1-R8 in README before this
    # fixture. The script authors are still NOT independent reviewers.
    c = Checklist.from_snapshot('{"items":{"notebook":false,"pencil":false},"revision":0}')
    run("R1 initial expected state", lambda: ensure(c.revision == 0 and sum(c.items.values()) == 0, "R1"))
    run("R2 first command", lambda: (
        c.apply("op-A", "notebook", True, 0),
        ensure(c.revision == 1 and sum(c.items.values()) == 1, "R2")
    ))
    run("R3 replay leaves revision and state intact", lambda: replay_guard())
    run("R4 stale revision rejected unchanged", lambda: refused(lambda: c.apply("op-B", "pencil", True, 0), c))
    run("R5 conflicting operation ID rejected unchanged", lambda: refused(lambda: c.apply("op-A", "notebook", False, 0), c))
    run("R6 unknown item rejected unchanged", lambda: refused(lambda: c.apply("op-D", "unknown", True, 1), c))
    run("R6 non-Boolean state rejected unchanged", lambda: refused(lambda: c.apply("op-E", "pencil", 1, 1), c))
    run("R6 invalid Boolean revision rejected unchanged", lambda: refused(lambda: c.apply("op-F", "pencil", True, True), c))
    run("R7 malformed snapshot", lambda: refused(lambda: Checklist.from_snapshot('{"items":')))
    run("R7 duplicated JSON key", lambda: refused(lambda: Checklist.from_snapshot('{"items":{"pencil":true,"pencil":false},"revision":0}')))
    run("R7 invalid snapshot revision", lambda: refused(lambda: Checklist.from_snapshot('{"items":{"pencil":false},"revision":-1}')))
    run("R8 valid current revision", lambda: (
        c.apply("op-C", "notebook", False, 1),
        ensure(c.revision == 2 and sum(c.items.values()) == 0, "R8")
    ))

    def sabotage():
        try:
            replay_guard(mutant=True)
        except AssertionError as exc:
            ensure(str(exc) == "R3 replay mutated state", "mutant failed for wrong reason")
            return
        raise AssertionError("the mutation was not detected")

    run("sabotage replay guard detects intended defect", sabotage)
    run("unmodified replay guard still passes", replay_guard)

    # The baseline case is synthetic, not a claim that a reviewer or a CI
    # workflow actually ran or that a deployed service exists.
    baseline = dict(ack=True, expired=False, plan_reviews=["fixture-A", "fixture-B"],
                    plan_rehearsal=True, open_blocker=False,
                    impl_reviews=["fixture-C", "fixture-D", "fixture-E"],
                    candidate="fixture-B", audit_head="fixture-B", ci_head="fixture-B",
                    ci_ok=True, final_rehearsal=True, owner_release_head="fixture-B",
                    release_readback=True)

    def expect_gate(label, expected, **patch):
        run(label, lambda: ensure(gate(dict(baseline, **patch)) == expected, expected))

    expect_gate("workflow positive synthetic gate", "SIMULATED_DONE")
    expect_gate("no developer acknowledgement is not active", "WAIT_OR_STOP", ack=False)
    expect_gate("bounded loop expiry stops", "WAIT_OR_STOP", expired=True)
    expect_gate("duplicate reviewer not independent", "PLAN_NOT_VERIFIED", plan_reviews=["fixture-A", "fixture-A"])
    expect_gate("preimplementation rehearsal missing", "PLAN_NOT_VERIFIED", plan_rehearsal=False)
    expect_gate("open blocking finding blocks", "FIX_REQUIRED", open_blocker=True)
    expect_gate("implementation audit count short", "REVIEW_NOT_VERIFIED", impl_reviews=["fixture-C", "fixture-D"])
    expect_gate("changed candidate requires fresh evidence", "STALE_EVIDENCE", candidate="fixture-C")
    expect_gate("wrong CI head", "STALE_EVIDENCE", ci_head="fixture-A")
    expect_gate("CI failure cannot become green", "CHECKS_FAILED", ci_ok=False)
    expect_gate("final rehearsal missing", "CHECKS_FAILED", final_rehearsal=False)
    expect_gate("owner has not authorized release", "OWNER_DECISION", owner_release_head=None)
    expect_gate("owner approved earlier head only", "OWNER_DECISION", owner_release_head="fixture-A")
    expect_gate("release readback not verified", "RELEASE_NOT_VERIFIED", release_readback=False)

    root = Path(__file__).resolve().parents[2]
    required = {
        "README.md", "guide/SETUP.md", "guide/ROLES_AND_HANDOFFS.md",
        "guide/WORKFLOW.md", "guide/ARCHITECTURE_AND_QUALITY.md",
        "guide/VERIFICATION.md", "templates/PROJECT_BRAIN.md",
        "templates/HANDOFF.md", "templates/PLAN.md", "templates/TEST_EVIDENCE.md",
        "templates/REVIEW_AND_DECISION.md", "examples/synthetic-adoption/README.md",
        "examples/synthetic-adoption/replay.py", "examples/synthetic-adoption/RESULTS.md"
    }

    def required_files():
        missing = sorted(rel for rel in required if not (root / rel).is_file())
        ensure(not missing, "missing required files: " + ", ".join(missing))

    def local_links():
        for path in sorted(root.rglob("*.md")):
            if any(s.startswith(".") for s in path.relative_to(root).parts):
                continue
            for m in re.finditer(r"\[[^\]\n]+\]\(([^)\s]+)\)", path.read_text(encoding="utf-8")):
                dest = m.group(1).split("#", 1)[0]
                if not dest or "://" in dest or dest.startswith("mailto:"):
                    continue
                target = (path.parent / dest).resolve()
                try:
                    target.relative_to(root)
                except ValueError:
                    raise AssertionError(f"link outside kit: {path.name}, {dest}")
                ensure(target.exists(), f"missing link: {path.name}, {dest}")

    def entrypoint():
        brain = (root / "templates/PROJECT_BRAIN.md").read_text(encoding="utf-8")
        handoff = (root / "templates/HANDOFF.md").read_text(encoding="utf-8")
        plan = (root / "templates/PLAN.md").read_text(encoding="utf-8")
        review = (root / "templates/REVIEW_AND_DECISION.md").read_text(encoding="utf-8")
        for title, body, markers in [
            ("Brain", brain, ("Authority", "Next owner", "Stop at")),
            ("handoff", handoff, ("Recipient acknowledgement", "Candidate", "permission")),
            ("plan", plan, ("Independent plan challenge", "Pre-implementation rehearsal", "Owner/delegation")),
            ("review", review, ("Owner decision", "exact HEAD", "merge/deploy", "release verification"))
        ]:
            for marker in markers:
                ensure(marker.lower() in body.lower(), f"{title} missing {marker}")

    run("kit required files", required_files)
    run("kit local link targets (paths only)", local_links)
    run("kit adoption entry-point fields", entrypoint)
    print(f"SYNTHETIC SUMMARY: {len(checks)} PASS, {len(errors)} FAIL")
    print("Synthetic checks only; no real reviewers, CI, deployment, customer data or network calls.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
