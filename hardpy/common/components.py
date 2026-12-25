from __future__ import annotations

from typing import TYPE_CHECKING

from hardpy.common.stand_cloud.connector import StandCloudConnector

if TYPE_CHECKING:
    from hardpy.common.config import StandCloudConfig


def build_sc_connector(
    sc_config: StandCloudConfig,
) -> StandCloudConnector:
    """Build a StandCloudConnector from config and token policy.

    Common connector factory used by both the pytest plugin and the HardPy server.
    Reuses the cached access token from the token manager if present;
    otherwise saves the config's API key to the token manager and uses it.

    Args:
        sc_config (StandCloudConfig): StandCloud connection configuration.

    Returns:
        Configured StandCloudConnector instance.
    """
    return StandCloudConnector(
        addr=sc_config.address,
        api_key=sc_config.api_key,
        verify_ssl=sc_config.verify_ssl,
        timeout_sec=sc_config.resp_timeout_sec,
    )
