"""Read Iris/OptiFine shader-pack metadata without importing Blender."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import json
import os
import re
import zipfile
import zlib
from pathlib import Path, PurePosixPath
from typing import Iterable


TEXT_EXTENSIONS = {".properties", ".glsl", ".vsh", ".fsh", ".csh", ".lang"}
MAX_TEXT_FILE_BYTES = 4 * 1024 * 1024

_ASSIGNMENT_RE = re.compile(r"^\s*([^#!][^=]*?)\s*=\s*(.*?)\s*$")
_DEFINE_RE = re.compile(
    r"^\s*(?P<comment>//\s*)?#\s*define\s+(?P<name>[A-Za-z_]\w*)"
    r"(?:\s+(?P<value>[^/\r\n]+?))?\s*(?://\s*(?P<description>.*))?$"
)
_CONST_RE = re.compile(
    r"^[ \t]*const\s+(?:bool|int|float|double)\s+(?P<name>[A-Za-z_]\w*)\s*=\s*"
    r"(?P<value>true|false|[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?)\s*;"
    r"(?:[ \t]*//[ \t]*(?P<description>[^\r\n]*))?",
    re.MULTILINE,
)
_VEC3_RE = re.compile(
    r"\bconst\s+vec3\s+(?P<name>[A-Za-z_]\w*)\s*=\s*vec3\s*\(\s*"
    r"(?P<r>[-+]?\d+(?:\.\d+)?)\s*,\s*(?P<g>[-+]?\d+(?:\.\d+)?)\s*,\s*"
    r"(?P<b>[-+]?\d+(?:\.\d+)?)\s*\)\s*;"
)
_CHOICES_RE = re.compile(r"\[([^\]]+)\]")
_PROFILE_RE = re.compile(r"^profile\.(.+)$", re.IGNORECASE)


@dataclass
class ShaderScreenEntry:
    """One item in an Iris/OptiFine shader settings screen."""

    kind: str
    name: str = ""


@dataclass
class ShaderScreen:
    """A settings screen.  The empty name represents the root screen."""

    name: str
    entries: list[ShaderScreenEntry] = field(default_factory=list)
    columns: int = 2


@dataclass
class ShaderOption:
    name: str
    value: object
    kind: str
    enabled: bool = True
    choices: list[str] = field(default_factory=list)
    description: str = ""
    source: str = ""


@dataclass
class ShaderPack:
    source_path: str
    name: str
    root_prefix: str = ""
    properties: dict[str, str] = field(default_factory=dict)
    options: dict[str, ShaderOption] = field(default_factory=dict)
    constants: dict[str, ShaderOption] = field(default_factory=dict)
    colors: dict[str, tuple[float, float, float]] = field(default_factory=dict)
    profiles: dict[str, dict[str, str]] = field(default_factory=dict)
    screens: dict[str, ShaderScreen] = field(default_factory=dict)
    sliders: list[str] = field(default_factory=list)
    option_labels: dict[str, str] = field(default_factory=dict)
    option_comments: dict[str, str] = field(default_factory=dict)
    value_labels: dict[str, dict[str, str]] = field(default_factory=dict)
    value_prefixes: dict[str, str] = field(default_factory=dict)
    value_suffixes: dict[str, str] = field(default_factory=dict)
    screen_labels: dict[str, str] = field(default_factory=dict)
    screen_comments: dict[str, str] = field(default_factory=dict)
    profile_labels: dict[str, str] = field(default_factory=dict)
    profile_comment: str = ""
    language: str = ""
    files_scanned: int = 0
    warnings: list[str] = field(default_factory=list)

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, sort_keys=True)


class ShaderPackError(RuntimeError):
    pass


def _coerce_value(raw: str | None) -> object:
    if raw is None or not raw.strip():
        return True
    value = raw.strip()
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    try:
        if any(marker in value for marker in (".", "e", "E")):
            return float(value)
        return int(value)
    except ValueError:
        return value


def _parse_properties(text: str, pack: ShaderPack) -> None:
    logical_lines: list[str] = []
    pending = ""
    for raw_line in text.splitlines():
        stripped = raw_line.rstrip()
        if stripped.endswith("\\"):
            pending += stripped[:-1] + " "
            continue
        logical_lines.append(pending + stripped)
        pending = ""
    if pending:
        logical_lines.append(pending)

    for line in logical_lines:
        match = _ASSIGNMENT_RE.match(line)
        if not match:
            continue
        key, value = match.group(1).strip(), match.group(2).strip()
        pack.properties[key] = value
        profile_match = _PROFILE_RE.match(key)
        if profile_match:
            profile_name = profile_match.group(1)
            entries = pack.profiles.setdefault(profile_name, {})
            for token in value.split():
                if token.lower().startswith("profile."):
                    includes = entries.setdefault("__include__", "")
                    entries["__include__"] = " ".join(
                        part for part in (includes, token[len("profile.") :]) if part
                    )
                elif token.startswith("!program."):
                    # Program toggles affect Minecraft render passes and have no direct
                    # Blender equivalent.  Preserve them for reports/profile fidelity.
                    entries[token] = "false"
                elif token.startswith("!"):
                    entries[token[1:]] = "false"
                elif ":" in token or "=" in token:
                    separator = ":" if ":" in token else "="
                    option, option_value = token.split(separator, 1)
                    entries[option] = option_value
                else:
                    entries[token] = "true"


def _screen_entry(token: str) -> ShaderScreenEntry:
    lowered = token.lower()
    if lowered == "<empty>":
        return ShaderScreenEntry("spacer")
    if lowered == "<profile>":
        return ShaderScreenEntry("profile")
    if token == "*":
        return ShaderScreenEntry("remaining")
    if len(token) >= 3 and token.startswith("[") and token.endswith("]"):
        return ShaderScreenEntry("screen", token[1:-1])
    return ShaderScreenEntry("option", token)


def _parse_screen_structure(pack: ShaderPack) -> None:
    """Build a navigable settings tree from shaders.properties directives."""

    pack.sliders = list(dict.fromkeys(pack.properties.get("sliders", "").split()))
    for key, raw_value in pack.properties.items():
        lowered = key.lower()
        if lowered == "screen":
            screen_name = ""
        elif lowered.startswith("screen.") and not lowered.endswith(".columns"):
            screen_name = key[len("screen.") :]
        else:
            continue
        column_key = "screen.columns" if not screen_name else f"screen.{screen_name}.columns"
        try:
            columns = max(1, min(8, int(pack.properties.get(column_key, "2"))))
        except ValueError:
            columns = 2
            pack.warnings.append(f"{column_key} 的列数无效，已按 2 列显示")
        pack.screens[screen_name] = ShaderScreen(
            name=screen_name,
            entries=[_screen_entry(token) for token in raw_value.split()],
            columns=columns,
        )
    if "" not in pack.screens:
        # This mirrors Minecraft's automatically populated default screen.
        pack.screens[""] = ShaderScreen("", [ShaderScreenEntry("remaining")], 2)


def _decode_lang_value(value: str) -> str:
    """Decode the Java-properties escapes commonly used by shaderpack lang files."""

    def replace_unicode(match: re.Match[str]) -> str:
        try:
            return chr(int(match.group(1), 16))
        except ValueError:
            return match.group(0)

    value = re.sub(r"\\u([0-9A-Fa-f]{4})", replace_unicode, value)
    decoded = (
        value.replace(r"\n", "\n")
        .replace(r"\t", "\t")
        .replace(r"\=", "=")
        .replace(r"\:", ":")
        .replace(r"\\", "\\")
    )
    # Minecraft's section-sign formatting codes are meaningful in its font
    # renderer, but Blender would display them as literal garbage characters.
    return re.sub(r"§[0-9A-FK-ORa-fk-or]", "", decoded)


def _parse_lang(text: str, language: str, pack: ShaderPack) -> None:
    """Load the labels/tooltips that Minecraft shows for shader settings."""

    pack.language = language
    language_values: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(("#", "!")):
            continue
        match = _ASSIGNMENT_RE.match(raw_line)
        if match:
            language_values[match.group(1).strip()] = _decode_lang_value(match.group(2).strip())

    option_names = sorted(
        set(pack.options) | set(pack.constants), key=lambda item: (-len(item), item)
    )
    for key, value in language_values.items():
        if key == "profile.comment":
            pack.profile_comment = value
        elif key.startswith("option.") and key.endswith(".comment"):
            pack.option_comments[key[len("option.") : -len(".comment")]] = value
        elif key.startswith("option."):
            pack.option_labels[key[len("option.") :]] = value
        elif key.startswith("prefix."):
            pack.value_prefixes[key[len("prefix.") :]] = value
        elif key.startswith("suffix."):
            pack.value_suffixes[key[len("suffix.") :]] = value
        elif key.startswith("screen.") and key.endswith(".comment"):
            pack.screen_comments[key[len("screen.") : -len(".comment")]] = value
        elif key.startswith("screen."):
            pack.screen_labels[key[len("screen.") :]] = value
        elif key.startswith("profile."):
            pack.profile_labels[key[len("profile.") :]] = value
        elif key.startswith("value."):
            remainder = key[len("value.") :]
            option_name = next(
                (name for name in option_names if remainder.startswith(name + ".")), None
            )
            if option_name:
                raw_option_value = remainder[len(option_name) + 1 :]
                pack.value_labels.setdefault(option_name, {})[raw_option_value] = value


def _parse_shader_text(text: str, source: str, pack: ShaderPack) -> None:
    for line in text.splitlines():
        match = _DEFINE_RE.match(line)
        if not match:
            continue
        name = match.group("name")
        if name.startswith(("GL_", "MC_", "IRIS_")):
            continue
        description = (match.group("description") or "").strip()
        choices_match = _CHOICES_RE.search(description)
        choices = choices_match.group(1).split() if choices_match else []
        if choices_match:
            description = (
                description[: choices_match.start()] + description[choices_match.end() :]
            ).strip()
        option = ShaderOption(
            name=name,
            value=_coerce_value(match.group("value")),
            kind="define",
            enabled=match.group("comment") is None,
            choices=choices,
            description=description,
            source=source,
        )
        old = pack.options.get(name)
        if old is None or (not old.choices and option.choices):
            pack.options[name] = option

    for match in _CONST_RE.finditer(text):
        name = match.group("name")
        description = (match.group("description") or "").strip()
        choices_match = _CHOICES_RE.search(description)
        choices = choices_match.group(1).split() if choices_match else []
        if choices_match:
            description = (
                description[: choices_match.start()] + description[choices_match.end() :]
            ).strip()
        pack.constants.setdefault(
            name,
            ShaderOption(
                name=name,
                value=_coerce_value(match.group("value")),
                kind="constant",
                choices=choices,
                description=description,
                source=source,
            ),
        )

    for match in _VEC3_RE.finditer(text):
        pack.colors.setdefault(
            match.group("name"),
            (float(match.group("r")), float(match.group("g")), float(match.group("b"))),
        )


def _find_root(names: Iterable[str]) -> str:
    candidates: list[str] = []
    for name in names:
        posix = PurePosixPath(name.replace("\\", "/"))
        parts = posix.parts
        if "shaders" in parts:
            index = parts.index("shaders")
            candidates.append("/".join(parts[:index]))
    if not candidates:
        return ""
    return min(candidates, key=lambda value: (value.count("/"), len(value)))


def _display_name(path: Path, properties: dict[str, str]) -> str:
    return (
        properties.get("name")
        or properties.get("pack.name")
        or path.stem
        or "Minecraft Shader Pack"
    )


def _scan_entries(path: Path) -> tuple[list[str], callable]:
    if path.is_file() and path.suffix.lower() == ".zip":
        try:
            archive = zipfile.ZipFile(path, "r")
        except zipfile.BadZipFile as exc:
            raise ShaderPackError(f"ZIP 文件已损坏，请重新下载: {path.name}") from exc
        names = [item.filename for item in archive.infolist() if not item.is_dir()]

        def reader(name: str) -> bytes:
            info = archive.getinfo(name)
            if info.file_size > MAX_TEXT_FILE_BYTES:
                raise ShaderPackError(f"文件过大，已停止读取: {name}")
            try:
                return archive.read(info)
            except (RuntimeError, zipfile.BadZipFile, zlib.error) as exc:  # 加密或损坏
                raise ShaderPackError(f"无法读取 {name}: {exc}") from exc

        reader.close = archive.close  # type: ignore[attr-defined]
        return names, reader

    if path.is_dir():
        files = [item for item in path.rglob("*") if item.is_file()]
        names = [item.relative_to(path).as_posix() for item in files]

        def reader(name: str) -> bytes:
            item = path / Path(name)
            if item.stat().st_size > MAX_TEXT_FILE_BYTES:
                raise ShaderPackError(f"文件过大，已停止读取: {name}")
            return item.read_bytes()

        reader.close = lambda: None  # type: ignore[attr-defined]
        return names, reader

    raise ShaderPackError("请选择光影包 ZIP 文件或解压后的文件夹")


def parse_shaderpack(source_path: str | os.PathLike[str]) -> ShaderPack:
    path = Path(source_path).expanduser().resolve()
    names, reader = _scan_entries(path)
    root = _find_root(names)
    pack = ShaderPack(source_path=str(path), name=path.stem, root_prefix=root)

    try:
        shader_prefix = f"{root}/shaders/" if root else "shaders/"
        normalized = {name.replace("\\", "/"): name for name in names}
        shader_files = [
            (clean_name, original_name)
            for clean_name, original_name in normalized.items()
            if clean_name.startswith(shader_prefix)
            and PurePosixPath(clean_name).suffix.lower() in TEXT_EXTENSIONS
        ]
        if not shader_files:
            raise ShaderPackError("这不是 Iris/OptiFine 光影包：里面没有 shaders 文件夹")

        properties_name = shader_prefix + "shaders.properties"
        if properties_name in normalized:
            data = reader(normalized[properties_name])
            _parse_properties(data.decode("utf-8", errors="replace"), pack)

        for clean_name, original_name in shader_files:
            if clean_name == properties_name or clean_name.endswith(".lang"):
                continue
            try:
                data = reader(original_name)
                _parse_shader_text(data.decode("utf-8", errors="replace"), clean_name, pack)
                pack.files_scanned += 1
            except (OSError, KeyError, ShaderPackError) as exc:
                pack.warnings.append(str(exc))

        _parse_screen_structure(pack)

        language_files = [
            (clean_name, original_name)
            for clean_name, original_name in shader_files
            if clean_name.lower().endswith(".lang")
            and "/lang/" in clean_name.lower()
        ]
        by_language = {PurePosixPath(item[0]).stem.lower(): item for item in language_files}
        # 先读英文，再用简体中文覆盖；光影包没有中文翻译的选项仍显示英文
        chosen = [by_language[code] for code in ("en_us", "zh_cn") if code in by_language]
        if not chosen and language_files:
            chosen = sorted(language_files, key=lambda item: item[0].lower())[:1]
        for clean_name, original_name in chosen:
            try:
                data = reader(original_name)
                _parse_lang(
                    data.decode("utf-8", errors="replace"),
                    PurePosixPath(clean_name).stem,
                    pack,
                )
            except (OSError, KeyError, ShaderPackError) as exc:
                pack.warnings.append(str(exc))
    finally:
        reader.close()  # type: ignore[attr-defined]

    pack.name = _display_name(path, pack.properties)
    if not pack.options and not pack.constants:
        pack.warnings.append("没有识别到可调整的光影包选项")
    return pack
