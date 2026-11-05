"""Repair flow: remove an installation Ellevio no longer serves."""

from __future__ import annotations

from homeassistant.components.repairs import ConfirmRepairFlow
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult
from homeassistant.helpers import issue_registry as ir

from .config_flow import _remove_devices
from .const import CONF_ANLAGE_IDS, DOMAIN, OPT_NAMES


class RemoveInstallationRepairFlow(ConfirmRepairFlow):
    """Confirm, then drop the installation from the entry and reload it."""

    def __init__(self, entry_id: str, anlage_id: str) -> None:
        self._entry_id = entry_id
        self._anlage_id = anlage_id

    async def async_step_confirm(self, user_input: dict[str, str] | None = None) -> FlowResult:
        if user_input is None:
            return self.async_show_form(step_id="confirm")
        entry = self.hass.config_entries.async_get_entry(self._entry_id)
        if entry is not None:
            anlage_id = self._anlage_id
            ids = [i for i in entry.data[CONF_ANLAGE_IDS] if i != anlage_id]
            names = {k: v for k, v in entry.options.get(OPT_NAMES, {}).items() if k != anlage_id}
            self.hass.config_entries.async_update_entry(
                entry,
                data={**entry.data, CONF_ANLAGE_IDS: ids},
                options={**entry.options, OPT_NAMES: names},
            )
            _remove_devices(self.hass, entry.entry_id, {anlage_id})
            await self.hass.config_entries.async_reload(entry.entry_id)
        ir.async_delete_issue(self.hass, DOMAIN, f"installation_gone_{self._anlage_id}")
        return self.async_create_entry(data={})


async def async_create_fix_flow(
    hass: HomeAssistant,
    issue_id: str,
    data: dict[str, str | int | float | None] | None,
) -> RemoveInstallationRepairFlow:
    """Flow for an `installation_gone_<anlage_id>` issue."""
    assert data is not None
    return RemoveInstallationRepairFlow(str(data["entry_id"]), str(data["anlage_id"]))
