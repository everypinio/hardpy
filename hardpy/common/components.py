from hardpy.common.config import StandCloudConfig
from hardpy.common.stand_cloud.connector import StandCloudConnector
from hardpy.common.stand_cloud.token_manager import TokenManagerRam


def build_sc_connector(
    sc_config: StandCloudConfig,
    # TODO (zartavr@gmail.com): Replace with interface
    token_manager: TokenManagerRam,
) -> StandCloudConnector:
    """Build a StandCloudConnector from config and token policy.

    Common connector factory used by both the pytest plugin and the HardPy server.
    Reuses the cached access token from the token manager if present;
    otherwise saves the config's API key to the token manager and uses it.

    Args:
        sc_config (StandCloudConfig): StandCloud connection configuration.
        token_manager (TokenManager): token manager for caching the access token.

    Returns:
        Configured StandCloudConnector instance.
    """
    token = None
    if token_manager.read_access_token():
        token = token_manager.api_key
    else:
        token = sc_config.api_key
        token_manager.save_token(token)

    return StandCloudConnector(
        addr=sc_config.address,
        api_key=token,
        verify_ssl=sc_config.verify_ssl,
        timeout_sec=sc_config.resp_timeout_sec,
    )
