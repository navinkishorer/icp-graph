# icpgraph Install Destinations

Reference guide for where `icpgraph install --platform <P>` writes skill files.

## Quick Reference

| Platform | Destination | Skill File | Notes |
|----------|-------------|------------|-------|
| claude | `~/.claude/skills/icpgraph/SKILL.md` | skill.md | Default; also writes CLAUDE.md rules |
| windows | `~/.claude/skills/icpgraph/SKILL.md` | skill-windows.md | Claude Code on Windows |
| codex | `~/.agents/skills/icpgraph/SKILL.md` | skill-codex.md | OpenAI Codex |
| opencode | `~/.config/opencode/skills/icpgraph/SKILL.md` | skill-opencode.md | OpenCode IDE |
| copilot | `~/.copilot/skills/icpgraph/SKILL.md` | skill-copilot.md | GitHub Copilot CLI |
| claw | `~/.openclaw/skills/icpgraph/SKILL.md` | skill-claw.md | OpenClaw |
| droid | `~/.factory/skills/icpgraph/SKILL.md` | skill-droid.md | Factory Droid |
| trae | `~/.trae/skills/icpgraph/SKILL.md` | skill-trae.md | Trae |
| trae-cn | `~/.trae-cn/skills/icpgraph/SKILL.md` | skill-trae.md | Trae (China) |
| hermes | `~/.hermes/skills/icpgraph/SKILL.md` | skill-claw.md* | Hermes (reuses Claw file) |
| kiro | `~/.kiro/skills/icpgraph/SKILL.md` | skill-kiro.md | Kiro IDE/CLI |
| antigravity | `~/.agent/skills/icpgraph/SKILL.md` | skill.md* | Google Antigravity (reuses base) |
| aider | `~/.aider/icpgraph/SKILL.md` | skill-aider.md | Aider (atypical path) |

*Special note on reused files — see "Skill File Reuse" below.

---

## Platform Details

### Claude Code (Linux, Mac)

```bash
icpgraph install --platform claude
```

**Destination:** `~/.claude/skills/icpgraph/SKILL.md`  
**Skill File:** `skill.md`  
**Also writes:** `.claude/CLAUDE.md` section (instructions for Claude)  
**Also installs:** PreToolUse hook in `~/.claude/settings.json`

---

### Claude Code (Windows)

```bash
icpgraph install --platform windows
```

**Destination:** `~/.claude/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-windows.md`  
**Also writes:** `.claude/CLAUDE.md` section  
**Also installs:** PreToolUse hook in `~/.claude/settings.json`

---

### OpenAI Codex

```bash
icpgraph install --platform codex
```

**Destination:** `~/.agents/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-codex.md`  
**Also writes:** `.codex/config.toml` section and `.codex/hooks.json` PreToolUse hook

---

### OpenCode

```bash
icpgraph install --platform opencode
```

**Destination:** `~/.config/opencode/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-opencode.md`  
**Also writes:** `.opencode/plugins/icpgraph.js` plugin + registration in `opencode.json`

---

### GitHub Copilot CLI

```bash
icpgraph install --platform copilot
```

**Destination:** `~/.copilot/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-copilot.md`

---

### Aider

```bash
icpgraph install --platform aider
```

**Destination:** `~/.aider/icpgraph/SKILL.md`  
**Skill File:** `skill-aider.md`  
**Note:** Atypical path — no `/skills/` subdirectory

---

### OpenClaw (Claw)

```bash
icpgraph install --platform claw
```

**Destination:** `~/.openclaw/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-claw.md`  
**Also writes:** `AGENTS.md` section (rules)

---

### Factory Droid

```bash
icpgraph install --platform droid
```

**Destination:** `~/.factory/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-droid.md`  
**Also writes:** `AGENTS.md` section

---

### Trae (Standard)

```bash
icpgraph install --platform trae
```

**Destination:** `~/.trae/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-trae.md`  
**Also writes:** `AGENTS.md` section

---

### Trae (China)

```bash
icpgraph install --platform trae-cn
```

**Destination:** `~/.trae-cn/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-trae.md`  
**Also writes:** `AGENTS.md` section

---

### Hermes

```bash
icpgraph install --platform hermes
```

**Destination:** `~/.hermes/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-claw.md` (reused)  
**Also writes:** `AGENTS.md` section

---

### Kiro IDE/CLI

```bash
icpgraph install --platform kiro
```

**Destination:** `~/.kiro/skills/icpgraph/SKILL.md`  
**Skill File:** `skill-kiro.md`  
**Also writes:** `.kiro/steering/icpgraph.md` (steering rules)

---

### Gemini CLI

```bash
icpgraph install --platform gemini
```

**Destination:** `~/.gemini/skills/icpgraph/SKILL.md`  
**Skill File:** `skill.md` (base)  
**Also writes:** `GEMINI.md` section + `.gemini/settings.json` BeforeTool hook

---

### Cursor

```bash
icpgraph install --platform cursor
```

**Destination:** `.cursor/rules/icpgraph.mdc`  
**Content:** Generated inline from `_CURSOR_RULES` constant  
**Note:** Rule-based (not skill file), always-on inclusion via `alwaysApply: true`

---

### Google Antigravity

```bash
icpgraph install --platform antigravity
```

**Destination:** `~/.agent/skills/icpgraph/SKILL.md`  
**Skill File:** `skill.md` (reused)  
**Also writes:** `.agent/rules/icpgraph.md` + `.agent/workflows/icpgraph.md`

---

## Skill File Reuse

Some platforms don't have platform-specific skill files and reuse generic ones:

- **Hermes** uses `skill-claw.md` (compatible with Claw's ecosystem)
- **Antigravity** uses `skill.md` (base generic skill)
- **Gemini** uses `skill.md` (base generic skill)

This is intentional — the skills are compatible enough that separate files aren't needed.

---

## All Packaged Skill Files

Located in `icpgraph/` module:

```
icpgraph/
├── skill.md              # Base skill (used by Claude Code, Gemini, Antigravity)
├── skill-codex.md        # OpenAI Codex variant
├── skill-opencode.md     # OpenCode variant
├── skill-aider.md        # Aider variant
├── skill-copilot.md      # GitHub Copilot CLI variant
├── skill-claw.md         # OpenClaw/Hermes variant
├── skill-droid.md        # Factory Droid variant
├── skill-trae.md         # Trae/Trae-CN variant
├── skill-kiro.md         # Kiro variant
└── skill-windows.md      # Claude Code on Windows variant
```

All are packaged in `pyproject.toml` under `[project.package-data]`.

---

## Installation Flow

```
icpgraph install --platform <P>
  ↓
1. Look up platform in _PLATFORM_CONFIG
2. Get skill_file name (e.g., "skill.md")
3. Copy skill_file from icpgraph/ to skill_dst
4. If claude_md=True, also write CLAUDE.md rules
5. If platform special (Cursor, Gemini, etc.), handle separately
6. Create all parent directories as needed
```

---

## Testing

New test file: `tests/test_icp_install.py`

Tests cover:
- All platform destinations are correct
- Skill files are written with content
- Parent directories are created
- Special cases (Aider, Hermes, etc.)
- Invalid platforms error properly

Legacy tests remain in `tests/test_install.py` (tests graphify, not icpgraph).

---

## Uninstall

```bash
# Remove icpgraph skill from a platform
icpgraph uninstall --platform claude

# Or manually delete the skill directory
rm -r ~/.claude/skills/icpgraph/
```

---

## Troubleshooting

### Skill not found after install

**Check 1:** Did the directory get created?
```bash
ls ~/.claude/skills/icpgraph/  # Should show SKILL.md
```

**Check 2:** Is icpgraph installed?
```bash
icpgraph --version
```

**Check 3:** Restart your IDE/editor (may cache skill list).

### Wrong platform path

**Check:** Run with correct platform flag:
```bash
# Right: --platform followed by platform name
icpgraph install --platform claude

# Wrong: missing --platform flag
icpgraph install claude  # ❌ Does not work
```

### Multiple platforms

Install to each separately:
```bash
icpgraph install --platform claude
icpgraph install --platform cursor
icpgraph install --platform copilot
```

---

## Version Tracking

Install also writes a version marker to detect updates:

```bash
~/.claude/skills/icpgraph/.icpgraph_version
```

Contains installed version number. If you upgrade icpgraph, re-run install to get latest skill file.

---

**Last updated:** 2026-04-15  
**Applies to:** icpgraph v0.4.14+
