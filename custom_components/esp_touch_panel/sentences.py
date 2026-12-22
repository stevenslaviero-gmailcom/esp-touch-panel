"""The custom sentences the Panel's voice features need (timers, Voice list).

Home Assistant only reads custom sentences from `<config>/custom_sentences/<language>/`, and HACS only delivers
this folder, so the integration copies its own files there. Each copy starts with a marker line. A file with the
marker is the integration's: it is refreshed on every setup and removed with the last Panel. A file without it
(one the owner copied by hand, or edited and unmarked) is never touched.
"""

from __future__ import annotations

import logging
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError

_LOGGER = logging.getLogger(__name__)

MARKER = "# Managed by ESP Touch Panel; delete this line to take over this file."
LANGUAGE = "en"
SOURCE = Path(__file__).parent / "custom_sentences" / LANGUAGE


def _destination(hass: HomeAssistant) -> Path:
    return Path(hass.config.path("custom_sentences", LANGUAGE))


def _owned(path: Path) -> bool:
    try:
        with path.open(encoding="utf-8") as handle:
            return handle.readline().rstrip("\r\n") == MARKER
    except (OSError, ValueError):
        return False


def _install(destination: Path) -> bool:
    """Write the marked copies. True when any file changed."""
    changed = False
    for source in sorted(SOURCE.glob("*.yaml")):
        wanted = f"{MARKER}\n{source.read_text(encoding='utf-8')}"
        target = destination / source.name
        if target.exists():
            if not _owned(target):
                _LOGGER.info("%s is not managed by ESP Touch Panel; left as it is", target)
                continue
            if target.read_text(encoding="utf-8") == wanted:
                continue
        destination.mkdir(parents=True, exist_ok=True)
        target.write_text(wanted, encoding="utf-8")
        changed = True
    return changed


def _remove(destination: Path) -> bool:
    removed = False
    for source in SOURCE.glob("*.yaml"):
        target = destination / source.name
        if target.exists() and _owned(target):
            target.unlink()
            removed = True
    return removed


async def _reload_assist(hass: HomeAssistant) -> None:
    if not hass.services.has_service("conversation", "reload"):
        return
    try:
        await hass.services.async_call("conversation", "reload", {}, blocking=True)
    except HomeAssistantError:
        _LOGGER.warning("Could not reload Assist after changing the Panel's custom sentences", exc_info=True)


async def async_install_sentences(hass: HomeAssistant) -> None:
    """Copy the sentence files into the config folder, reloading Assist when they changed."""
    try:
        changed = await hass.async_add_executor_job(_install, _destination(hass))
    except (OSError, ValueError):
        _LOGGER.warning("Could not install the Panel's custom sentences", exc_info=True)
        return
    if changed:
        await _reload_assist(hass)


async def async_remove_sentences(hass: HomeAssistant) -> None:
    """Take back the files the integration installed (only those still carrying the marker)."""
    try:
        removed = await hass.async_add_executor_job(_remove, _destination(hass))
    except (OSError, ValueError):
        _LOGGER.warning("Could not remove the Panel's custom sentences", exc_info=True)
        return
    if removed:
        await _reload_assist(hass)
