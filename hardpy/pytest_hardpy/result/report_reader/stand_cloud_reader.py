# Copyright (c) 2025 Everypin
# GNU General Public License v3.0 (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING
from urllib.parse import urlencode

import requests

from hardpy.common.stand_cloud.connector import StandCloudConnector, StandCloudError

if TYPE_CHECKING:
    from typing import Any

    from requests import Response
    from requests_oauth2client import ApiClient


class StandCloudReader:
    """StandCloud data reader.

    The link to the documentation can be obtained by address:
    https://service_name/integration/api/v1/docs

    For example:
    https://standcloud.everypin.io/integration/api/v1/docs
    """

    def __init__(self, sc_connector: StandCloudConnector) -> None:
        """Create StandCloud reader.

        Args:
            sc_connector (StandCloudConnector): StandCloud connector
        """
        self._sc_connector = sc_connector

    def request(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
        timeout: int | None = None,
    ) -> Response:
        """Get data from endpoint.

        Args:
            endpoint (str): endpoint address.
            params (dict[str, Any] | None, optional): endpoint parameters.
                Defaults to None.
            timeout (int, optional): post timeout in seconds.
                Defaults to resp_timeout_sec in StandCloudConfig from HardpyConfig.

        Returns:
            Response: endpoint data.
        """
        return self._request(endpoint=endpoint, params=params, timeout=timeout)

    def test_run_by_id(
        self,
        run_id: str | None = None,
        timeout: int | None = None,
    ) -> dict:
        """Get run data from '/test_run' endpoint.

        Args:
            run_id (str): UUIDv4 test run identifier.
                Example: "3fa85f64-5717-4562-b3fc-2c963f66afa6"
            timeout (int, optional): post timeout in seconds.
                Defaults to resp_timeout_sec in StandCloudConfig from HardpyConfig.

        Returns:
            Response: test run data.
        """
        try:
            resp = self._request(
                endpoint=f"test_run/{run_id}",
                timeout=timeout,
            )
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code
            if status_code == HTTPStatus.UNPROCESSABLE_ENTITY:
                msg = f"StandCloud: Invalid UUID format, code:{status_code}"
                raise StandCloudError(msg) from exc
            if status_code == HTTPStatus.NOT_FOUND:
                msg = (
                    f"StandCloud: test run with {run_id} not found, code:{status_code}"
                )
                raise StandCloudError(msg) from exc
        else:
            return data

    def test_run(
        self,
        params: dict[str, Any],
        timeout: int | None = None,
    ) -> list[dict]:
        """Get run data from '/test_run' endpoint.

        Args:
            params (dict[str, Any] | None, optional): test_run parameters.
                Defaults to None.
            timeout (int, optional): post timeout in seconds.
                Defaults to resp_timeout_sec in StandCloudConfig from HardpyConfig.

        Returns:
            Response: test run data.
        """
        return self._filter_request(
            endpoint="test_run",
            params=params,
            timeout=timeout,
        )

    def tested_dut(
        self,
        params: dict[str, Any],
        timeout: int | None = None,
    ) -> list[dict]:
        """Get tested DUT's data from '/tested_dut' endpoint.

        Args:
            params (dict[str, Any]): tested DUT filters:
                Examples: {
                    "test_stand_name": "Stand 1",
                    "part_number": "part_number_1",
                    "firmware_version": "1.2.3",
                }
            timeout (int, optional): post timeout in seconds.
                Defaults to resp_timeout_sec in StandCloudConfig from HardpyConfig.

        Returns:
            Response: tested dut data.
        """
        return self._filter_request(
            endpoint="tested_dut",
            params=params,
            timeout=timeout,
        )

    def _filter_request(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
        timeout: int | None = None,
    ) -> list[dict]:
        try:
            resp = self._request(endpoint=endpoint, params=params, timeout=timeout)
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code
            if status_code == HTTPStatus.UNPROCESSABLE_ENTITY:
                msg = f"StandCloud reject filter parameters, code:{status_code}"
                raise StandCloudError(msg) from exc
        else:
            if resp.status_code == HTTPStatus.OK and data.len() == 0:
                msg = "StandCloud error: No data with applied filters found"
                raise StandCloudError(msg)

            return data

    def _request(
        self,
        endpoint: str,
        params: dict[str, Any] | None = None,
        timeout: int | None = None,
    ) -> Response:
        api = self._build_api(endpoint=endpoint, params=params)
        try:
            resp = api.get(timeout=timeout, raise_for_status=False)
        except requests.exceptions.RequestException as exc:
            raise StandCloudError(exc) from exc
        except Exception as exc:
            msg = f"Hardpy internal error, {exc}"
            raise StandCloudError(msg) from exc
        else:
            return resp

    def _build_api(self, endpoint: str, params: dict | None = None) -> ApiClient:
        if params is None:
            return self._sc_connector.get_api(f"{endpoint}")
        encoded_params = urlencode(params)
        return self._sc_connector.get_api(f"{endpoint}?{encoded_params}")
