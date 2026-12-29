# Copyright (c) 2024 Everypin
# GNU General Public License v3.0 (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import annotations

from http import HTTPStatus
from logging import getLogger
from typing import TYPE_CHECKING

import requests
from requests_oauth2client import ApiClient

from hardpy.common.stand_cloud.exception import StandCloudError
from hardpy.common.stand_cloud.utils import StandCloudAPIMode, StandCloudAddr

if TYPE_CHECKING:
    from pydantic import SecretStr
    from requests import Response


class StandCloudConnector:
    """StandCloud API connector."""

    def __init__(  # noqa: PLR0913
        self,
        addr: str = "standcloud.everypin.io",
        api_mode: StandCloudAPIMode = StandCloudAPIMode.HARDPY,
        api_version: int = 1,
        api_key: SecretStr | None = None,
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
            response = api.get()
        except requests.exceptions.HTTPError as exc:
            raise StandCloudError(exc) from exc

        except requests.exceptions.RequestException as exc:
            raise StandCloudError(exc) from exc

        except Exception as exc:
            raise StandCloudError(exc) from exc

        if response.status_code != HTTPStatus.OK:
            url = response.url
            code = response.status_code
            msg = f"StandCloud healthcheck at {url} is unavailable, status code: {code}"
            raise StandCloudError(msg)

        # if the response.text contains invalid page data but status code is 200:
        if response.status_code == HTTPStatus.OK and response.text != "{}":
            msg = f"StandCloud healthcheck at {response.url} is unavailable"
            raise StandCloudError(msg)

        return response

    def _get_api(self, endpoint: str) -> ApiClient:
        session = requests.Session()
        # Is StandCloud has non-auth access?
        if self._token is not None:
            session.headers["Authorization"] = (
                f"Bearer {self._token.get_secret_value()}"
            )

        return ApiClient(
            f"{self._addr.api}/{endpoint}",
            session=session,
            verify=self._verify_ssl,
            timeout=self._timeout_sec,
            raise_for_status=True,
        )
