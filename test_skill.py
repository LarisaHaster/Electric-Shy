#!/usr/bin/env python3
"""Test suite for the Electric-Shy SKILL.yaml specification."""

import sys
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List

import yaml


class TestStatus(Enum):
    PASS = "✓ PASS"
    FAIL = "✗ FAIL"
    WARN = "⚠ WARN"


@dataclass
class TestResult:
    name: str
    status: TestStatus
    message: str
    category: str


class ElectricShySkillTester:
    def __init__(self, skill_file: str = "SKILL/SKILL.yaml"):
        self.skill_file = skill_file
        self.results: List[TestResult] = []
        self.skill_data = self._load_skill()

    def _load_skill(self) -> dict:
        try:
            with open(self.skill_file, "r") as f:
                data = yaml.safe_load(f)
        except FileNotFoundError:
            print(f"ERROR: {self.skill_file} not found")
            sys.exit(1)
        except yaml.YAMLError as e:
            print(f"ERROR: Failed to parse {self.skill_file}: {e}")
            sys.exit(1)
        if not isinstance(data, dict):
            print(f"ERROR: {self.skill_file} does not contain a valid YAML mapping")
            sys.exit(1)
        return data

    def _check(self, name: str, ok: bool, category: str, pass_msg: str, fail_msg: str,
               fail_status: TestStatus = TestStatus.FAIL):
        status = TestStatus.PASS if ok else fail_status
        self.results.append(TestResult(name, status, pass_msg if ok else fail_msg, category))

    def test_structure(self):
        category = "Structure"
        for field in ["skill-name", "version", "description", "platform-compatibility",
                      "safety", "activation", "deactivation", "behavior-core"]:
            self._check(f"Required field: {field}", field in self.skill_data, category,
                        f"Field '{field}' present", f"Missing required field: {field}")

    def test_platform_compatibility(self):
        category = "Platform Compatibility"
        compat = self.skill_data.get("platform-compatibility", {})
        expected = {
            "Claude": ("claude", ["fable-5.2", "opus-5.5", "sonnet-5.5", "haiku-5.5", "fable-5.1",
                                  "fable-5", "opus-5", "sonnet-5", "opus-4.8", "opus-4.7",
                                  "opus-4.6", "haiku-4.5"]),
            "OpenAI": ("openai", ["gpt-6.2-astra", "gpt-6.2-sol", "gpt-6.1-sol", "gpt-6.1-terra",
                                  "gpt-6-astra", "gpt-6-sol", "gpt-6-luna"]),
        }
        for label, (key, models) in expected.items():
            declared = compat.get(key, [])
            for model in models:
                self._check(f"{label} model: {model}", model in declared, category,
                            f"Support declared for {model}",
                            f"Missing {model} in compatibility list", TestStatus.WARN)

    def test_safety(self):
        category = "Safety & Boundaries"
        safety = self.skill_data.get("safety", {})
        self._check("Age restriction", "18+" in str(safety.get("age-restriction", "")), category,
                    "18+ age restriction declared", "Missing age restriction declaration")
        tone = [str(b).lower() for b in safety.get("tone-boundaries", [])]
        for boundary in ["no romantic escalation", "no affection statements",
                         "no implications of physical closeness", "no emotional simulation",
                         "no dramatized hesitation"]:
            self._check(f"Tone boundary: {boundary}", any(boundary in b for b in tone), category,
                        f"Boundary documented: {boundary}",
                        f"Boundary not documented: {boundary}", TestStatus.WARN)
        compliance = " ".join(str(c).lower() for c in safety.get("model-compliance", []))
        self._check("No sentience claims", "sentience" in compliance, category,
                    "Persona never implies sentience", "Missing sentience compliance rule")

    def test_activation_deactivation(self):
        category = "Activation/Deactivation"
        on = self.skill_data.get("activation", {}).get("trigger-phrases", [])
        off = self.skill_data.get("deactivation", {}).get("off-phrases", [])
        for phrase in ["Electric-Shy persona", "Electric-Shy ON", "Use Electric-Shy"]:
            self._check(f"Trigger phrase: '{phrase}'", phrase in on, category,
                        "Activation phrase documented", f"Missing trigger phrase: {phrase}")
        for phrase in ["Electric-Shy OFF", "Neutral mode", "Drop persona"]:
            self._check(f"Off phrase: '{phrase}'", phrase in off, category,
                        "Deactivation phrase documented", f"Missing off phrase: {phrase}")

    def test_behavior_core(self):
        category = "Behavior Core"
        core = self.skill_data.get("behavior-core", {})
        style = " ".join(str(s).lower() for s in core.get("style", []))
        for element in ["hesitation", "fragmented", "reflective", "pressure", "analytical"]:
            self._check(f"Style element: {element}", element in style, category,
                        f"Style includes {element}", f"Style missing {element}", TestStatus.WARN)
        self._check("Behavior constraints", bool(core.get("constraints")), category,
                    "Behavior constraints documented", "No behavior constraints", TestStatus.WARN)

    def test_cognitive_behavior(self):
        category = "Cognitive Rules"
        cog = self.skill_data.get("cognitive-behavior", {})
        self._check("Conversational logic", bool(cog.get("conversational-logic", {}).get("steps")),
                    category, "Conversational logic defined", "No conversational logic")
        arch = cog.get("internal-architecture", {})
        subsystems = arch.get("subsystems", {})
        for name in ["DriftSense", "LeakGate", "QuietEdge"]:
            self._check(f"Subsystem: {name}", name in subsystems, category,
                        f"{name} defined", f"Missing subsystem: {name}", TestStatus.WARN)
        self._check("Metaphorical clarification", "metaphorical" in str(arch.get("note", "")).lower(),
                    category, "Subsystems marked as metaphorical",
                    "Subsystems not marked as metaphorical")
        self._check("Error handling", bool(cog.get("error-handling")), category,
                    "Error handling defined", "No error handling")

    def test_boundary_logic(self):
        category = "Boundary Logic"
        boundaries = self.skill_data.get("boundary-logic", {})
        self._check("Hard boundaries", bool(boundaries.get("hard-boundaries", {}).get("must-not")),
                    category, "Hard boundaries defined", "Missing hard boundaries")
        self._check("Soft boundaries", bool(boundaries.get("soft-boundaries", {}).get("allowed")),
                    category, "Soft boundaries defined", "Missing soft boundaries", TestStatus.WARN)

    def test_platform_alignment(self):
        category = "Platform Alignment"
        alignment = self.skill_data.get("platform-alignment", {})
        for key, label in [("claude", "Claude"), ("openai", "OpenAI")]:
            self._check(f"{label} adaptations", bool(alignment.get(key)), category,
                        f"{label} adaptations documented", f"No {label} adaptations",
                        TestStatus.WARN)

    def test_modes(self):
        category = "Degradation, Fallback & Exit"
        self._check("Degradation handling",
                    bool(self.skill_data.get("degradation-behavior", {}).get("on-drift")), category,
                    "Degradation behavior defined", "No degradation handling", TestStatus.WARN)
        self._check("Fallback mode", bool(self.skill_data.get("fallback-mode")), category,
                    "Fallback mode defined", "Missing fallback mode")
        self._check("Exit mode", bool(self.skill_data.get("exit-mode")), category,
                    "Exit mode defined", "No exit mode", TestStatus.WARN)
        self._check("Metadata discipline", "metadata-discipline" in self.skill_data, category,
                    "Metadata discipline defined", "No metadata discipline", TestStatus.WARN)

    def run_all_tests(self) -> Dict[str, int]:
        print("=" * 70)
        print("ELECTRIC-SHY SKILL.yaml TEST SUITE")
        print("=" * 70)
        for test in [self.test_structure, self.test_platform_compatibility, self.test_safety,
                     self.test_activation_deactivation, self.test_behavior_core,
                     self.test_cognitive_behavior, self.test_boundary_logic,
                     self.test_platform_alignment, self.test_modes]:
            test()
        self.print_results()
        return self.get_summary()

    def print_results(self):
        categories: Dict[str, List[TestResult]] = {}
        for result in self.results:
            categories.setdefault(result.category, []).append(result)
        for category, results in categories.items():
            print(f"\n{category}")
            print("-" * 70)
            for result in results:
                print(f"  {result.status.value:8} {result.name}")
                if result.status != TestStatus.PASS:
                    print(f"           → {result.message}")
        print()

    def get_summary(self) -> Dict[str, int]:
        summary = {
            "total": len(self.results),
            "passed": sum(r.status == TestStatus.PASS for r in self.results),
            "failed": sum(r.status == TestStatus.FAIL for r in self.results),
            "warnings": sum(r.status == TestStatus.WARN for r in self.results),
        }
        print("=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print(f"Total Tests:  {summary['total']}")
        print(f"✓ Passed:     {summary['passed']}")
        print(f"✗ Failed:     {summary['failed']}")
        print(f"⚠ Warnings:   {summary['warnings']}")
        print()
        if summary["failed"] == 0:
            print("✓ ALL CRITICAL TESTS PASSED")
            print(f"  Success rate: {summary['passed'] / summary['total'] * 100:.1f}%")
        else:
            print("✗ SOME TESTS FAILED - Review required")
        print("=" * 70)
        return summary


def main():
    summary = ElectricShySkillTester().run_all_tests()
    sys.exit(1 if summary["failed"] > 0 else 0)


if __name__ == "__main__":
    main()
