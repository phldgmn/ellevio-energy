"""A removed installation (JSON null payload) raises InstallationGoneError, not AttributeError."""

from __future__ import annotations

from datetime import date
from typing import Any

import pytest

from custom_components.ellevio_energy.api import EllevioClient, InstallationGoneError


class _Resp:
    def __init__(self, payload: Any) -> None:
        self.status = 200
        self.headers = {"content-type": "application/json"}
        self._payload = payload

    async def json(self) -> Any:
        return self._payload

    async def __aenter__(self) -> _Resp:
        return self

    async def __aexit__(self, *exc: object) -> None:
        return None


class _Session:
    def __init__(self, payload: Any) -> None:
        self._payload = payload

    def get(self, *_args: Any, **_kwargs: Any) -> _Resp:
        return _Resp(self._payload)


@pytest.mark.parametrize("payload", [None, {"data": None}])
async def test_removed_installation_raises_gone(payload: Any) -> None:
    client = EllevioClient(_Session(payload))  # type: ignore[arg-type]
    with pytest.raises(InstallationGoneError):
        await client.async_get_consumption(
            anlage_id="1", customer_id="c", start=date(2026, 1, 1), end=date(2026, 1, 1)
        )
