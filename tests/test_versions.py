"""Both parts carry a semver version, and it never goes backwards."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).parent.parent
SEMVER = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
# Raise these when a version is bumped. A lower value in the code means a bump was undone.
FLOOR_INTEGRATION = (1, 0, 0)
FLOOR_FIRMWARE = (1, 0, 0)
FLOOR_BLE_PROXY = (0, 1, 1)


def _parse(version: str) -> tuple[int, ...]:
    match = SEMVER.match(version)
    assert match, f"not MAJOR.MINOR.PATCH: {version!r}"
    return tuple(int(g) for g in match.groups())


def test_integration_version_is_semver_and_not_lower_than_the_floor():
    manifest = json.loads((ROOT / "custom_components/esp_touch_panel/manifest.json").read_text())
    assert _parse(manifest["version"]) >= FLOOR_INTEGRATION


def test_firmware_version_is_semver_and_not_lower_than_the_floor():
    yaml = (ROOT / "firmware/esp_touch_panel.yaml").read_text()
    match = re.search(r'^\s*fw_version:\s*"([^"]+)"', yaml, re.M)
    assert match, "fw_version substitution missing"
    assert _parse(match.group(1)) >= FLOOR_FIRMWARE
    assert "version: ${fw_version}" in yaml  # reported to Home Assistant


def test_ble_proxy_firmware_version_is_semver_and_not_lower_than_the_floor():
    yaml = (ROOT / "firmware/ble_proxy.yaml").read_text()
    match = re.search(r'^\s*fw_version:\s*"([^"]+)"', yaml, re.M)
    assert match, "fw_version substitution missing"
    assert _parse(match.group(1)) >= FLOOR_BLE_PROXY
    assert "version: ${fw_version}" in yaml  # reported to Home Assistant
    assert re.search(r"^bluetooth_proxy:", yaml, re.M)


def test_hacs_installs_the_integration_from_the_release_tag_so_the_manifest_names_the_repository():
    """HACS needs hacs.json with a name, and the manifest's links must not be the placeholder host alone."""
    hacs = json.loads((ROOT / "hacs.json").read_text())
    assert hacs["name"]
    manifest = json.loads((ROOT / "custom_components/esp_touch_panel/manifest.json").read_text())
    for key in ("documentation", "issue_tracker"):
        assert manifest[key].rstrip("/") != "https://github.com", key
