from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from scripts.ghb_svg_quality import (
    check_project,
    main,
    semantic_contract_errors,
    typography_contract_errors,
)


SVG = '''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">
<g id="bg"><rect width="1280" height="720" fill="#FFFFFF"/></g>
<g id="bg-surface"><rect x="56" y="96" width="1168" height="608" fill="#FFFFFF"/></g>
<g id="content" data-layout="timeline"><text x="100" y="160" font-size="30" font-family="Microsoft YaHei, Arial, sans-serif">稳定交付需要验证闭环</text></g>
</svg>'''


class GhbSvgQualityTest(unittest.TestCase):
    def test_strict_typography_contract_enforces_role_specific_point_floors(self):
        svg = '''<svg viewBox="0 0 1280 720">
        <g id="header"><text id="main-title" data-qa-role="title" font-size="30">标题</text></g>
        <g data-layout="editorial" data-qa-role="body"><text id="body-copy" font-size="20">正文</text></g>
        <text id="source-note" data-qa-role="source" font-size="14">来源</text>
        </svg>'''
        profile = {
            "typography": {
                "enforcement": "strict",
                "min_title_pt": 28,
                "min_body_pt": 18,
                "min_caption_pt": 12,
                "min_source_pt": 10,
                "min_footer_pt": 9,
            }
        }
        errors = typography_contract_errors(svg, profile)
        self.assertTrue(any("typography-title-below-min" in item for item in errors))
        self.assertTrue(any("typography-body-below-min" in item for item in errors))
        self.assertFalse(any("typography-source-below-min" in item for item in errors))

        compliant = svg.replace('font-size="30"', 'font-size="38"').replace(
            'font-size="20"', 'font-size="24"'
        )
        self.assertEqual(typography_contract_errors(compliant, profile), [])

    def test_semantic_contract_requires_purpose_specific_component_markers(self):
        process = '<svg><g data-layout="waterfall"><rect width="20" height="20"/></g></svg>'
        comparison = '<svg><g data-layout="matrix"><rect width="20" height="20"/></g></svg>'
        evidence = '<svg><g data-layout="evidence_stack"><rect width="20" height="20"/></g></svg>'
        self.assertIn(
            "semantic-process-missing-flow",
            semantic_contract_errors(process, {"page_purpose": "process"}),
        )
        self.assertIn(
            "semantic-comparison-missing-components",
            semantic_contract_errors(comparison, {"page_purpose": "comparison"}),
        )
        self.assertIn(
            "semantic-evidence-missing-evidence",
            semantic_contract_errors(evidence, {"page_purpose": "evidence"}),
        )

        valid = '''<svg><g data-layout="matrix">
        <g data-component="comparison-card" data-component-id="left" data-qa-box="0 0 100 100"/>
        <g data-component="comparison-card" data-component-id="right" data-qa-box="120 0 100 100"/>
        </g></svg>'''
        self.assertEqual(
            semantic_contract_errors(valid, {"page_purpose": "comparison"}),
            [],
        )

        out_of_scope = '''<svg>
        <g data-component="comparison-card" data-component-id="outside-1"/>
        <g data-component="comparison-card" data-component-id="outside-2"/>
        <g data-layout="matrix"><rect width="20" height="20"/></g>
        </svg>'''
        self.assertIn(
            "semantic-comparison-missing-components",
            semantic_contract_errors(out_of_scope, {"page_purpose": "comparison"}),
        )
    def make_project(self, directory: Path, *, broken: bool = False) -> Path:
        (directory / "svg_output").mkdir()
        (directory / "svg_final").mkdir()
        content = SVG.replace("稳定交付需要验证闭环", "bad �") if broken else SVG
        (directory / "svg_output" / "01_timeline.svg").write_text(content, encoding="utf-8")
        finalized = content.replace('<g id="bg"><rect width="1280" height="720" fill="#FFFFFF"/></g>\n', "")
        (directory / "svg_final" / "01_timeline.svg").write_text(finalized, encoding="utf-8")
        (directory / "layout_plan.json").write_text(
            json.dumps([{"slide": 1, "layout_archetype": "timeline", "density": "anchor"}]),
            encoding="utf-8",
        )
        return directory

    def add_visual_contract(self, project: Path) -> None:
        (project / "visual_profile.json").write_text(
            json.dumps({
                "schema": "ghb.visual-profile.v1",
                "brand": {"primary": "#AB1F29"},
                "typography": {"min_title_pt": 28, "min_body_pt": 18, "min_title_body_ratio": 1.5},
                "spacing": {"base_unit": 8, "min_component_gap": 16},
                "occupancy": {"body": {"min": 0.42, "max": 0.78}},
                "deck_rhythm": {"max_same_role_streak": 3},
            }),
            encoding="utf-8",
        )
        plan = json.loads((project / "layout_plan.json").read_text(encoding="utf-8"))
        plan[0]["slide_id"] = "body-01"
        plan[0]["page_schema"] = {
            "schema": "ghb.page-schema.v1",
            "slide_id": "body-01",
            "density": "balanced",
            "rhythm_role": "continuity",
            "emphasis": "distributed",
            "layout_variant": "timeline/default",
        }
        (project / "layout_plan.json").write_text(json.dumps(plan), encoding="utf-8")

    def test_combines_svg_visual_layout_and_plan_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            payload = check_project(project, stage="authored", workflow_mode="strict")
            self.assertTrue(payload["passed"], payload)
            self.assertEqual(payload["layouts"], ["timeline"])
            self.assertEqual(payload["error_count"], 0)

    def test_ghb_surface_coordinate_drift_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            path = project / "svg_output" / "01_timeline.svg"
            path.write_text(path.read_text(encoding="utf-8").replace('y="96"', 'y="56"'), encoding="utf-8")
            payload = check_project(project, stage="authored", workflow_mode="strict")
            self.assertFalse(payload["passed"])
            self.assertTrue(
                any(
                    "template_profile body_surface" in message
                    for message in payload["files"][0]["visual_errors"]
                )
            )

    def test_title_marker_vertical_misalignment_is_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            path = project / "svg_output" / "01_timeline.svg"
            svg = path.read_text(encoding="utf-8").replace(
                '<g id="content"',
                '<g id="header"><rect x="88" y="132" width="6" height="40" fill="#AB1F29"/>'
                '<text x="108" y="178" font-size="26">未对齐标题</text></g><g id="content"',
            )
            path.write_text(svg, encoding="utf-8")
            payload = check_project(project, stage="authored")
            self.assertFalse(payload["passed"])
            self.assertTrue(
                any("title marker" in message for message in payload["files"][0]["visual_errors"])
            )

    def test_header_title_must_respect_native_section_frame_safe_zone(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            path = project / "svg_output" / "01_timeline.svg"
            svg = path.read_text(encoding="utf-8").replace(
                '<g id="content"',
                '<g id="header">'
                '<text id="main-title" data-qa-role="title" data-qa-box="88 124 980 48" '
                'x="88" y="160" font-size="30">过长主标题侵入右上模板章节框</text>'
                '<text id="template-section-label" data-qa-role="section-label" '
                'data-qa-box="930 112 294 64" x="1192" y="154">06 / Skill 定义</text>'
                '</g><g id="content"',
            )
            path.write_text(svg, encoding="utf-8")
            payload = check_project(project, stage="authored")
            self.assertFalse(payload["passed"])
            self.assertTrue(
                any(
                    "header-safe-zone-collision" in message
                    for message in payload["files"][0]["visual_errors"]
                ),
                payload["files"][0]["visual_errors"],
            )

    def test_main_title_intruding_logo_band_is_a_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            (project / "analysis").mkdir(exist_ok=True)
            (project / "analysis" / "template_profile.json").write_text(
                json.dumps(
                    {
                        "schema": "ghb.template-profile.v1",
                        "header_safe_zones": {
                            "logo": [0, 0, 276, 97],
                            "title": [88, 176, 812, 50],
                            "section": [930, 96, 294, 80],
                        },
                    }
                ),
                encoding="utf-8",
            )
            path = project / "svg_output" / "01_timeline.svg"
            base = path.read_text(encoding="utf-8")
            intruding = base.replace(
                '<g id="content"',
                '<g id="header"><rect x="88" y="52" width="6" height="40" fill="#AB1F29"/>'
                '<text id="main-title" data-qa-role="title" data-qa-box="108 44 520 44" '
                'x="108" y="80" font-size="30">本次调研的六大主题</text></g><g id="content"',
            )
            path.write_text(intruding, encoding="utf-8")
            payload = check_project(project, stage="authored")
            self.assertFalse(payload["passed"])
            self.assertTrue(
                any(
                    "intrudes the GHB logo" in message
                    for message in payload["files"][0]["visual_errors"]
                ),
                payload["files"][0]["visual_errors"],
            )

            # A title placed inside the authored band below the logo is fine.
            compliant = base.replace(
                '<g id="content"',
                '<g id="header"><rect x="88" y="182" width="6" height="40" fill="#AB1F29"/>'
                '<text id="main-title" data-qa-role="title" data-qa-box="108 176 520 44" '
                'x="108" y="212" font-size="30">本次调研的六大主题</text></g><g id="content"',
            )
            path.write_text(compliant, encoding="utf-8")
            payload = check_project(project, stage="authored")
            self.assertFalse(
                any(
                    "intrudes the GHB logo" in message
                    for message in payload["files"][0]["visual_errors"]
                ),
                payload["files"][0]["visual_errors"],
            )

    def test_broken_text_fails_and_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp), broken=True)
            output = project / "report.json"
            self.assertEqual(main([str(project), "--stage", "finalized", "--output", str(output)]), 1)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertFalse(payload["passed"])
            self.assertGreater(payload["error_count"], 0)

    def test_reports_stage_scoped_page_metrics_coverage_and_advisory_deck_findings(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            self.add_visual_contract(project)
            payload = check_project(project, stage="authored")
            self.assertEqual(payload["stage"], "authored")
            self.assertEqual(payload["visual_quality"]["schema"], "ghb.visual-quality-report.v1")
            page = payload["files"][0]
            self.assertEqual(page["slide_id"], "body-01")
            self.assertIn("occupancy", page["visual_metrics"])
            self.assertIn(page["visual_coverage"]["status"], {"supported", "partial", "not-measurable"})
            self.assertIn("composition-fingerprint", page["visual_metrics"])
            self.assertIn("deck_metrics", payload["visual_quality"])
            self.assertNotIn("composite", json.dumps(payload).lower())
            self.assertTrue(payload["passed"], payload)

    def test_repeated_real_geometry_warns_even_when_layout_markers_differ(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            self.add_visual_contract(project)
            plan = json.loads((project / "layout_plan.json").read_text(encoding="utf-8"))
            base_svg = (project / "svg_output" / "01_timeline.svg").read_text(encoding="utf-8").replace(
                '<text x="100" y="160"',
                '<rect x="100" y="200" width="400" height="240" data-focal="true" fill="#AB1F29"/>'
                '<rect x="600" y="200" width="400" height="240" fill="#FFFFFF"/>'
                '<text x="100" y="160"',
            )
            (project / "svg_output" / "01_timeline.svg").write_text(base_svg, encoding="utf-8")
            for number, marker in ((2, "matrix"), (3, "funnel")):
                svg = base_svg.replace('data-layout="timeline"', f'data-layout="{marker}"')
                (project / "svg_output" / f"0{number}_{marker}.svg").write_text(svg, encoding="utf-8")
                row = json.loads(json.dumps(plan[0]))
                row["slide"] = number
                row["slide_id"] = f"body-0{number}"
                row["layout_archetype"] = marker
                row["page_schema"]["slide_id"] = row["slide_id"]
                row["page_schema"]["layout_variant"] = f"{marker}/default"
                row["page_schema"]["focal_zone"] = "left"
                plan.append(row)
            plan[0]["page_schema"]["focal_zone"] = "left"
            (project / "layout_plan.json").write_text(json.dumps(plan), encoding="utf-8")
            payload = check_project(project, stage="authored")
            codes = {finding["code"] for finding in payload["visual_quality"]["deck_findings"]}
            self.assertIn("visual-composition-repeated", codes)
            self.assertIn("visual-focal-zone-streak", codes)
            self.assertEqual(payload["error_count"], 0)
            self.assertGreaterEqual(payload["warning_count"], 2)

    def test_layout_diversity_advice_does_not_block_an_otherwise_valid_deck(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            base_svg = (project / "svg_output" / "01_timeline.svg").read_text(encoding="utf-8")
            plan = json.loads((project / "layout_plan.json").read_text(encoding="utf-8"))
            for number in range(2, 9):
                (project / "svg_output" / f"{number:02d}_editorial.svg").write_text(
                    base_svg.replace("稳定交付需要验证闭环", f"稳定交付需要验证闭环 {number}"),
                    encoding="utf-8",
                )
                plan.append({"slide": number, "layout_archetype": "timeline", "density": "anchor"})
            (project / "layout_plan.json").write_text(json.dumps(plan), encoding="utf-8")

            payload = check_project(project, stage="authored")

            self.assertTrue(payload["passed"], payload)
            self.assertEqual(payload["error_count"], 0)
            self.assertGreaterEqual(payload["warning_count"], 2)
            self.assertTrue(any("content-appropriate" in issue for issue in payload["layout_issues"]))
            self.assertTrue(any("semantically justified" in issue for issue in payload["layout_issues"]))

    def test_missing_layout_metadata_remains_a_blocking_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = self.make_project(Path(tmp))
            path = project / "svg_output" / "01_timeline.svg"
            path.write_text(
                path.read_text(encoding="utf-8").replace(' data-layout="timeline"', ""),
                encoding="utf-8",
            )

            payload = check_project(project, stage="authored")

            self.assertFalse(payload["passed"])
            self.assertGreater(payload["error_count"], 0)
            self.assertTrue(
                any("data-layout" in message for message in payload["files"][0]["visual_errors"]),
                payload["files"][0]["visual_errors"],
            )

    def test_empty_project_returns_a_stable_failure_in_text_mode(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "svg_output").mkdir()
            self.assertEqual(main([str(project), "--stage", "authored"]), 1)


if __name__ == "__main__":
    unittest.main()
