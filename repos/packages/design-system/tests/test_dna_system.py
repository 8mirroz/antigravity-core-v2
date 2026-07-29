"""Unit and Integration tests for Two-layer Client Design DNA (agds-dna)."""

import json
import os
import shutil
import tempfile
import unittest

from antigravity_design_system.dna.engine import (
    DecisionConflictError,
    DNAEngineError,
    approve_decision,
    audit_drift,
    build_effective,
    import_legacy_profile,
    init_profile,
    propose_decision,
    record_feedback,
    reject_decision,
)
from antigravity_design_system.dna.storage import (
    load_baseline,
    load_decisions,
    load_effective,
    load_feedback_events,
    load_implementation,
)


class DNASystemTests(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp_dir, ignore_errors=True)

    def test_init_and_baseline_provenance(self):
        """Valid init creates baseline with SHA-256 provenance and effective profile."""
        baseline, effective, mapping = init_profile(self.tmp_dir)

        self.assertTrue(os.path.exists(os.path.join(self.tmp_dir, ".design", "design-dna.json")))
        self.assertTrue(os.path.exists(os.path.join(self.tmp_dir, ".design", "effective-design-dna.json")))
        self.assertTrue(os.path.exists(os.path.join(self.tmp_dir, ".design", "implementation.json")))

        self.assertIsNotNone(baseline.sha256)
        self.assertGreater(len(baseline.sha256), 10)
        self.assertEqual(effective.baseline_sha256, baseline.sha256)
        self.assertEqual(len(effective.approved_decisions), 0)

    def test_invalid_import_rejected(self):
        """Invalid baseline input throws ValueError."""
        with self.assertRaises(ValueError):
            init_profile(self.tmp_dir, baseline_source="not-a-dictionary")

    def test_record_feedback_immutability(self):
        """Record feedback appends to log and leaves baseline/effective unchanged."""
        baseline, effective_before, _ = init_profile(self.tmp_dir)

        event = record_feedback(
            base_dir=self.tmp_dir,
            author="Client Lead",
            scope="colors.primary",
            feedback="Colors are too dark",
            evidence="screenshot.png",
        )

        self.assertTrue(event.id.startswith("fb-"))
        events = load_feedback_events(self.tmp_dir)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0].feedback, "Colors are too dark")

        # Verify baseline and effective are unchanged
        baseline_after = load_baseline(self.tmp_dir)
        effective_after = load_effective(self.tmp_dir)
        self.assertEqual(baseline.to_dict(), baseline_after.to_dict())
        self.assertEqual(effective_before.tokens, effective_after.tokens)

    def test_proposal_and_approval_workflow(self):
        """Proposal creates verifiable patch record; Approval updates effective profile."""
        init_profile(self.tmp_dir)

        fb_event = record_feedback(
            base_dir=self.tmp_dir,
            author="Client",
            scope="colors.primary",
            feedback="Change primary color to blue",
        )

        proposal = propose_decision(
            base_dir=self.tmp_dir,
            author="Design Lead",
            scope="colors.primary",
            patch={"tokens.colors.primary.hex": "#2563EB"},
            feedback_id=fb_event.id,
            reason="Approved client request",
        )

        # Before approval, effective is unchanged
        eff_before = load_effective(self.tmp_dir)
        self.assertNotEqual(eff_before.tokens["colors"]["primary"]["hex"], "#2563EB")

        # Approve proposal
        approved = approve_decision(
            base_dir=self.tmp_dir,
            decision_id=proposal.id,
            approver="Design Lead",
        )
        self.assertEqual(approved.status, "approved")

        # After approval, effective profile reflects patch
        eff_after = load_effective(self.tmp_dir)
        self.assertEqual(eff_after.tokens["colors"]["primary"]["hex"], "#2563EB")
        self.assertIn(proposal.id, eff_after.approved_decisions)

    def test_conflict_detection_requires_explicit_supersedes(self):
        """Conflicting approval fails unless supersedes explicitly references conflicting decision."""
        init_profile(self.tmp_dir)

        prop1 = propose_decision(
            base_dir=self.tmp_dir,
            author="Design Lead 1",
            scope="colors.primary",
            patch={"tokens.colors.primary.hex": "#111111"},
        )
        approve_decision(self.tmp_dir, prop1.id, approver="Lead")

        prop2 = propose_decision(
            base_dir=self.tmp_dir,
            author="Design Lead 2",
            scope="colors.primary",
            patch={"tokens.colors.primary.hex": "#222222"},
        )

        # Without supersedes, approval must raise DecisionConflictError
        with self.assertRaises(DecisionConflictError):
            approve_decision(self.tmp_dir, prop2.id, approver="Lead")

        # With explicit supersedes, approval succeeds
        app2 = approve_decision(self.tmp_dir, prop2.id, approver="Lead", supersedes=[prop1.id])
        self.assertEqual(app2.status, "approved")

        eff = load_effective(self.tmp_dir)
        self.assertEqual(eff.tokens["colors"]["primary"]["hex"], "#222222")
        self.assertIn(prop2.id, eff.approved_decisions)
        self.assertNotIn(prop1.id, eff.approved_decisions)

    def test_rejection_workflow(self):
        """Rejected decision does not alter effective profile."""
        init_profile(self.tmp_dir)

        prop = propose_decision(
            base_dir=self.tmp_dir,
            author="Designer",
            scope="radii.sm",
            patch={"tokens.radii.sm": "99px"},
        )

        rejected = reject_decision(
            base_dir=self.tmp_dir,
            decision_id=prop.id,
            author="Design Lead",
            reason="Unsuitable radius",
        )
        self.assertEqual(rejected.status, "rejected")

        eff = load_effective(self.tmp_dir)
        self.assertEqual(eff.tokens["radii"]["sm"], "4px")

    def test_audit_drift_classification(self):
        """Audit classifies mechanical, judgment, and needs-review findings."""
        # Create css file with mismatch
        css_dir = os.path.join(self.tmp_dir, "src", "styles")
        os.makedirs(css_dir, exist_ok=True)
        css_path = os.path.join(css_dir, "theme.css")
        with open(css_path, "w", encoding="utf-8") as f:
            f.write(":root {\n  --color-primary: #000000;\n  --custom-unmapped-color: #ff00ff;\n}\n")

        init_profile(self.tmp_dir, code_paths=["src/styles/theme.css"])
        record_feedback(self.tmp_dir, author="User", scope="general", feedback="Feedback without decision")

        report = audit_drift(self.tmp_dir, strict=False)
        self.assertEqual(report.status, "warning")

        types = {f.type for f in report.findings}
        self.assertIn("mechanical", types)  # CSS value mismatch for --color-primary
        self.assertIn("judgment", types)    # unmapped variable --custom-unmapped-color
        self.assertIn("needs-review", types) # unactioned feedback

    def test_e2e_fixture_lifecycle(self):
        """E2E lifecycle: init -> feedback -> propose -> approve -> build -> audit."""
        # Step 1: Init with custom baseline
        custom_baseline = {
            "tokens": {
                "colors": {"primary": {"hex": "#0055FF", "role": "Brand Blue"}},
                "radii": {"md": "6px"},
            }
        }
        css_dir = os.path.join(self.tmp_dir, "styles")
        os.makedirs(css_dir, exist_ok=True)
        css_file = os.path.join(css_dir, "theme.css")
        with open(css_file, "w", encoding="utf-8") as f:
            f.write(":root {\n  --color-primary: #0055FF;\n  --radius-md: 6px;\n}\n")

        init_profile(self.tmp_dir, baseline_source=custom_baseline, code_paths=["styles/theme.css"])

        # Audit initial state -> should pass
        report1 = audit_drift(self.tmp_dir)
        self.assertEqual(report1.summary["mechanical"], 0)

        # Step 2: Feedback
        fb = record_feedback(self.tmp_dir, author="Client", scope="colors.primary", feedback="Make primary red")

        # Step 3: Proposal
        prop = propose_decision(
            self.tmp_dir,
            author="Lead",
            scope="colors.primary",
            patch={"tokens.colors.primary.hex": "#FF0000"},
            feedback_id=fb.id,
        )

        # Step 4: Approval
        approve_decision(self.tmp_dir, prop.id, approver="Client Lead")

        # Step 5: Update CSS file to reflect approved decision
        with open(css_file, "w", encoding="utf-8") as f:
            f.write(":root {\n  --color-primary: #FF0000;\n  --radius-md: 6px;\n}\n")

        # Step 6: Final audit
        report2 = audit_drift(self.tmp_dir)
        self.assertEqual(report2.summary["mechanical"], 0)
        self.assertEqual(report2.summary["needs_review"], 0)
        eff = load_effective(self.tmp_dir)
        self.assertEqual(eff.tokens["colors"]["primary"]["hex"], "#FF0000")


if __name__ == "__main__":
    unittest.main()
