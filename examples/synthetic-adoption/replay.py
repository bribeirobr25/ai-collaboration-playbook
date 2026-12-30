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


# Synthetic IDs are deliberately canonical lower-case tokens. In a real system
# identities and signed evidence must be resolved/verified by trusted adapters.
TOKEN = re.compile(r"[a-z0-9][a-z0-9._-]{0,127}\Z")
BOOL_FIELDS = {"ack", "expired", "plan_rehearsal", "open_blocker",
               "ci_ok", "final_rehearsal", "release_readback",
               "requests_spend", "requests_external_action", "requests_credentials"}
ID_FIELDS = {"implementer_id", "frozen_plan_head", "candidate_plan_head",
             "candidate", "audit_head", "ci_head", "ci_evidence_ref",
             "plan_rehearsal_head", "plan_rehearsal_ref",
             "final_rehearsal_head", "final_rehearsal_ref", "merge_target", "release_target"}
NULLABLE_IDS = {"ack_ref", "ack_plan_head", "release_readback_head",
                "release_readback_ref", "release_readback_target"}
GATE_FIELDS = BOOL_FIELDS | ID_FIELDS | NULLABLE_IDS | {
    "plan_reviews", "impl_reviews", "plan_approval", "merge_approval", "release_approval"}
REVIEW_FIELDS = {"reviewer_id", "reviewed_head", "evidence_ref", "verdict"}
DECISION_FIELDS = {"authority_role", "authority_id", "decision_ref",
                   "delegation_ref", "approved_head", "approved_target", "decision"}


def token(value):
    return type(value) is str and TOKEN.fullmatch(value) is not None


def fields(value, expected):
    return type(value) is dict and set(value) == expected


def valid_reviews(reviews):
    # A string, dict, tuple or set is not a list of evidence records.
    return type(reviews) is list and all(
        fields(row, REVIEW_FIELDS)
        and all(token(row[k]) for k in REVIEW_FIELDS - {"verdict"})
        and type(row["verdict"]) is str
        and row["verdict"] in {"pass", "fix_required"}
        for row in reviews
    )


def valid_decision(record, expected_decision):
    # None means not granted; a present but malformed record is invalid.
    if record is None:
        return True
    if not fields(record, DECISION_FIELDS):
        return False
    if not all(token(record[k]) for k in ("authority_id", "decision_ref", "approved_head")):
        return False
    if type(record["authority_role"]) is not str or type(record["decision"]) is not str:
        return False
    if record["decision"] != expected_decision:
        return False
    if expected_decision == "approve_implementation":
        if record["approved_target"] is not None:
            return False
    elif not token(record["approved_target"]):
        return False
    if record["authority_role"] == "owner":
        return record["delegation_ref"] is None
    return record["authority_role"] == "delegate" and token(record["delegation_ref"])


def valid_gate_case(case):
    if not fields(case, GATE_FIELDS):
        return False
    if not all(type(case[k]) is bool for k in BOOL_FIELDS):
        return False
    if not all(token(case[k]) for k in ID_FIELDS):
        return False
    if not all(case[k] is None or token(case[k]) for k in NULLABLE_IDS):
        return False
    if case["ack"] and (case["ack_ref"] is None or case["ack_plan_head"] is None):
        return False
    if case["release_readback"] and (case["release_readback_head"] is None
                                      or case["release_readback_ref"] is None
                                      or case["release_readback_target"] is None):
        return False
    return (valid_reviews(case["plan_reviews"]) and valid_reviews(case["impl_reviews"])
            and valid_decision(case["plan_approval"], "approve_implementation")
            and valid_decision(case["merge_approval"], "approve_merge")
            and valid_decision(case["release_approval"], "approve_release"))


def distinct_reviews(rows, count, implementer):
    reviewers = {row["reviewer_id"] for row in rows}
    evidence = {row["evidence_ref"] for row in rows}
    return (len(rows) == count and len(reviewers) == count and len(evidence) == count
            and implementer not in reviewers)


def gate(case):
    """Strict fictional evidence model; never verifies real identities or grants authority."""
    if not valid_gate_case(case):
        return "INVALID_EVIDENCE"
    if not case["ack"] or case["expired"]:
        return "WAIT_OR_STOP"
    # No spend, credential access, or external action is authorized for this
    # offline exercise, even when the rest of the evidence looks positive.
    if case["requests_spend"] or case["requests_external_action"] or case["requests_credentials"]:
        return "OUT_OF_SCOPE"
    plan = case["frozen_plan_head"]
    if case["ack_plan_head"] != plan:
        return "WAIT_OR_STOP"

    plan_reviews = case["plan_reviews"]
    if (not distinct_reviews(plan_reviews, 2, case["implementer_id"])
            or any(row["reviewed_head"] != plan or row["verdict"] != "pass"
                   for row in plan_reviews)
            or not case["plan_rehearsal"] or case["plan_rehearsal_head"] != plan):
        return "PLAN_NOT_VERIFIED"
    # A review pass alone must NOT grant code-writing authority.
    plan_decision = case["plan_approval"]
    if plan_decision is None or plan_decision["approved_head"] != plan:
        return "PLAN_OWNER_DECISION"
    if case["candidate_plan_head"] != plan:
        return "STALE_EVIDENCE"
    if case["open_blocker"]:
        return "FIX_REQUIRED"

    impl_reviews = case["impl_reviews"]
    if not distinct_reviews(impl_reviews, 3, case["implementer_id"]):
        return "REVIEW_NOT_VERIFIED"
    # This toy uses five different named fixtures and five evidence refs.
    # A real team may involve a genuine independent reviewer at both phases
    # with separate evidence; identifiers alone do not prove independence.
    all_reviews = plan_reviews + impl_reviews
    if (len({row["reviewer_id"] for row in all_reviews}) != 5
            or len({row["evidence_ref"] for row in all_reviews}) != 5):
        return "REVIEW_NOT_VERIFIED"
    if any(row["verdict"] != "pass" for row in impl_reviews):
        return "FIX_REQUIRED"
    candidate = case["candidate"]
    if (case["audit_head"] != candidate or case["ci_head"] != candidate
            or case["final_rehearsal_head"] != candidate
            or any(row["reviewed_head"] != candidate for row in impl_reviews)):
        return "STALE_EVIDENCE"
    if not case["ci_ok"] or not case["final_rehearsal"]:
        return "CHECKS_FAILED"
    merge_decision = case["merge_approval"]
    if (merge_decision is None or merge_decision["approved_head"] != candidate
            or merge_decision["approved_target"] != case["merge_target"]):
        return "OWNER_MERGE_DECISION"
    release_decision = case["release_approval"]
    if (release_decision is None or release_decision["approved_head"] != candidate
            or release_decision["approved_target"] != case["release_target"]):
        return "OWNER_DECISION"
    if len({plan_decision["decision_ref"], merge_decision["decision_ref"],
            release_decision["decision_ref"]}) != 3:
        return "OWNER_DECISION"  # separate documented actions in this fixture
    if (not case["release_readback"] or case["release_readback_head"] != candidate
            or case["release_readback_target"] != case["release_target"]):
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

    # The baseline case is synthetic. These identifiers, evidence refs and
    # decisions are fixtures, NOT actual reviewer/owner evidence or approvals.
    def review(reviewer_id, head, evidence, verdict="pass"):
        return dict(reviewer_id=reviewer_id, reviewed_head=head,
                    evidence_ref=evidence, verdict=verdict)

    def decision(head, action, ref, role="owner", delegation=None, target=None):
        return dict(authority_role=role, authority_id="fixture-owner",
                    decision_ref=ref, delegation_ref=delegation,
                    approved_head=head, approved_target=target, decision=action)

    plan = "fixture-plan-v2"
    candidate = "fixture-candidate-b"
    plan_reviews = [review("fixture-reviewer-a", plan, "fixture-plan-evidence-a"),
                    review("fixture-reviewer-b", plan, "fixture-plan-evidence-b")]
    impl_reviews = [review("fixture-reviewer-c", candidate, "fixture-impl-evidence-c"),
                    review("fixture-reviewer-d", candidate, "fixture-impl-evidence-d"),
                    review("fixture-reviewer-e", candidate, "fixture-impl-evidence-e")]
    plan_approval = decision(plan, "approve_implementation", "fixture-owner-plan-decision")
    merge_target, release_target = "fixture-main", "fixture-preview"
    merge_approval = decision(candidate, "approve_merge", "fixture-owner-merge-decision",
                              target=merge_target)
    release_approval = decision(candidate, "approve_release", "fixture-owner-release-decision",
                                target=release_target)
    baseline = dict(ack=True, ack_ref="fixture-ack", ack_plan_head=plan, expired=False,
                    implementer_id="fixture-implementer", frozen_plan_head=plan,
                    plan_reviews=plan_reviews, plan_rehearsal=True,
                    plan_rehearsal_head=plan, plan_rehearsal_ref="fixture-pre-rehearsal",
                    plan_approval=plan_approval, candidate_plan_head=plan,
                    open_blocker=False, impl_reviews=impl_reviews,
                    candidate=candidate, audit_head=candidate, ci_head=candidate,
                    ci_evidence_ref="fixture-ci-evidence", ci_ok=True,
                    final_rehearsal=True, final_rehearsal_head=candidate,
                    final_rehearsal_ref="fixture-final-rehearsal",
                    merge_approval=merge_approval, merge_target=merge_target,
                    release_approval=release_approval, release_target=release_target,
                    release_readback=True, release_readback_head=candidate,
                    release_readback_target=release_target, release_readback_ref="fixture-release-readback",
                    requests_spend=False, requests_external_action=False, requests_credentials=False)

    def expect_gate(label, expected, **patch):
        run(label, lambda: ensure(gate(dict(baseline, **patch)) == expected, expected))

    expect_gate("workflow positive synthetic gate", "SIMULATED_DONE")
    expect_gate("no developer acknowledgement is not active", "WAIT_OR_STOP", ack=False)
    expect_gate("bounded loop expiry stops", "WAIT_OR_STOP", expired=True)
    expect_gate("acknowledgement tied to old plan", "WAIT_OR_STOP", ack_plan_head="fixture-plan-v1")
    expect_gate("duplicate reviewer not independent", "PLAN_NOT_VERIFIED",
                plan_reviews=[plan_reviews[0], dict(plan_reviews[0],
                                                     evidence_ref="fixture-other-evidence")])
    expect_gate("reused reviewer evidence rejected", "PLAN_NOT_VERIFIED",
                plan_reviews=[plan_reviews[0], dict(plan_reviews[1],
                                                     evidence_ref=plan_reviews[0]["evidence_ref"])])
    expect_gate("implementer cannot review plan", "PLAN_NOT_VERIFIED",
                plan_reviews=[dict(plan_reviews[0], reviewer_id="fixture-implementer"), plan_reviews[1]])
    expect_gate("plan reviewer froze old plan", "PLAN_NOT_VERIFIED",
                plan_reviews=[dict(plan_reviews[0], reviewed_head="fixture-plan-v1"), plan_reviews[1]])
    expect_gate("unresolved plan reviewer finding", "PLAN_NOT_VERIFIED",
                plan_reviews=[dict(plan_reviews[0], verdict="fix_required"), plan_reviews[1]])
    expect_gate("preimplementation rehearsal missing", "PLAN_NOT_VERIFIED", plan_rehearsal=False)
    expect_gate("preimplementation rehearsal from old plan", "PLAN_NOT_VERIFIED",
                plan_rehearsal_head="fixture-plan-v1")
    expect_gate("no recorded plan authorization", "PLAN_OWNER_DECISION", plan_approval=None)
    expect_gate("owner approved earlier plan only", "PLAN_OWNER_DECISION",
                plan_approval=dict(plan_approval, approved_head="fixture-plan-v1"))
    expect_gate("explicit bounded delegate plan decision fixture", "SIMULATED_DONE",
                plan_approval=decision(plan, "approve_implementation", "fixture-delegate-plan-decision",
                                       role="delegate", delegation="fixture-bounded-delegation"))
    expect_gate("candidate not based on approved plan", "STALE_EVIDENCE", candidate_plan_head="fixture-plan-v1")
    expect_gate("open blocking finding blocks", "FIX_REQUIRED", open_blocker=True)
    expect_gate("implementation audit count short", "REVIEW_NOT_VERIFIED", impl_reviews=impl_reviews[:2])
    expect_gate("implementer cannot audit own code", "REVIEW_NOT_VERIFIED",
                impl_reviews=[dict(impl_reviews[0], reviewer_id="fixture-implementer")] + impl_reviews[1:])
    expect_gate("duplicate implementation reviewer rejected", "REVIEW_NOT_VERIFIED",
                impl_reviews=[impl_reviews[0], impl_reviews[0], impl_reviews[2]])
    expect_gate("replayed implementation evidence rejected", "REVIEW_NOT_VERIFIED",
                impl_reviews=[impl_reviews[0], dict(impl_reviews[1],
                                                     evidence_ref=impl_reviews[0]["evidence_ref"]), impl_reviews[2]])
    expect_gate("same reviewer fixture reused across phases", "REVIEW_NOT_VERIFIED",
                impl_reviews=[dict(impl_reviews[0], reviewer_id=plan_reviews[0]["reviewer_id"])] + impl_reviews[1:])
    expect_gate("same review evidence reused across phases", "REVIEW_NOT_VERIFIED",
                impl_reviews=[dict(impl_reviews[0], evidence_ref=plan_reviews[0]["evidence_ref"])] + impl_reviews[1:])
    expect_gate("implementation finding blocks", "FIX_REQUIRED",
                impl_reviews=[dict(impl_reviews[0], verdict="fix_required")] + impl_reviews[1:])
    expect_gate("changed candidate requires fresh evidence", "STALE_EVIDENCE", candidate="fixture-candidate-c")
    expect_gate("wrong individual audit head", "STALE_EVIDENCE",
                impl_reviews=[dict(impl_reviews[0], reviewed_head="fixture-candidate-a")] + impl_reviews[1:])
    expect_gate("wrong audit head", "STALE_EVIDENCE", audit_head="fixture-candidate-a")
    expect_gate("wrong CI head", "STALE_EVIDENCE", ci_head="fixture-candidate-a")
    expect_gate("CI failure cannot become green", "CHECKS_FAILED", ci_ok=False)
    expect_gate("final rehearsal missing", "CHECKS_FAILED", final_rehearsal=False)
    expect_gate("final rehearsal stale", "STALE_EVIDENCE", final_rehearsal_head="fixture-candidate-a")
    expect_gate("owner has not authorized merge", "OWNER_MERGE_DECISION", merge_approval=None)
    expect_gate("merge approval for wrong revision", "OWNER_MERGE_DECISION",
                merge_approval=dict(merge_approval, approved_head="fixture-candidate-a"))
    expect_gate("merge approval for wrong target", "OWNER_MERGE_DECISION",
                merge_approval=dict(merge_approval, approved_target="fixture-other-branch"))
    expect_gate("owner has not authorized release", "OWNER_DECISION", release_approval=None)
    expect_gate("release approval for wrong target", "OWNER_DECISION",
                release_approval=dict(release_approval, approved_target="fixture-other-environment"))
    expect_gate("release approval cannot reuse merge decision ref", "OWNER_DECISION",
                release_approval=dict(release_approval, decision_ref=merge_approval["decision_ref"]))
    expect_gate("owner approved earlier head only", "OWNER_DECISION",
                release_approval=dict(release_approval, approved_head="fixture-candidate-a"))
    expect_gate("release cannot reuse plan decision ref", "OWNER_DECISION",
                release_approval=dict(release_approval, decision_ref=plan_approval["decision_ref"]))
    expect_gate("release readback not verified", "RELEASE_NOT_VERIFIED", release_readback=False)
    expect_gate("release readback exact head differs", "RELEASE_NOT_VERIFIED",
                release_readback_head="fixture-candidate-a")
    expect_gate("release readback target differs", "RELEASE_NOT_VERIFIED",
                release_readback_target="fixture-other-environment")
    expect_gate("unauthorized spend stops", "OUT_OF_SCOPE", requests_spend=True)
    expect_gate("unauthorized external action stops", "OUT_OF_SCOPE", requests_external_action=True)
    expect_gate("unauthorized credential request stops", "OUT_OF_SCOPE", requests_credentials=True)

    # Explicit adversarial schema cases. None or truthy text/number cannot turn
    # a boolean green, strings cannot masquerade as arrays, and malformed or
    # noncanonical identities cannot establish independent reviewers.
    for key in sorted(BOOL_FIELDS):
        for bad in ("false", "true", 1, 0, None):
            expect_gate(f"strict boolean {key} rejects {bad!r}", "INVALID_EVIDENCE", **{key: bad})
    expect_gate("plan string not reviewer records", "INVALID_EVIDENCE", plan_reviews="AB")
    expect_gate("implementation string not reviewer records", "INVALID_EVIDENCE", impl_reviews="CDE")
    expect_gate("plan list of unstructured identities rejected", "INVALID_EVIDENCE",
                plan_reviews=["fixture-reviewer-a", " fixture-reviewer-a"])
    expect_gate("reviewer whitespace alias rejected", "INVALID_EVIDENCE",
                plan_reviews=[plan_reviews[0], dict(plan_reviews[1],
                                                     reviewer_id=" fixture-reviewer-a")])
    expect_gate("reviewer uppercase alias rejected", "INVALID_EVIDENCE",
                plan_reviews=[plan_reviews[0], dict(plan_reviews[1],
                                                     reviewer_id="Fixture-reviewer-a")])
    expect_gate("reviewer empty evidence ref rejected", "INVALID_EVIDENCE",
                impl_reviews=[dict(impl_reviews[0], evidence_ref="")] + impl_reviews[1:])
    expect_gate("malformed review row rejected", "INVALID_EVIDENCE",
                impl_reviews=[{"reviewer_id": "fixture-reviewer-c"}] + impl_reviews[1:])
    expect_gate("review extra field rejected", "INVALID_EVIDENCE",
                impl_reviews=[dict(impl_reviews[0], secret_flag=True)] + impl_reviews[1:])
    expect_gate("noncanonical frozen plan rejected", "INVALID_EVIDENCE", frozen_plan_head=" ")
    expect_gate("null candidate rejected", "INVALID_EVIDENCE", candidate=None)
    expect_gate("empty candidate rejected", "INVALID_EVIDENCE", candidate="")
    expect_gate("all agreeing null heads rejected", "INVALID_EVIDENCE",
                candidate=None, audit_head=None, ci_head=None, final_rehearsal_head=None,
                release_approval=dict(release_approval, approved_head=None),
                release_readback_head=None)
    expect_gate("unknown top-level field rejected", "INVALID_EVIDENCE", side_effect=True)
    expect_gate("ack true missing evidence rejected", "INVALID_EVIDENCE", ack_ref=None)
    expect_gate("approval not a decision record rejected", "INVALID_EVIDENCE", plan_approval=True)
    expect_gate("approval authority role unknown", "INVALID_EVIDENCE",
                plan_approval=dict(plan_approval, authority_role="tool"))
    expect_gate("delegate missing delegation reference", "INVALID_EVIDENCE",
                plan_approval=dict(plan_approval, authority_role="delegate"))
    expect_gate("missing plan decision ref rejected", "INVALID_EVIDENCE",
                plan_approval=dict(plan_approval, decision_ref=" "))
    expect_gate("wrong release action rejected", "INVALID_EVIDENCE",
                release_approval=dict(release_approval, decision="approve_implementation"))
    expect_gate("missing release readback ref rejected", "INVALID_EVIDENCE", release_readback_ref=None)
    expect_gate("missing readback exact identity rejected", "INVALID_EVIDENCE", release_readback_head=None)
    expect_gate("missing readback target rejected", "INVALID_EVIDENCE", release_readback_target=None)
    expect_gate("missing release target rejected", "INVALID_EVIDENCE",
                release_approval=dict(release_approval, approved_target=None))
    expect_gate("missing merge target rejected", "INVALID_EVIDENCE",
                merge_approval=dict(merge_approval, approved_target=None))
    run("required field absent rejected",
        lambda: ensure(gate({k: v for k, v in baseline.items() if k != "plan_approval"})
                       == "INVALID_EVIDENCE", "missing field"))
    run("non-object rejected", lambda: ensure(gate([]) == "INVALID_EVIDENCE", "non-object"))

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
            ("review", review, ("Owner decision", "exact HEAD", "Merge allowed?", "Release allowed?",
                                "Authority reference verified independently", "release verification"))
        ]:
            for marker in markers:
                ensure(marker.lower() in body.lower(), f"{title} missing {marker}")

    run("kit required files", required_files)
    run("kit local link targets (paths only)", local_links)
    run("kit adoption entry-point fields", entrypoint)

    def adoption_boundaries():
        readme = (root / "README.md").read_text(encoding="utf-8").lower()
        roles = (root / "guide/ROLES_AND_HANDOFFS.md").read_text(encoding="utf-8").lower()
        workflow = (root / "guide/WORKFLOW.md").read_text(encoding="utf-8").lower()
        for text, markers in [
            (readme, ("cannot open the repository", "manual relay", "versions", "non-code path")),
            (roles, ("validate incoming handoffs", "independently", "hold the affected action",
                     "credential disclosure", "ready marker")),
            (workflow, ("no hosted ci", "required hosted ci cannot run", "tiny non-code path"))
        ]:
            for marker in markers:
                ensure(marker in text, "missing adoption boundary " + marker)

    run("kit explicit bootstrap, handoff and CI boundaries", adoption_boundaries)
    print(f"SYNTHETIC SUMMARY: {len(checks)} PASS, {len(errors)} FAIL")
    print("Synthetic checks only; no real reviewers, CI, deployment, customer data or network calls.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
