"""Tests for icpgraph install --platform routing.

This module tests the icpgraph-specific install destinations.
The legacy graphify tests remain in test_install.py.
"""
from pathlib import Path
from unittest.mock import patch
import pytest


PLATFORMS = {
    "claude": (".claude/skills/icpgraph/SKILL.md",),
    "codex": (".agents/skills/icpgraph/SKILL.md",),
    "opencode": (".config/opencode/skills/icpgraph/SKILL.md",),
    "aider": (".aider/icpgraph/SKILL.md",),  # Note: no /skills/ subdir
    "copilot": (".copilot/skills/icpgraph/SKILL.md",),
    "claw": (".openclaw/skills/icpgraph/SKILL.md",),
    "droid": (".factory/skills/icpgraph/SKILL.md",),
    "trae": (".trae/skills/icpgraph/SKILL.md",),
    "trae-cn": (".trae-cn/skills/icpgraph/SKILL.md",),
    "hermes": (".hermes/skills/icpgraph/SKILL.md",),
    "kiro": (".kiro/skills/icpgraph/SKILL.md",),
    "antigravity": (".agent/skills/icpgraph/SKILL.md",),
    "windows": (".claude/skills/icpgraph/SKILL.md",),
}


def _install(tmp_path, platform):
    """Helper to install to a test directory."""
    from icpgraph.__main__ import install
    with patch("icpgraph.__main__.Path.home", return_value=tmp_path):
        install(platform=platform)


class TestICPGraphInstallDestinations:
    """Test that icpgraph installs to correct platform directories."""

    def test_install_claude(self, tmp_path):
        _install(tmp_path, "claude")
        assert (tmp_path / ".claude" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_codex(self, tmp_path):
        _install(tmp_path, "codex")
        assert (tmp_path / ".agents" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_opencode(self, tmp_path):
        _install(tmp_path, "opencode")
        assert (tmp_path / ".config" / "opencode" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_aider(self, tmp_path):
        """Aider uses atypical path without /skills/ subdir."""
        _install(tmp_path, "aider")
        assert (tmp_path / ".aider" / "icpgraph" / "SKILL.md").exists()

    def test_install_copilot(self, tmp_path):
        _install(tmp_path, "copilot")
        assert (tmp_path / ".copilot" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_claw(self, tmp_path):
        _install(tmp_path, "claw")
        assert (tmp_path / ".openclaw" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_droid(self, tmp_path):
        _install(tmp_path, "droid")
        assert (tmp_path / ".factory" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_trae(self, tmp_path):
        _install(tmp_path, "trae")
        assert (tmp_path / ".trae" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_trae_cn(self, tmp_path):
        _install(tmp_path, "trae-cn")
        assert (tmp_path / ".trae-cn" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_hermes(self, tmp_path):
        """Hermes reuses skill-claw.md (no separate skill-hermes.md)."""
        _install(tmp_path, "hermes")
        assert (tmp_path / ".hermes" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_kiro(self, tmp_path):
        _install(tmp_path, "kiro")
        assert (tmp_path / ".kiro" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_antigravity(self, tmp_path):
        """Antigravity reuses skill.md (no separate skill-antigravity.md)."""
        _install(tmp_path, "antigravity")
        assert (tmp_path / ".agent" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_install_windows(self, tmp_path):
        _install(tmp_path, "windows")
        assert (tmp_path / ".claude" / "skills" / "icpgraph" / "SKILL.md").exists()

    @pytest.mark.parametrize("platform", list(PLATFORMS.keys()))
    def test_skill_file_content_not_empty(self, tmp_path, platform):
        """Verify skill file is written with content."""
        _install(tmp_path, platform)
        expected_path = tmp_path / PLATFORMS[platform][0]
        assert expected_path.exists()
        assert expected_path.read_text()  # Not empty
        assert "icp" in expected_path.read_text().lower()  # Contains ICP-related content


class TestICPGraphInstallEdgeCases:
    """Test edge cases and special handling."""

    def test_install_invalid_platform_error(self, tmp_path):
        """Should raise error for unknown platform."""
        from icpgraph.__main__ import install
        with patch("icpgraph.__main__.Path.home", return_value=tmp_path):
            with pytest.raises(SystemExit):
                install(platform="unknown_platform")

    def test_install_creates_parent_dirs(self, tmp_path):
        """Should create all parent directories if they don't exist."""
        _install(tmp_path, "claude")
        # If parent dirs weren't created, the file wouldn't exist
        assert (tmp_path / ".claude" / "skills" / "icpgraph" / "SKILL.md").exists()

    def test_skill_file_is_readable(self, tmp_path):
        """Installed skill file should be valid markdown."""
        _install(tmp_path, "claude")
        skill_path = tmp_path / ".claude" / "skills" / "icpgraph" / "SKILL.md"
        content = skill_path.read_text()
        assert "# " in content  # Has markdown headers
        assert "/icp" in content  # Has /icp trigger


class TestICPGraphPackagedFiles:
    """Verify that packaged skill files exist in icpgraph/ module."""

    def test_skill_files_exist(self):
        """All referenced skill files should exist in package."""
        from pathlib import Path
        skill_dir = Path(__file__).parent.parent / "icpgraph"

        expected_files = [
            "skill.md",
            "skill-codex.md",
            "skill-opencode.md",
            "skill-aider.md",
            "skill-copilot.md",
            "skill-claw.md",
            "skill-droid.md",
            "skill-trae.md",
            "skill-kiro.md",
            "skill-windows.md",
        ]

        for fname in expected_files:
            fpath = skill_dir / fname
            assert fpath.exists(), f"Missing packaged skill file: {fname}"
            assert fpath.read_text(), f"Empty skill file: {fname}"
