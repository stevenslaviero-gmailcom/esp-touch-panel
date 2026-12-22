"""The integration installs its custom sentence files into the config folder (timers, Voice list).

Seam: a real config entry set up and removed, and the files in the config folder (each test has its own).
"""

from pathlib import Path

from homeassistant.core import ServiceCall
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.esp_touch_panel.const import CONF_PANEL_NAME, DOMAIN
from custom_components.esp_touch_panel.sentences import MARKER, SOURCE

NAMES = ("timers.yaml", "voice_list.yaml")


def installed(hass) -> Path:
    return Path(hass.config.path("custom_sentences", "en"))


async def add_panel(hass, name="esp-touch-panel"):
    entry = MockConfigEntry(domain=DOMAIN, data={CONF_PANEL_NAME: name}, title=name)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def reload_calls(hass) -> list[ServiceCall]:
    calls: list[ServiceCall] = []

    async def reload(call: ServiceCall) -> None:
        calls.append(call)

    hass.services.async_register("conversation", "reload", reload)
    return calls


async def test_setup_installs_both_files_marked_and_reloads_assist(hass):
    calls = reload_calls(hass)

    await add_panel(hass)

    for name in NAMES:
        text = (installed(hass) / name).read_text()
        assert text.startswith(MARKER + "\n")
        assert text.endswith((SOURCE / name).read_text())
    assert len(calls) == 1


async def test_a_second_setup_changes_nothing_and_does_not_reload(hass):
    calls = reload_calls(hass)
    entry = await add_panel(hass)

    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()

    assert len(calls) == 1


async def test_a_marked_file_from_an_older_release_is_refreshed(hass):
    (installed(hass)).mkdir(parents=True)
    (installed(hass) / "timers.yaml").write_text(f"{MARKER}\nold wording\n")

    await add_panel(hass)

    assert "old wording" not in (installed(hass) / "timers.yaml").read_text()


async def test_a_file_the_owner_copied_or_edited_is_never_touched(hass):
    (installed(hass)).mkdir(parents=True)
    (installed(hass) / "timers.yaml").write_text("my own timers\n")
    (installed(hass) / "voice_list.yaml").write_text("# my edit, marker removed\n")

    entry = await add_panel(hass)
    assert (installed(hass) / "timers.yaml").read_text() == "my own timers\n"
    assert (installed(hass) / "voice_list.yaml").read_text() == "# my edit, marker removed\n"

    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert (installed(hass) / "timers.yaml").read_text() == "my own timers\n"
    assert (installed(hass) / "voice_list.yaml").exists()


async def test_deleting_the_last_panel_removes_the_marked_files_and_reloads(hass):
    calls = reload_calls(hass)
    entry = await add_panel(hass)
    (installed(hass) / "other.yaml").write_text("not ours\n")

    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()

    for name in NAMES:
        assert not (installed(hass) / name).exists()
    assert (installed(hass) / "other.yaml").exists()
    assert len(calls) == 2


async def test_deleting_one_of_two_panels_keeps_the_files(hass):
    first = await add_panel(hass, "panel-one")
    await add_panel(hass, "panel-two")

    assert await hass.config_entries.async_remove(first.entry_id)
    await hass.async_block_till_done()

    for name in NAMES:
        assert (installed(hass) / name).exists()


async def test_an_unwritable_config_folder_does_not_stop_setup(hass, monkeypatch):
    def refuse(*args, **kwargs):
        raise PermissionError("read-only")

    monkeypatch.setattr(Path, "write_text", refuse)

    entry = await add_panel(hass)

    assert entry.state.name == "LOADED"


async def test_a_failing_assist_reload_does_not_stop_setup(hass):
    from homeassistant.exceptions import HomeAssistantError

    async def broken(call: ServiceCall) -> None:
        raise HomeAssistantError("reload failed")

    hass.services.async_register("conversation", "reload", broken)

    entry = await add_panel(hass)

    assert entry.state.name == "LOADED"


async def test_a_file_that_is_not_text_is_left_alone_and_does_not_stop_setup(hass):
    installed(hass).mkdir(parents=True)
    (installed(hass) / "timers.yaml").write_bytes(b"\xff\xfe\x00binary")

    entry = await add_panel(hass)

    assert entry.state.name == "LOADED"
    assert (installed(hass) / "timers.yaml").read_bytes() == b"\xff\xfe\x00binary"
