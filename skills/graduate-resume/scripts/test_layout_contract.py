#!/usr/bin/env python3
"""Phase 47 frozen layout and Typst emission contract."""

from __future__ import annotations

import contextlib
import hashlib
import io
import json
import sys
import unittest
from dataclasses import replace
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import graduate_resume_cli as cli
from graduate_resume_layout import (
    LAYOUT_PLAN_INVALID,
    LAYOUT_UNSATISFIABLE,
    PhotoAsset,
    THEME_SPECS,
    build_frozen_resume_plan,
    resolve_theme,
)
from graduate_resume_typst import emit_typst, typst_content


class LayoutContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.document = cli.load_resume(str(SKILL_ROOT / "fixtures" / "valid-no-photo.md"))
        cli.validate_document(self.document)
        self.font_hash = "a" * 64

    def test_measurement_and_short_auto_plan_are_frozen(self) -> None:
        measurement = SKILL_ROOT / "templates" / "layout-measurement.json"
        raw = measurement.read_bytes()
        config = json.loads(raw)
        self.assertTrue(config["measurement_version"])
        self.assertEqual(set(config["themes"]), set(THEME_SPECS))
        for values in config["themes"].values():
            self.assertEqual(values["one_page_clear_max"], 0.88)
            self.assertEqual(values["one_page_critical_max"], 0.94)
            self.assertEqual(values["two_page_min_page_utilization"], 0.25)
            self.assertEqual(values["epsilon_mm"], 0.1)
        plan = build_frozen_resume_plan(self.document.data, resolve_theme("conservative"), "no-photo", None, self.font_hash, "auto")
        self.assertEqual(plan.page_count, 1)
        self.assertEqual(plan.recommendation.recommended_pages, 1)
        self.assertEqual(plan.measurement_hash, hashlib.sha256(raw).hexdigest())
        self.assertEqual(plan.pages[0].utilization, (plan.pages[0].used_height_mm + 0.1) / plan.pages[0].usable_height_mm)
        self.assertEqual(plan.pages[0].containers[0], "profile")
        self.assertLessEqual(plan.pages[0].elastic_gap_mm, 10)
        self.assertGreaterEqual(plan.pages[0].elastic_gap_mm, 0)
        self.assertTrue(any(container.section == "education" for container in plan.containers))

    def test_forced_two_pages_can_be_sparse(self) -> None:
        plan = build_frozen_resume_plan(self.document.data, resolve_theme("conservative"), "no-photo", None, self.font_hash, "2")
        self.assertEqual(plan.page_count, 2)
        self.assertEqual(plan.recommendation.recommended_pages, 1)
        self.assertEqual(plan.recommendation.comparison_pages, 1)
        self.assertTrue(plan.recommendation.advisory)
        self.assertEqual(len(plan.pages), 2)

    def test_two_column_themes_never_fall_back_to_single_column(self) -> None:
        for theme in ("modern", "expressive"):
            with self.subTest(theme=theme):
                plan = build_frozen_resume_plan(self.document.data, resolve_theme(theme), "no-photo", None, self.font_hash, "auto")
                self.assertTrue(all(page.composition.sidebar_sections and page.composition.sidebar_width_mm > 0 for page in plan.pages))
                bad_page = replace(plan.pages[0], composition=replace(plan.pages[0].composition, sidebar_sections=(), sidebar_width_mm=0))
                with self.assertRaises(cli.CliError) as tampered:
                    replace(plan, pages=(bad_page,)).validate(self.document.data)
                self.assertEqual(tampered.exception.code, LAYOUT_PLAN_INVALID)
                with self.assertRaises(cli.CliError) as insufficient:
                    build_frozen_resume_plan(self.document.data, resolve_theme(theme), "no-photo", None, self.font_hash, "2")
                self.assertEqual(insufficient.exception.code, LAYOUT_UNSATISFIABLE)

    def test_theme_photo_policy_and_plan_tampering_fail_closed(self) -> None:
        for theme in THEME_SPECS.values():
            plan = build_frozen_resume_plan(self.document.data, theme, "no-photo", None, self.font_hash, "auto")
            self.assertEqual(plan.photo_fit, "contain")
            self.assertEqual(plan.crop_policy, "forbid")
            self.assertLessEqual(theme.photo_slot.width_mm, 35)
            self.assertLessEqual(theme.photo_slot.height_mm, 49)
        plan = build_frozen_resume_plan(self.document.data, resolve_theme("conservative"), "no-photo", None, self.font_hash, "auto")
        with self.assertRaises(cli.CliError) as raised:
            plan.validate({**self.document.data, "candidate": {}})
        self.assertEqual(raised.exception.code, LAYOUT_PLAN_INVALID)

    def test_frozen_page_topology_and_photo_mode_must_match_plan(self) -> None:
        pressure = cli.load_resume(str(SKILL_ROOT / "fixtures" / "layout" / "pressure-two-pages.md"))
        cli.validate_document(pressure)
        plan = build_frozen_resume_plan(
            pressure.data, resolve_theme("conservative"), "no-photo", None,
            self.font_hash, "2",
        )
        facts = {"__verified__": True, **pressure.data}
        first_page, second_page = plan.pages
        moved_id = second_page.containers[0]
        forged_container = next(container for container in plan.containers if container.id == moved_id)
        variants = {
            "removed": replace(plan, pages=(replace(first_page, containers=first_page.containers[:-1]), second_page)),
            "duplicated": replace(plan, pages=(replace(first_page, containers=first_page.containers + (first_page.containers[-1],)), second_page)),
            "moved": replace(plan, pages=(replace(first_page, containers=first_page.containers + (moved_id,)), replace(second_page, containers=second_page.containers[1:]))),
            "forged-page": replace(plan, containers=tuple(
                replace(container, page_number=1) if container.id == forged_container.id else container
                for container in plan.containers
            )),
        }
        for name, tampered in variants.items():
            with self.subTest(tampering=name):
                for entrypoint in (lambda: tampered.validate(pressure.data), lambda: emit_typst(tampered, facts)):
                    with self.assertRaises(cli.CliError) as raised:
                        entrypoint()
                    self.assertEqual(raised.exception.code, LAYOUT_PLAN_INVALID)
        for photo_mode, photo in (("photo", None), ("no-photo", PhotoAsset("media/student-photo.jpg"))):
            with self.subTest(photo_mode=photo_mode):
                with self.assertRaises(cli.CliError) as raised:
                    build_frozen_resume_plan(self.document.data, resolve_theme("conservative"), photo_mode, photo, self.font_hash, "auto")
                self.assertEqual(raised.exception.code, LAYOUT_PLAN_INVALID)

    def test_verified_fields_are_independent_and_unique_per_container(self) -> None:
        pressure = cli.load_resume(str(SKILL_ROOT / "fixtures" / "layout" / "pressure-two-pages.md"))
        cli.validate_document(pressure)
        plan = build_frozen_resume_plan(
            pressure.data, resolve_theme("modern"), "no-photo", None,
            self.font_hash, "2",
        )
        for section in ("education", "skills", "certificates", "projects", "training", "experience"):
            containers = [container for container in plan.containers if container.section == section]
            self.assertTrue(containers, section)
            for container in containers:
                values = [value for _, value in container.fields]
                self.assertEqual(len(values), len(set(values)))
                if len(values) > 1:
                    self.assertTrue(all(values[0] not in value for value in values[1:]))

    def test_typst_emitter_uses_only_verified_frozen_plan(self) -> None:
        plan = build_frozen_resume_plan(self.document.data, resolve_theme("conservative"), "no-photo", None, self.font_hash, "auto")
        facts = {"__verified__": True, **self.document.data}
        output = emit_typst(plan, facts)
        themed_outputs = {
            key: emit_typst(
                build_frozen_resume_plan(self.document.data, resolve_theme(key), "no-photo", None, self.font_hash, "auto"),
                facts,
            )
            for key in THEME_SPECS
        }
        self.assertEqual(len(set(themed_outputs.values())), 3)
        self.assertTrue(all('#resume.theme-layout(' in value for value in themed_outputs.values()))
        emitted_body = output.split("// compatibility marker:", 1)[1]
        self.assertNotIn("image(", emitted_body)
        self.assertIn("photo: none", emitted_body)
        self.assertNotIn("student-photo.jpg", output)
        self.assertNotIn("EXIF", output)
        self.assertIn("#pagebreak()", emit_typst(build_frozen_resume_plan(self.document.data, resolve_theme("conservative"), "no-photo", None, self.font_hash, "2"), facts))
        self.assertEqual(typst_content("#[\\]" + "\n"), r"\#\[\\\]#linebreak()")
        with self.assertRaises(cli.CliError) as raised:
            emit_typst(plan, self.document.data)
        self.assertEqual(raised.exception.code, LAYOUT_PLAN_INVALID)

    def test_cli_plan_is_deidentified_frozen_summary(self) -> None:
        args = type("Args", (), {"input": str(SKILL_ROOT / "fixtures" / "valid-no-photo.md"), "assets_root": None, "theme": None, "pages": "2", "photo_mode": "auto"})()
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            self.assertEqual(cli.command_plan(args), 0)
        payload = json.loads(output.getvalue())
        self.assertEqual(payload["plan_type"], "frozen-resume-layout")
        self.assertEqual(payload["frozen_layout"]["page_count"], 2)
        self.assertEqual(payload["frozen_layout"]["recommendation"]["recommended_pages"], 1)
        self.assertNotIn("示例学生庚", output.getvalue())
        self.assertNotIn("fixtures/media", output.getvalue())

    def test_oversized_atomic_entry_fails_closed(self) -> None:
        facts = {
            "candidate": {"name": "甲"},
            "education": [{"id": "edu-1", "school": "学校", "major": "专业"}],
            "projects": [{"id": "project-1", "title": "完整项目", "summary": "中" * 2000}],
        }
        with self.assertRaises(cli.CliError) as raised:
            build_frozen_resume_plan(facts, resolve_theme("expressive"), "no-photo", None, self.font_hash, "auto")
        self.assertEqual(raised.exception.code, LAYOUT_UNSATISFIABLE)


if __name__ == "__main__":
    unittest.main(verbosity=2)
