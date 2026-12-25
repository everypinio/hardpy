# Copyright (c) 2024 Everypin
# GNU General Public License v3.0 (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import annotations

from http import HTTPStatus
from typing import TYPE_CHECKING
from uuid import UUID

import requests
from pydantic import ValidationError

from hardpy.common.stand_cloud.connector import StandCloudConnector, StandCloudError

if TYPE_CHECKING:
    from requests import Response

    from hardpy.pytest_hardpy.db.schema import ResultRunStore


class StandCloudLoader:
    """StandCloud report generator."""

    def __init__(self, sc_connector: StandCloudConnector) -> None:
        """Create StandCLoud loader.

        Args:
            sc_connector (StandCloudConnector): StandCloud API factory
        """
        self._sc_connector = sc_connector

    def load(self, report: ResultRunStore, timeout: int | None = None) -> UUID:
        """Load report to the StandCloud.

        Args:
            report (ResultRunStore): report
            timeout (int, optional): post timeout in seconds.
                Defaults to resp_timeout_sec in StandCloudConfig from HardpyConfig.

        Returns:
            Response: StandCloud load response, must be 201

        Raises:
            StandCloudError: if report not uploaded to StandCloud
        """
        api = self._sc_connector.get_api("test_report")
        sc_report = self._convert_to_sc_format(report)

        try:
            resp = api.post(
                json=sc_report.model_dump(),
                timeout=timeout,
            )
            data = resp.json()
        except requests.exceptions.HTTPError as exc:
            status_code = exc.response.status_code
            if status_code == HTTPStatus.UNPROCESSABLE_ENTITY:
                msg = f"StandCloud reject report, code:{status_code}"
                raise StandCloudError(msg) from exc
            if status_code == HTTPStatus.INTERNAL_SERVER_ERROR:
                msg = f"StandCloud internal error, code {status_code}"
                raise StandCloudError(msg) from exc
            msg = f"StandCloud unexpected error, code {status_code}"
            raise StandCloudError(msg) from exc

        except requests.exceptions.RequestException as exc:
            raise StandCloudError(exc) from exc

        except Exception as exc:
            msg = f"Hardpy internal error, {exc}"
            raise StandCloudError(msg) from exc

        if resp.status_code != HTTPStatus.CREATED:
            msg = f"Status code: {resp.status_code}, text: {resp.text}"
            raise StandCloudError(msg)

        try:
            report_id = UUID(data)
        except (ValidationError, TypeError) as exc:
            msg = f"Response is not valid UUID, text: {resp.text}"
            raise StandCloudError(msg) from exc

        return report_id

    def healthcheck(self) -> Response:
        """Healthcheck of StandCloud API.

        Returns:
            Response: StandCloud healthcheck response, must be 200

        Raises:
            StandCloudError: if StandCloud is unavailable
        """
        return self._sc_connector.healthcheck()

    def _convert_to_sc_format(self, report: ResultRunStore) -> ResultRunStore:
        """Convert report to StandCloud format.

        StandCloud expects parameters to be not empty.
        If a parameter is None, it will be replaced with "unknown".
        """
        unknown_param = "unknown"
        # test stand name
        if not report.test_stand.name:
            report.test_stand.name = unknown_param
        # DUT part number
        if not report.dut.part_number:
            report.dut.part_number = unknown_param
        # DUT name
        if not report.dut.name:
            report.dut.name = report.dut.part_number
        # sub unit part number and name
        for sub_unit in report.dut.sub_units:
            if not sub_unit.part_number:
                sub_unit.part_number = unknown_param
            if not sub_unit.name:
                sub_unit.name = sub_unit.part_number
        # instrument part number and name
        for instrument in report.test_stand.instruments:
            if not instrument.part_number:
                instrument.part_number = unknown_param
            if not instrument.name:
                instrument.name = instrument.part_number
        return report
