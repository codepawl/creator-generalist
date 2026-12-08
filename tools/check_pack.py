"""Check the hard rules in AGENTS.md that a machine can verify.

Usage: python3 tools/check_pack.py [repo folder]

Prints one line per problem, naming the file and the fix, then "clean" or "<n> problems". Exits 1 on any problem.
Standard library only, so it runs anywhere Python 3.9+ does.
"""

import json
import pathlib
import re
import sys

MAX_SKILL_LINES = 100
COMMANDS = {"3dg", "2dg", "gameg"}
SKILL_KEYS = {"name", "description", "license"}
COMMAND_KEYS = SKILL_KEYS | {"argument-hint", "disable-model-invocation"}

# Each mode family: the command that lists it, the main skill, and the modes every listed file must name.
MODE_FAMILIES = {
    "3D": {
        "command": "3dg",
        "skill": "plugins/3d-generalist/skills/3d-generalist/SKILL.md",
        "modes": ["cutaway", "story", "world", "character", "asset"],
    },
    "2D": {
        "command": "2dg",
        "skill": "plugins/2d-generalist/skills/2d-generalist/SKILL.md",
        "modes": ["vox-now", "script", "photos", "map", "chart-timeline", "archival-collage", "design", "audit"],
    },
    "game": {
        "command": "gameg",
        "skill": "plugins/game-generalist/skills/game-generalist/SKILL.md",
        "modes": ["prototype", "game", "polish"],
    },
}

# Private data that must never ship. Default install paths in tool-detection scripts use /Applications or Program
# Files, which these do not match.
PRIVATE_PATTERNS = [
    (re.compile(r"/Users/(?!Shared\b)[A-Za-z][\w.-]*/"), "a macOS home folder; use {{WORK_DIR}} or {{SKILL_DIR}}"),
    (re.compile(r"/home/(?!runner\b|user\b)[a-z][\w.-]*/"), "a Linux home folder; use {{WORK_DIR}} or {{SKILL_DIR}}"),
    (re.compile(r"[A-Za-z]:\\\\?Users\\\\?(?!Public\b)[A-Za-z]"), "a Windows home folder; use {{WORK_DIR}} or {{SKILL_DIR}}"),
    # ~/.agents/skills/ is the standard Codex skill folder, so only the other ~/.agents folders count as personal.
    (re.compile(r"~/\.agents/(tools|references|hooks|memory|machines)/|~/[D]ocuments/"), "a personal folder; use {{WORK_DIR}} or {{SKILL_DIR}}"),
    (re.compile(r"\b(sk-[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{30,}|hf_[A-Za-z0-9]{30,}|AKIA[0-9A-Z]{16})\b"), "a key or token"),
]
# Letters only Vietnamese uses: a-breve, d-stroke, o-horn, u-horn and the Latin Extended Additional tone letters. Escaped
# so this file holds no Vietnamese text itself.
VIETNAMESE_LETTERS = [0x102, 0x103, 0x110, 0x111, 0x1A0, 0x1A1, 0x1AF, 0x1B0, *range(0x1EA0, 0x1EFA)]
VIETNAMESE = re.compile("[" + "".join(map(chr, VIETNAMESE_LETTERS)) + "]")
TEXT_SUFFIXES = {".md", ".py", ".mjs", ".js", ".json", ".toml", ".yaml", ".yml", ".sh", ".html", ".txt"}


def read_frontmatter(skill_file):
    """The frontmatter as (ordered list of (key, raw value)), or None when the file has none."""
    lines = skill_file.read_text(encoding="utf-8").split("\n")
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        return None
    closing = lines.index("---", 1)
    pairs = []
    for line in lines[1:closing]:
        key, separator, value = line.partition(":")
        if separator and not line[:1].isspace():
            pairs.append((key.strip(), value.strip()))
    return pairs


def check_frontmatter(repo, skill_file, skill_name, problems):
    """skill_file is relative to repo, so problems name it the way a contributor sees it."""
    pairs = read_frontmatter(repo / skill_file)
    if pairs is None:
        problems.append(f"{skill_file}: no frontmatter; start the file with --- name, description, license ---")
        return
    fields = dict(pairs)
    allowed = COMMAND_KEYS if skill_name in COMMANDS else SKILL_KEYS
    for key in fields:
        if key not in allowed:
            problems.append(f"{skill_file}: frontmatter key '{key}' is not allowed; keep only {sorted(allowed)}")
    for key in sorted(allowed - fields.keys()):
        problems.append(f"{skill_file}: frontmatter is missing '{key}'")
    if fields.get("name") not in (None, skill_name):
        problems.append(f"{skill_file}: name '{fields['name']}' must match its folder '{skill_name}'")
    check_description(skill_file, fields.get("description"), problems)
    if skill_name in COMMANDS and fields.get("disable-model-invocation") != "true":
        problems.append(f"{skill_file}: a command needs 'disable-model-invocation: true'")


def check_description(skill_file, raw_description, problems):
    if raw_description is None:
        return
    if not (raw_description.startswith('"') and raw_description.endswith('"')):
        problems.append(f"{skill_file}: wrap description in double quotes so it parses as YAML")
        return
    try:
        description = json.loads(raw_description)
    except json.JSONDecodeError:
        problems.append(f"{skill_file}: description is not a valid double-quoted string; escape inner quotes as \\\"")
        return
    if re.search(r"\bUse for[.,]?\s*$", description):
        problems.append(f"{skill_file}: description ends in a bare 'Use for'; list the trigger phrases or drop it")


def check_skill(repo, skill_folder, problems):
    skill_file = skill_folder / "SKILL.md"
    relative = skill_file.relative_to(repo)
    if not skill_file.is_file():
        problems.append(f"{relative.parent}: skill folder has no SKILL.md")
        return
    text = skill_file.read_text(encoding="utf-8")
    line_count = text.count("\n") + (0 if text.endswith("\n") else 1)
    if line_count > MAX_SKILL_LINES:
        problems.append(f"{relative}: {line_count} lines, over {MAX_SKILL_LINES}; move detail into references/")
    check_frontmatter(repo, relative, skill_folder.name, problems)
    if skill_folder.name in COMMANDS:
        check_command_policy(repo, skill_folder, problems)


def check_command_policy(repo, skill_folder, problems):
    agent_file = skill_folder / "agents" / "openai.yaml"
    relative = agent_file.relative_to(repo)
    if not agent_file.is_file():
        problems.append(f"{relative}: missing; a command needs it with policy: allow_implicit_invocation: false")
        return
    text = agent_file.read_text(encoding="utf-8")
    if not re.search(r"(?m)^policy:\s*\n(?:[ \t]+.*\n)*?[ \t]+allow_implicit_invocation:\s*false\b", text + "\n"):
        problems.append(f"{relative}: put allow_implicit_invocation: false under a top-level policy: block")


def check_no_stray_command_flags(repo, skill_folders, problems):
    for skill_folder in skill_folders:
        skill_file = skill_folder / "SKILL.md"
        if skill_folder.name in COMMANDS or not skill_file.is_file():
            continue
        if "disable-model-invocation" in skill_file.read_text(encoding="utf-8").split("---")[1]:
            problems.append(f"{skill_file.relative_to(repo)}: only the commands {sorted(COMMANDS)} may set disable-model-invocation")


def check_install_lists(repo, skill_folders, problems):
    readme = (repo / "README.md").read_text(encoding="utf-8")
    install = (repo / "INSTALL.md").read_text(encoding="utf-8")
    for skill_folder in skill_folders:
        folder = skill_folder.relative_to(repo).as_posix()
        for name, text in (("README.md", readme), ("INSTALL.md", install)):
            if f"`{folder}`" not in text:
                problems.append(f"{name}: add `{folder}` to the Install by hand folder list")


def check_marketplace(repo, problems):
    marketplace = json.loads((repo / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
    listed = {entry["name"]: entry.get("source") for entry in marketplace["plugins"]}
    readme = (repo / "README.md").read_text(encoding="utf-8")
    install = (repo / "INSTALL.md").read_text(encoding="utf-8")
    for plugin_folder in sorted((repo / "plugins").iterdir()):
        if not plugin_folder.is_dir():
            continue
        plugin = plugin_folder.name
        if listed.get(plugin) != f"./plugins/{plugin}":
            problems.append(f".claude-plugin/marketplace.json: add {plugin} with source ./plugins/{plugin}")
        if not (plugin_folder / ".claude-plugin" / "plugin.json").is_file():
            problems.append(f"plugins/{plugin}: missing .claude-plugin/plugin.json")
        for name, text in (("README.md", readme), ("INSTALL.md", install)):
            if f"install {plugin}@creator-generalist" not in text:
                problems.append(f"{name}: add the install line for {plugin}@creator-generalist")


def check_modes(repo, problems):
    readme = (repo / "README.md").read_text(encoding="utf-8")
    for family, spec in MODE_FAMILIES.items():
        command = spec["command"]
        command_file = next((repo / "plugins").glob(f"*/skills/{command}/SKILL.md"), None)
        files = [repo / spec["skill"], repo / "harness" / "gemini" / f"{command}.toml", repo / "harness" / "opencode" / f"{command}.md"]
        if command_file is None:
            problems.append(f"plugins: the {family} command {command} is missing")
            continue
        files.insert(1, command_file)
        hint = dict(read_frontmatter(command_file) or []).get("argument-hint", "")
        hinted = re.findall(r"\[([^\]]*)\]", hint)
        if not hinted or hinted[0].split("|") != spec["modes"]:
            problems.append(f"{command_file.relative_to(repo)}: argument-hint must list the {family} modes {'|'.join(spec['modes'])}")
        for mode_file in files:
            check_file_names_modes(repo, mode_file, family, spec["modes"], problems)
        command_examples = f"/{command} "
        for mode in spec["modes"]:
            if not re.search(rf"(?<![\w-]){re.escape(mode)}(?![\w-])", readme):
                problems.append(f"README.md: name the {family} mode '{mode}' ({command_examples}{mode} ...)")


def check_file_names_modes(repo, mode_file, family, modes, problems):
    if not mode_file.is_file():
        problems.append(f"{mode_file.relative_to(repo)}: missing; it must list the {family} modes")
        return
    text = mode_file.read_text(encoding="utf-8")
    for mode in modes:
        if not re.search(rf"(?<![\w-]){re.escape(mode)}(?![\w-])", text):
            problems.append(f"{mode_file.relative_to(repo)}: name the {family} mode '{mode}'")


def tracked_text_files(repo):
    for path in sorted(repo.rglob("*")):
        relative_parts = path.relative_to(repo).parts
        if any(part in {".git", "node_modules", "__pycache__", ".pytest_cache"} for part in relative_parts):
            continue
        if path.is_file() and path.suffix in TEXT_SUFFIXES:
            yield path


def check_private_data(repo, problems):
    this_file = pathlib.Path(__file__).resolve()
    for path in tracked_text_files(repo):
        if path.resolve() == this_file:
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line in enumerate(text.split("\n"), 1):
            for pattern, what in PRIVATE_PATTERNS:
                if pattern.search(line):
                    problems.append(f"{path.relative_to(repo)}:{number}: {what}")
            if VIETNAMESE.search(line):
                problems.append(f"{path.relative_to(repo)}:{number}: Vietnamese text; the pack is English only")


def main():
    repo = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent).resolve()
    skill_folders = sorted(path for path in (repo / "plugins").glob("*/skills/*") if path.is_dir())
    problems = []
    for skill_folder in skill_folders:
        check_skill(repo, skill_folder, problems)
    check_no_stray_command_flags(repo, skill_folders, problems)
    check_install_lists(repo, skill_folders, problems)
    check_marketplace(repo, problems)
    check_modes(repo, problems)
    check_private_data(repo, problems)
    for problem in problems:
        print(problem)
    print("clean" if not problems else f"{len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
