#!/usr/bin/env python3
"""Workflow profiles and the simplified Standard contract adapter.

Standard projects are authored through two small files (``brief.json`` and
``deck_plan.json``).  The existing converters and validators still consume the
legacy contract files, so this module deterministically projects the compact
authoring contract into those compatibility artifacts.  Generated projections
are explicitly marked and may be refreshed; hand-authored legacy files are
never overwritten.
"""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


WORKFLOW_MODES = ("quick", "standard", "strict")
GENERATED_ORIGIN = "standard-projection"
CONTENT_PROFILES = frozenset({"consulting-evidence-cn-v1"})
VISUAL_PROFILES = frozenset({"consulting-research-cn-v1", "swiss-international-cn-v1", "academic-tech-blueprint-cn-v1"})
CONSULTING_CLAIM_TYPES = frozenset({"fact", "inference", "recommendation"})
CONSULTING_SO_WHAT_TYPES = frozenset({"inference", "recommendation"})


class WorkflowProfileError(RuntimeError):
    """Raised when a simplified workflow contract is incomplete or unsafe."""


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise WorkflowProfileError(f"cannot read valid JSON from {path}: {exc}") from exc


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _digest(value: Any) -> str:
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _generated(path: Path) -> bool:
    if not path.is_file():
        return False
    try:
        payload = _read_json(path)
    except WorkflowProfileError:
        return False
    return isinstance(payload, dict) and payload.get("origin") == GENERATED_ORIGIN


def write_workflow_config(project: Path, mode: str) -> Path:
    if mode not in WORKFLOW_MODES:
        raise WorkflowProfileError(f"unsupported workflow mode: {mode}")
    path = project / "workflow.json"
    _write_json(path, {"schema": "ghb.workflow.v1", "mode": mode})
    return path


def workflow_mode(project: Path, requested: str | None = None) -> str:
    if requested:
        if requested not in WORKFLOW_MODES:
            raise WorkflowProfileError(f"unsupported workflow mode: {requested}")
        return requested
    path = project / "workflow.json"
    if path.is_file():
        payload = _read_json(path)
        mode = payload.get("mode") if isinstance(payload, dict) else None
        if mode in WORKFLOW_MODES:
            return str(mode)
    return "standard"


def seed_simplified_contract(project: Path) -> list[Path]:
    """Create non-committal Standard templates without fabricating confirmation."""
    written: list[Path] = []
    brief = project / "brief.json"
    if not brief.exists():
        _write_json(
            brief,
            {
                "schema": "ghb.brief.v1",
                "status": "pending",
                "confirmation_source": None,
                "confirmed_at": None,
                "audience": None,
                "purpose": None,
                "duration_minutes": None,
                "page_count": None,
                "mode": "briefing",
                "visual_style": "professional-modern",
                "template": "GHB default",
                "assets": {"image_source": "none", "icon_set": "none"},
            },
        )
        written.append(brief)
    plan = project / "deck_plan.json"
    if not plan.exists():
        _write_json(
            plan,
            {
                "schema": "ghb.deck-plan.v1",
                "story": {"opening": None, "development": None, "ending": None},
                "style": {"tone": None, "density": "balanced", "variation": "high"},
                "slides": [],
            },
        )
        written.append(plan)
    return written


def _validate_brief(brief: Any, path: Path) -> dict[str, Any]:
    if not isinstance(brief, dict) or brief.get("schema") != "ghb.brief.v1":
        raise WorkflowProfileError(f"{path} must use schema ghb.brief.v1")
    if brief.get("status") != "confirmed":
        raise WorkflowProfileError(f"{path} must have status=confirmed before Standard build")
    required = ("audience", "purpose", "page_count", "mode", "visual_style")
    missing = [name for name in required if not str(brief.get(name) or "").strip()]
    if missing:
        raise WorkflowProfileError(f"{path} missing confirmed fields: {', '.join(missing)}")
    if brief.get("mode") not in {"instructional", "briefing", "narrative"}:
        raise WorkflowProfileError(f"{path} mode must be instructional, briefing, or narrative")
    if brief.get("confirmation_source") not in {"user", "fixture"}:
        raise WorkflowProfileError(f"{path} confirmation_source must be user or fixture")
    if not str(brief.get("confirmed_at") or "").strip():
        raise WorkflowProfileError(f"{path} confirmed_at is required")
    return brief


def _nonempty_text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _content_profile(plan: dict[str, Any], path: Path) -> str | None:
    style = plan.get("style")
    if not isinstance(style, dict):
        return None
    profile = style.get("content_profile")
    if profile in (None, ""):
        return None
    if not isinstance(profile, str) or profile not in CONTENT_PROFILES:
        raise WorkflowProfileError(f"{path} has unsupported content_profile: {profile!r}")
    return profile


def _visual_profile(plan: dict[str, Any], path: Path) -> str | None:
    """Return the explicitly selected Standard visual profile, if any.

    A visual profile is deliberately separate from ``brief.visual_style``:
    the latter remains a free-form description, while this field selects a
    documented, auditable visual contract.  No default is inferred so existing
    Standard projects preserve their GHB appearance byte-for-byte.
    """
    style = plan.get("style")
    if not isinstance(style, dict):
        return None
    profile = style.get("visual_profile")
    if profile in (None, ""):
        return None
    if not isinstance(profile, str) or profile not in VISUAL_PROFILES:
        raise WorkflowProfileError(f"{path} has unsupported visual_profile: {profile!r}")
    return profile


def _validate_consulting_content(content: Any, slide: dict[str, Any], index: int, path: Path) -> None:
    if not isinstance(content, dict):
        raise WorkflowProfileError(f"{path} slide {index} consulting_content must be an object")
    claim_type = content.get("claim_type")
    if claim_type not in CONSULTING_CLAIM_TYPES:
        raise WorkflowProfileError(
            f"{path} slide {index} consulting_content.claim_type must be one of "
            f"{', '.join(sorted(CONSULTING_CLAIM_TYPES))}"
        )

    evidence = content.get("evidence")
    if evidence is not None and not isinstance(evidence, list):
        raise WorkflowProfileError(f"{path} slide {index} consulting_content.evidence must be a list")
    if claim_type == "fact" and not evidence:
        raise WorkflowProfileError(
            f"{path} slide {index} fact consulting_content requires at least one evidence item"
        )

    source_refs = slide.get("source_refs")
    if claim_type == "fact":
        if not isinstance(source_refs, list) or not source_refs or not all(
            _nonempty_text(ref) for ref in source_refs
        ):
            raise WorkflowProfileError(
                f"{path} slide {index} fact consulting_content requires non-empty source_refs"
            )
    known_source_refs = {str(ref).strip() for ref in source_refs or [] if _nonempty_text(ref)}

    for evidence_index, item in enumerate(evidence or [], start=1):
        if not isinstance(item, dict):
            raise WorkflowProfileError(
                f"{path} slide {index} consulting_content.evidence {evidence_index} must be an object"
            )
        if not _nonempty_text(item.get("label")):
            raise WorkflowProfileError(
                f"{path} slide {index} consulting_content.evidence {evidence_index} missing label"
            )
        value = item.get("value")
        if value is None or isinstance(value, bool) or (isinstance(value, str) and not value.strip()):
            raise WorkflowProfileError(
                f"{path} slide {index} consulting_content.evidence {evidence_index} missing value"
            )
        source_ref = item.get("source_ref")
        if not _nonempty_text(source_ref):
            raise WorkflowProfileError(
                f"{path} slide {index} consulting_content.evidence {evidence_index} missing source_ref"
            )
        if claim_type == "fact" and source_ref.strip() not in known_source_refs:
            raise WorkflowProfileError(
                f"{path} slide {index} consulting_content.evidence {evidence_index} "
                "source_ref must match one source_refs entry"
            )

    so_what = content.get("so_what")
    if so_what is not None:
        if not isinstance(so_what, dict):
            raise WorkflowProfileError(f"{path} slide {index} consulting_content.so_what must be an object")
        if so_what.get("type") not in CONSULTING_SO_WHAT_TYPES:
            raise WorkflowProfileError(
                f"{path} slide {index} consulting_content.so_what.type must be inference or recommendation"
            )
        if not _nonempty_text(so_what.get("text")):
            raise WorkflowProfileError(
                f"{path} slide {index} consulting_content.so_what missing text"
            )


def _validate_deck_plan(plan: Any, path: Path) -> dict[str, Any]:
    if not isinstance(plan, dict) or plan.get("schema") != "ghb.deck-plan.v1":
        raise WorkflowProfileError(f"{path} must use schema ghb.deck-plan.v1")
    slides = plan.get("slides")
    if not isinstance(slides, list) or not slides:
        raise WorkflowProfileError(f"{path} slides must be a non-empty list")
    content_profile = _content_profile(plan, path)
    _visual_profile(plan, path)
    for index, slide in enumerate(slides, start=1):
        if not isinstance(slide, dict):
            raise WorkflowProfileError(f"{path} slide {index} must be an object")
        for field in ("page", "type", "message", "layout"):
            if slide.get(field) in (None, ""):
                raise WorkflowProfileError(f"{path} slide {index} missing {field}")
        if "consulting_content" in slide:
            if content_profile is None:
                raise WorkflowProfileError(
                    f"{path} slide {index} consulting_content requires style.content_profile"
                )
            _validate_consulting_content(slide["consulting_content"], slide, index, path)
    return plan


def _slide_id(slide: dict[str, Any], index: int) -> str:
    return str(slide.get("id") or f"body-{index:02d}")


def _rhythm(slide: dict[str, Any]) -> str:
    value = slide.get("rhythm")
    return value if value in {"anchor", "dense", "breathing"} else "anchor"


def _density(slide: dict[str, Any], plan: dict[str, Any]) -> str:
    value = slide.get("density")
    if value in {"breathing", "balanced", "dense"}:
        return str(value)
    style = plan.get("style") if isinstance(plan.get("style"), dict) else {}
    value = style.get("density")
    return str(value) if value in {"breathing", "balanced", "dense"} else "balanced"


def _purpose(value: Any) -> str:
    known = {
        "architecture", "process", "comparison", "timeline", "metrics", "summary",
        "hero", "section-anchor", "evidence", "case-study", "instruction", "decision",
        "risk", "screenshot", "data-story", "recommendation", "closing",
    }
    return str(value) if value in known else "summary"


def _projection_paths(project: Path) -> tuple[Path, ...]:
    return (
        project / "confirmation.json",
        project / "content_model.json",
        project / "layout_plan.json",
    )


SWISS_ANCHOR_THEMES: dict[str, str] = {
    "ikb": "#002FA7",
    "lemon-yellow": "#FFD500",
    "lemon-green": "#C5E803",
    "safety-orange": "#FF6B35",
}

ACADEMIC_ANCHOR_THEMES: dict[str, dict[str, str]] = {
    "deep-navy": {"primary": "#1E3A5F", "secondary": "#4A90D9"},
    "electric-blue": {"primary": "#0066FF", "secondary": "#00D1FF"},
}

_PROFILE_ANCHOR_THEMES: dict[str, tuple[frozenset[str], str]] = {
    "swiss-international-cn-v1": (frozenset(SWISS_ANCHOR_THEMES), "ikb"),
    "academic-tech-blueprint-cn-v1": (frozenset(ACADEMIC_ANCHOR_THEMES), "deep-navy"),
}


def _anchor_theme(plan: dict[str, Any], visual_profile: str | None, path: Path) -> str | None:
    """Return the validated anchor theme for profiles that define one.

    Unknown values fail before projection so a typo never silently falls back
    to the default palette; profiles without themed anchors return ``None``.
    """
    if visual_profile not in _PROFILE_ANCHOR_THEMES:
        return None
    allowed, default = _PROFILE_ANCHOR_THEMES[visual_profile]
    style = plan.get("style")
    theme = style.get("anchor_theme") if isinstance(style, dict) else None
    if theme in (None, ""):
        return default
    if not isinstance(theme, str) or theme not in allowed:
        raise WorkflowProfileError(
            f"{path} has unsupported anchor_theme for {visual_profile}: {theme!r}"
        )
    return theme


def _projected_spec_lock(brief: dict[str, Any], visual_profile: str | None, *, anchor_theme: str = "ikb") -> str:
    """Create the execution lock for a compact Standard contract.

    The legacy, GHB-profile lock remains untouched unless the author has
    explicitly selected a supported visual profile.  The research profile uses
    the parseable PPT Master lock format so authored SVG colors and font stacks
    can be checked rather than merely described in prose.
    """
    if visual_profile == "swiss-international-cn-v1":
        anchor_color = SWISS_ANCHOR_THEMES.get(anchor_theme, SWISS_ANCHOR_THEMES["ikb"])
        return f"""# origin: standard-projection
## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## mode
- mode: {brief['mode']}

## visual_style
- visual_style: custom
- visual_style_behavior: guizang Style B Swiss International Typographic treatment inside the GHB body field; preserve the native GHB header while using a strict 16-column grid, right-angle color blocks, 1px hairlines, weight-inverted typographic hierarchy (bigger=lighter), and generous whitespace; layouts must be S01-S22 only

## visual_profile
- name: swiss-international-cn-v1
- anchor_theme: {anchor_theme}
- body_master_behavior: preserve the GHB logo, native right section-title frame, and template body panel; author only beneath the native header, never with a full-canvas overlay

## colors
- paper: #F8F8F8
- ink: #0a0a0b
- text_secondary: #666666
- hairline: #E0E0E0
- anchor: {anchor_color}

## typography
- font_family: 'Inter', 'Helvetica', 'Arial', sans-serif
- cjk_family: 'Noto Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif
- mono_family: 'JetBrains Mono', 'SF Mono', monospace
- weight_ladder: bigger=lighter (>=96px:200, 48-95:200-300, 28-47:300-400, 20-27:400-500, 14-19:500-600)
- title: 40 (weight 300)
- body: 22 (weight 400-500)
- label: 18 (weight 500)
- source: 15 (weight 500)
- footer: 14 (weight 500)
- metric: 96 (weight 200)

## grid
- columns: 16
- column_span: x=96..1192 (1096 px content width)
- gutter: 16 px between columns
- alignment: flush-left titles and content baselines; no centered headings

## layouts
- allowed: S01-S22 only (22 named Swiss layouts)
- diversity: 7-8 page deck must use at least 6 different layout IDs
- repetition: no 3 consecutive pages with the same layout ID

## template_header
- preserve: GHB logo at upper left and native section-title frame at upper right
- section_label: required id='template-section-label'; short chapter name only; reserve x=930..1224, y=96..176
- section_frame: use the default sans-serif; no serif or per-page overrides

## safe_area
- body_surface: x=56..1224, y=96..704; white panel only, never a full-canvas overlay
- title: x=96..1192, y=176..236; flush-left
- content: x=96..1192, y=260..600; grid-aligned, flush-left
- source_footer: x=96..1192, y=620..668; flush-left source, right page number

## forbidden
- full-canvas white overlays, any foreground that covers the native header, custom top meta headers, rounded corners, gradients, shadows, serif fonts, decorative icons, centered headings, bold weight on large text (>=48px), inventing layouts beyond S01-S22, and more than one anchor color per deck
"""

    if visual_profile == "academic-tech-blueprint-cn-v1":
        theme = ACADEMIC_ANCHOR_THEMES.get(anchor_theme, ACADEMIC_ANCHOR_THEMES["deep-navy"])
        return f"""# origin: standard-projection
## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## mode
- mode: {brief['mode']}

## visual_style
- visual_style: custom
- visual_style_behavior: academic tech blueprint treatment inside the GHB body field; preserve the native GHB header while using white body panels, bold sans-serif titles, monospace code blocks, orthogonally routed diagrams with accent-bordered nodes, and hairline rules; layouts must be T01-T15 only

## visual_profile
- name: academic-tech-blueprint-cn-v1
- anchor_theme: {anchor_theme}
- body_master_behavior: preserve the GHB logo, native right section-title frame, and template body panel; author only beneath the native header, never with a full-canvas overlay

## colors
- paper: #FFFFFF
- ink: #1A1A1A
- text_secondary: #6B7280
- code_surface: #F3F4F6
- hairline: #E5E7EB
- accent_primary: {theme['primary']}
- accent_secondary: {theme['secondary']}

## typography
- font_family: 'Inter', 'Helvetica', 'Arial', sans-serif
- cjk_family: 'Source Han Sans SC', 'PingFang SC', 'Microsoft YaHei', sans-serif
- mono_family: 'JetBrains Mono', 'SF Mono', 'Consolas', monospace
- weight_ladder: titles bold (32-40px:600-700), body regular (18-22px:400), mono code (14-18px:400), captions medium (12-14px:500)
- title: 36 (weight 600-700)
- body: 20 (weight 400)
- code: 15 (weight 400, mono)
- caption: 13 (weight 500)
- source: 15 (weight 400)
- footer: 14 (weight 400)

## grid
- columns: content grid on x=96..1192 (1096 px content width)
- gutter: 24 px
- alignment: flush-left titles and content baselines; no centered headings

## layouts
- allowed: T01-T15 only (15 named blueprint layouts)
- diversity: 7-8 page deck must use at least 5 different layout IDs
- repetition: no 3 consecutive pages with the same layout ID

## template_header
- preserve: GHB logo at upper left and native section-title frame at upper right
- section_label: required id='template-section-label'; short chapter name only; reserve x=930..1224, y=96..176
- section_frame: use the default sans-serif; no serif or per-page overrides

## safe_area
- body_surface: x=56..1224, y=96..704; white panel only, never a full-canvas overlay
- title: x=96..1192, y=176..236; flush-left
- content: x=96..1192, y=260..600; grid-aligned, flush-left
- source_footer: x=96..1192, y=620..668; flush-left source, right page number

## forbidden
- full-canvas dark overlays, any foreground that covers the native header, 3D effects, shadows, gradients, rounded corners, serif fonts, centered headings, light-weight titles (weight < 500), diagonal diagram connectors, more than two accent colors, and inventing layouts beyond T01-T15
"""

    if visual_profile != "consulting-research-cn-v1":
        return (
            "# origin: standard-projection\ncanvas: 1280x720\n"
            f"mode: {brief['mode']}\n"
            f"visual_style: {brief['visual_style']}\n"
            "colors: GHB template profile\n"
            "typography: Source Han Sans SC with Office-safe fallback\n"
            "safe_area: x=64..1216, y=170..680\n"
        )

    return f"""# origin: standard-projection
## canvas
- viewBox: 0 0 1280 720
- format: PPT 16:9

## mode
- mode: {brief['mode']}

## visual_style
- visual_style: custom
- visual_style_behavior: research-editorial evidence treatment inside the GHB body field; preserve native GHB header while using rectilinear evidence graphics, typographic hierarchy, rules, and whitespace instead of cards or dashboard chrome

## visual_profile
- name: consulting-research-cn-v1
- body_master_behavior: preserve the GHB logo, native right section-title frame, and template body panel; author only beneath the native header, never with a full-canvas overlay

## colors
- paper: #FFFFFF
- ink: #1F1F1F
- text_secondary: #5C5C5C
- rule: #C9C9C9
- grid: #E6E6E6
- navy: #102A83
- blue: #00A6E8
- pale_blue: #DDF3FC
- risk: #A92A2A

## typography
- font_family: 'KaiTi', STKaiti, SimSun, serif
- title_family: 'KaiTi', STKaiti, SimSun, serif
- body: 24
- title: 36
- subtitle: 20
- label: 20
- annotation: 16
- source: 15
- footer: 14
- metric: 64

## icons
- library: none
- inventory: none

## template_header
- preserve: GHB logo at upper left and native section-title frame at upper right
- section_label: required id='template-section-label'; short chapter name only; reserve x=930..1224, y=96..176
- section_frame: use KaiTi; left edge inset 24 px; visible right border flush with x=1280

## safe_area
- body_surface: x=56..1224, y=96..704; white panel only, never a full-canvas overlay
- title: x=96..900, y=176..226
- content: x=96..1192, y=250..600
- source_footer: x=96..1192, y=620..668

## forbidden
- full-canvas white overlays, any foreground that covers the native header, custom top meta headers, GHB red card shells, rounded dashboard cards, gradients, shadows, and decorative icons
"""


def materialize_standard_contract(project: Path) -> list[Path]:
    """Project a confirmed brief/deck plan into legacy compatibility artifacts.

    If neither simplified file exists, this is a legacy Standard project and no
    action is taken.  If either exists, both are required.  Existing authored
    legacy contracts are protected unless they were generated by this adapter.
    """
    brief_path = project / "brief.json"
    plan_path = project / "deck_plan.json"
    if not brief_path.exists() and not plan_path.exists():
        return []
    if not brief_path.is_file() or not plan_path.is_file():
        raise WorkflowProfileError("Standard mode requires both brief.json and deck_plan.json")
    brief = _validate_brief(_read_json(brief_path), brief_path)
    plan = _validate_deck_plan(_read_json(plan_path), plan_path)
    content_profile = _content_profile(plan, plan_path)
    visual_profile = _visual_profile(plan, plan_path)
    generated_projection = _generated(project / "confirmation.json")
    protected = [
        path
        for path in _projection_paths(project)
        if path.exists() and not generated_projection and not _generated(path)
    ]
    if protected:
        # A legacy project remains authoritative.  This avoids silently replacing
        # real authoring when compact files are added only for documentation.
        return []

    slides = plan["slides"]
    outline = [
        {"title": str(slide["message"]), "rhythm": _rhythm(slide)}
        for slide in slides
    ]
    decisions = {
        "audience": brief["audience"],
        "page_range": str(brief["page_count"]),
        "mode": brief["mode"],
        "outline": outline,
        "content_tradeoffs": {"expand": [], "omit": [], "combine": []},
        "visual_assets": brief.get("assets") or {"image_source": "none", "icon_set": "none"},
    }
    if visual_profile is not None:
        decisions["visual_profile"] = visual_profile
    confirmation = {
        "schema": "ghb.confirmation.v1",
        "origin": GENERATED_ORIGIN,
        "status": "confirmed",
        "confirmation_source": brief["confirmation_source"],
        "confirmed_at": brief["confirmed_at"],
        "decision_digest": _digest(decisions),
        "decisions": decisions,
    }
    claims = []
    layout_rows = []
    for index, slide in enumerate(slides, start=1):
        slide_id = _slide_id(slide, index)
        claim_id = f"claim-{index:02d}"
        refs = slide.get("source_refs") if isinstance(slide.get("source_refs"), list) else []
        source_ref = str(refs[0]) if refs else "sources/source.md"
        items = slide.get("items") if isinstance(slide.get("items"), list) else []
        purpose = _purpose(slide.get("type"))
        density = _density(slide, plan)
        rhythm = _rhythm(slide)
        layout = str(slide.get("layout") or "editorial")
        claims.append(
            {
                "id": claim_id,
                "statement": str(slide["message"]),
                "must_include": True,
                "source_reference": source_ref,
            }
        )
        row = {
            "slide": int(slide.get("page") or index),
            "slide_id": slide_id,
            "purpose": purpose,
            "key_message": str(slide["message"]),
            "audience": brief["audience"],
            "content_density": density,
            "density": rhythm,
            "rhythm": rhythm,
            "layout_type": layout,
            "layout_archetype": layout,
            "visual_encoding": str(slide.get("visual_priority") or layout),
            "editable_elements": slide.get("editable_elements") or ["title", "body", "shapes"],
            "image_requirement": str(slide.get("image_requirement") or "none"),
            "source_reference": source_ref,
            "speaker_note": str(slide.get("speaker_note") or "Refer to the confirmed source."),
            "items": items,
            "reason": str(slide.get("reason") or "content-led page design"),
            "alternatives": slide.get("alternatives") or [],
            "claim_ids": [claim_id],
            "page_schema": {
                "schema": "ghb.page-schema.v1",
                "slide_id": slide_id,
                "page_purpose": purpose,
                "density": density,
                "rhythm_role": "anchor" if rhythm == "anchor" else "transition" if rhythm == "breathing" else "continuity",
                "emphasis": str(slide.get("emphasis") or "distributed"),
                "focal_target": slide.get("focal_target"),
                "layout_variant": layout if "/" in layout else f"{layout}/custom",
                "budgets": {
                    "max_text_chars": int(slide.get("max_text_chars") or 320),
                    "max_nodes": int(slide.get("max_nodes") or 10),
                },
            },
        }
        for passthrough in (
            "time_order", "order_signal", "sequence", "comparison_criteria", "axes", "loop_closure"
        ):
            if passthrough in slide:
                row[passthrough] = slide[passthrough]
        if content_profile is not None:
            row["content_profile"] = content_profile
        if visual_profile is not None:
            row["visual_profile"] = visual_profile
        if "consulting_content" in slide:
            row["consulting_content"] = deepcopy(slide["consulting_content"])
        layout_rows.append(row)

    content_model = {
        "schema": "ghb.content-model.v1",
        "origin": GENERATED_ORIGIN,
        "claims": claims,
    }
    layout_envelope = layout_rows
    written: list[Path] = []
    for path, payload in (
        (project / "confirmation.json", confirmation),
        (project / "content_model.json", content_model),
        (project / "layout_plan.json", layout_envelope),
    ):
        _write_json(path, payload)
        written.append(path)

    design_spec = project / "design_spec.md"
    spec_lock = project / "spec_lock.md"
    design_is_projection = (
        not design_spec.exists()
        or design_spec.read_text(encoding="utf-8").startswith(
            ("<!-- origin: standard-projection -->", "# Standard Design Brief")
        )
    )
    if design_is_projection:
        content_profile_line = (
            f"- Content profile: {content_profile}\n" if content_profile is not None else ""
        )
        visual_profile_line = (
            f"- Visual profile: {visual_profile}\n" if visual_profile is not None else ""
        )
        design_spec.write_text(
            "<!-- origin: standard-projection -->\n# Standard Design Brief\n\n"
            f"- Audience: {brief['audience']}\n"
            f"- Purpose: {brief['purpose']}\n"
            f"- Mode: {brief['mode']}\n"
            f"- Visual style: {brief['visual_style']}\n"
            f"{content_profile_line}"
            f"{visual_profile_line}"
            f"- Page count: {brief['page_count']}\n",
            encoding="utf-8",
        )
        written.append(design_spec)
    lock_is_projection = (
        not spec_lock.exists()
        or spec_lock.read_text(encoding="utf-8").startswith(
            ("# origin: standard-projection", "canvas: 1280x720")
        )
    )
    if lock_is_projection:
        anchor_theme = _anchor_theme(plan, visual_profile, plan_path) or "ikb"
        spec_lock.write_text(
            _projected_spec_lock(brief, visual_profile, anchor_theme=anchor_theme),
            encoding="utf-8",
        )
        written.append(spec_lock)
    return written


def confirmed_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
