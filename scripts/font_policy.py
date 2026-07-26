"""Shared Chinese font policy for GHB PPT generation and rendering."""

from __future__ import annotations

import re
import tempfile
import zipfile
from pathlib import Path


PRIMARY_CJK_FONT = "Source Han Sans SC"
LEGACY_CJK_FONT = "Microsoft YaHei"
SUPPORTED_CJK_FONTS = (PRIMARY_CJK_FONT, LEGACY_CJK_FONT)
CONSULTING_RESEARCH_FONT_CANDIDATES = (
    "KaiTi",
    "STKaiti",
    "HuaWenKaiTi",
    "Songti SC",
    "SimSun",
)
_BODY_SLIDE_PART = re.compile(r"ppt/slides/slide\d+\.xml")


def _normalized_font_name(value: str) -> str:
    return re.sub(r"[\s_-]+", "", value).casefold()


_CONSULTING_RESEARCH_FONT_ALIASES = {
    "KaiTi": ("KaiTi", "楷体"),
    "STKaiti": ("STKaiti", "华文楷体", "華文楷體"),
    "HuaWenKaiTi": ("HuaWenKaiTi", "华文楷体", "華文楷體"),
    "Songti SC": ("Songti SC", "宋体-简", "宋體-簡"),
    "SimSun": ("SimSun", "宋体"),
}


def _canonical_consulting_research_font(value: str) -> str | None:
    """Map a localized family name to the consulting profile's canonical name."""
    normalized = _normalized_font_name(value)
    for candidate, aliases in _CONSULTING_RESEARCH_FONT_ALIASES.items():
        if any(_normalized_font_name(alias) == normalized for alias in aliases):
            return candidate
    return None


def typeface_from_font_file(font_path: Path) -> str:
    """Read the family name declared inside one operator-provided font file."""
    if not font_path.is_file():
        raise FileNotFoundError(f"font file not found: {font_path}")
    try:
        from fontTools.ttLib import TTFont
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise RuntimeError(
            "fontTools is required to inspect --consulting-font; install it with pip install fonttools"
        ) from exc
    font = None
    try:
        font = TTFont(str(font_path), lazy=True)
        names = font["name"]
        for name_id in (1, 16, 4, 6):
            value = names.getDebugName(name_id)
            if isinstance(value, str) and value.strip():
                return value.strip()
    except Exception as exc:  # noqa: BLE001 - surface invalid operator assets clearly
        raise ValueError(f"cannot read font metadata from {font_path.name}: {exc}") from exc
    finally:
        if font is not None:
            font.close()
    raise ValueError(f"font {font_path.name} has no usable family name")


def detect_cjk_fonts(font_output: str) -> dict[str, bool]:
    """Return availability for supported CJK fonts from ``fc-list`` output."""
    normalized = font_output.lower()
    return {
        PRIMARY_CJK_FONT: (
            "source han sans sc" in normalized
            or "sourcehansanssc" in normalized
            or "思源黑体" in normalized
        ),
        LEGACY_CJK_FONT: "microsoft yahei" in normalized or "微软雅黑" in normalized,
    }


def preferred_cjk_font(fonts: dict[str, bool]) -> str | None:
    """Select the first installed font in project preference order."""
    return next((font for font in SUPPORTED_CJK_FONTS if fonts.get(font)), None)


def resolve_consulting_research_font(
    fc_list_output: str,
    *,
    consulting_font: Path | None = None,
) -> str | None:
    """Choose a real typeface for the consulting research profile.

    SVG/CSS can express a fallback stack, but DrawingML stores one typeface per
    run.  Select the first profile-approved family that fontconfig reports as
    actually installed, so a missing KaiTi never silently becomes a sans-serif
    substitution in the rendered deck.  ``Songti SC`` / ``SimSun`` are the
    verified serif fallback only when a true KaiTi family is unavailable.
    """
    if consulting_font is not None:
        family = typeface_from_font_file(consulting_font)
        canonical = _canonical_consulting_research_font(family)
        if canonical not in {"KaiTi", "STKaiti", "HuaWenKaiTi"}:
            raise ValueError(
                f"{consulting_font.name} declares {family!r}; "
                "--consulting-font must be a KaiTi/STKaiti/HuaWenKaiTi family"
            )
        return canonical

    installed: set[str] = set()
    for line in fc_list_output.splitlines():
        family_segment = line.partition(":")[2] if ":" in line else line
        for family in re.split(r"[:,]", family_segment):
            normalized = _normalized_font_name(family)
            if normalized and not normalized.startswith("style="):
                installed.add(normalized)
    for candidate in CONSULTING_RESEARCH_FONT_CANDIDATES:
        aliases = _CONSULTING_RESEARCH_FONT_ALIASES[candidate]
        if any(_normalized_font_name(alias) in installed for alias in aliases):
            return candidate
    return None


def rewrite_pptx_typeface(pptx_path: Path, *, source: str, target: str) -> int:
    """Replace one explicit body-slide typeface in place and return its count.

    This is a GHB adapter, not a change to the vendored SVG converter.  It only
    touches generated ``ppt/slides/slide*.xml`` parts, leaving masters,
    templates, cover, and ending slides untouched.
    """
    if not pptx_path.is_file():
        raise FileNotFoundError(f"PPTX not found: {pptx_path}")
    if source == target:
        return 0
    source_attr = f'typeface="{source}"'.encode("utf-8")
    target_attr = f'typeface="{target}"'.encode("utf-8")
    with zipfile.ZipFile(pptx_path) as archive:
        infos = archive.infolist()
        parts = {info.filename: archive.read(info.filename) for info in infos}
    changed = 0
    for name, payload in parts.items():
        if not _BODY_SLIDE_PART.fullmatch(name):
            continue
        count = payload.count(source_attr)
        if count:
            parts[name] = payload.replace(source_attr, target_attr)
            changed += count
    if not changed:
        return 0
    with tempfile.NamedTemporaryFile(
        mode="wb",
        suffix=".pptx",
        prefix=f".{pptx_path.stem}.font-",
        dir=pptx_path.parent,
        delete=False,
    ) as handle:
        temp_path = Path(handle.name)
    try:
        with zipfile.ZipFile(temp_path, "w", zipfile.ZIP_DEFLATED) as output:
            for info in infos:
                output.writestr(info, parts[info.filename])
        temp_path.replace(pptx_path)
    except BaseException:
        temp_path.unlink(missing_ok=True)
        raise
    return changed


def count_pptx_typeface(pptx_path: Path, *, typeface: str) -> int:
    """Count explicit typeface references in generated body-slide XML parts."""
    if not pptx_path.is_file():
        raise FileNotFoundError(f"PPTX not found: {pptx_path}")
    typeface_attr = f'typeface="{typeface}"'.encode("utf-8")
    with zipfile.ZipFile(pptx_path) as archive:
        return sum(
            archive.read(info.filename).count(typeface_attr)
            for info in archive.infolist()
            if _BODY_SLIDE_PART.fullmatch(info.filename)
        )


_FONT_ALIASES = {
    PRIMARY_CJK_FONT: ("source han sans sc", "sourcehansanssc", "思源黑体"),
    LEGACY_CJK_FONT: ("microsoft yahei", "微软雅黑"),
}


def _families_from_fc_line(rest: str) -> list[str]:
    """Split the family field of one ``fc-list`` line into family names."""
    family_segment = rest.split(":", 1)[0]
    return [family.strip() for family in family_segment.split(",") if family.strip()]


def installed_font_families(fc_list_output: str) -> set[str]:
    """Return normalized family names parsed from raw ``fc-list`` output."""
    families: set[str] = set()
    for line in fc_list_output.splitlines():
        path, sep, rest = line.partition(":")
        if not sep or not path.strip():
            continue
        for family in _families_from_fc_line(rest):
            normalized = _normalized_font_name(family)
            if normalized:
                families.add(normalized)
    return families


def font_family_installed(fc_list_output: str, family_name: str) -> bool:
    """Whether ``family_name`` matches an installed family exactly.

    Substring checks would report ``Arial`` as installed when only
    ``Arial Black`` exists, so compare whole normalized family names.
    """
    return _normalized_font_name(family_name) in installed_font_families(fc_list_output)


def resolve_font_file(font_name: str, fc_list_output: str) -> str | None:
    """Return the on-disk file for ``font_name`` from raw ``fc-list`` output.

    ``fc-list`` prints lines shaped like ``/path/to/font.otf: Family:style=...``.
    Matching compares whole normalized family names against the aliases so
    ``Source Han Sans SC`` is found regardless of localisation without
    substring false positives. Returns ``None`` when unresolved.
    """
    aliases = {
        _normalized_font_name(alias)
        for alias in _FONT_ALIASES.get(font_name, (font_name,))
    }
    for line in fc_list_output.splitlines():
        path, sep, rest = line.partition(":")
        if not sep or not path.strip():
            continue
        families = {
            _normalized_font_name(family) for family in _families_from_fc_line(rest)
        }
        if families & aliases:
            return path.strip()
    return None
