# Copyright (c) 2024 Everypin
# GNU General Public License v3.0 (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import annotations

from logging import getLogger
from typing import TYPE_CHECKING

import requests
from pydantic import SecretStr
from requests_oauth2client import ApiClient

from hardpy.common.stand_cloud.exception import StandCloudError
from hardpy.common.stand_cloud.utils import StandCloudAPIMode, StandCloudAddr

if TYPE_CHECKING:
    from requests import Response


class StandCloudConnector:
    """StandCloud API connector."""

    def __init__(  # noqa: PLR0913
        self,
        addr: str = "standcloud.everypin.io",
        api_mode: StandCloudAPIMode = StandCloudAPIMode.HARDPY,
        api_version: int = 1,
        api_key: str | None = None,
        verify_ssl: bool = True,
        timeout_sec: int | None = 10,
    ) -> None:
        """Create StandCloud API connector.

        Args:
            addr (str): StandCloud service name.
            api_mode (StandCloudAPIMode): StandCloud API mode,
                hardpy for test stand, integration for third-party service.
                Default: StandCloudAPIMode.HARDPY.
            api_version (int): StandCloud API version.
                Default: 1.
            api_key (str | None): StandCloud API key.
                Default: None.
            verify_ssl (bool): default api verification ssl policy.
            timeout_sec (int | None): default api response timeout.
        """
        self._addr: StandCloudAddr = StandCloudAddr(
            domain=addr,
            api="https://" + addr + f"/{api_mode.value}/api/v{api_version}",
        )

        self._client_id = "hardpy-report-uploader"
        self._token: SecretStr | None = api_key
        self._verify_ssl = verify_ssl
        self._timeout_sec = timeout_sec
        self._log = getLogger(__name__)

    @property
    def addr(self) -> str:
        """Get StandCloud service name."""
        return self._addr.domain

    @property
    def api_url(self) -> str:
        """Get StandCloud API URL."""
        return self._addr.api

    def get_api(self, endpoint: str) -> ApiClient:
        """Get StandCloud API client.

        Args:
            endpoint (str): endpoint address.

        Returns:
            ApiClient: API clinet
        """
        return self._get_api(endpoint)

    def healthcheck(self) -> Response:
        """Healthcheck of StandCloud API.

        Returns:
            Response: healthcheck response

        Raises:
            StandCloudError: if StandCloud is unavailable
        """
        api = self._get_api("healthcheck")

        try:
            resp = api.get()
        except Exception as exc:
            raise StandCloudError(exc) from exc

        return resp

    def _get_api(self, endpoint: str) -> ApiClient:
        session = requests.Session()
        # Is StandCloud has non-auth access?
        if self._token is not None:
            session.headers["Authorization"] = f"Bearer {self._token_manager.api_key}"

        return ApiClient(
            f"{self._addr.api}/{endpoint}",
            session=session,
            verify=self._verify_ssl,
            timeout=self._timeout_sec,
        )
