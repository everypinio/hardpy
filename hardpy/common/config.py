# Copyright (c) 2024 Everypin
# GNU General Public License v3.0 (see LICENSE or https://www.gnu.org/licenses/gpl-3.0.txt)
from __future__ import annotations

from enum import Enum
from logging import getLogger
from os import getenv
from pathlib import Path

import tomli
import tomli_w
from dotenv import dotenv_values, load_dotenv
from pydantic import (
    AliasChoices,
    BaseModel,
    ConfigDict,
    Field,
    SecretStr,
)
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    TomlConfigSettingsSource,
)

from hardpy.common.singleton import SingletonMeta

logger = getLogger(__name__)


class StorageType(str, Enum):
    """Storage backend types for HardPy data persistence.

    Attributes:
        JSON: JSON file-based storage on local filesystem
        COUCHDB: CouchDB database storage
    """

    JSON = "json"
    COUCHDB = "couchdb"


class DatabaseConfig(BaseModel):
    """Database configuration."""

    model_config = ConfigDict(extra="forbid", frozen=False)

    storage_type: StorageType = StorageType.COUCHDB
    user: str = "dev"
    password: str = "dev"
    host: str = "localhost"
    port: int = 5984
    # This field is relevant only when storage_type is "json"
    storage_path: str = Field(exclude=True, default=".hardpy")

    @property
    def url(self) -> str:
        """Build url string from provided config."""
        credentials = f"{self.user}:{self.password}"
        uri = f"{self.host}:{self.port!s}"
        return f"http://{credentials}@{uri}/"


class ReportsStorageMenuConfig(BaseModel):
    """Reports storage menu configuration."""

    model_config = ConfigDict(extra="forbid")

    show_standcloud: bool = True
    check_standcloud: bool = True


class FrontendConfig(BaseModel):
    """Frontend configuration."""

    model_config = ConfigDict(extra="forbid")

    host: str = "localhost"
    port: int = 8000
    language: str = "en"
    full_size_button: bool = False
    sound_on: bool = False
    manual_collect: bool = False
    measurement_display: bool = True
    test_history: bool = False
    auto_scroll: bool = False
    modal_result: ModalResultConfig = Field(default_factory=lambda: ModalResultConfig())
    reports_storage_menu: ReportsStorageMenuConfig = Field(
        default_factory=lambda: ReportsStorageMenuConfig(),
    )
    debug: bool = False


class ModalResultConfig(BaseModel):
    """Modal result configuration."""

    model_config = ConfigDict(extra="forbid")

    enable: bool = False
    auto_dismiss_pass: bool = True
    auto_dismiss_timeout: int = 5


class StandCloudConfig(BaseModel):
    """StandCloud configuration."""

    model_config = ConfigDict(extra="forbid")

    address: str = "standcloud.everypin.io"
    connection_only: bool = False
    autosync: bool = False
    autosync_timeout: int = 30  # 30 minutes
    api_key: SecretStr = SecretStr("")


class TestConfig(BaseModel):
    """Test configuration entry."""

    model_config = ConfigDict(extra="allow")

    name: str
    description: str = ""
    file: str | None = None


class TestConfigs(BaseModel):
    """Test configurations container."""

    model_config = ConfigDict(extra="allow")

    available: list[str] = []


class HardpyConfig(BaseSettings, extra="allow"):
    """HardPy configuration."""

    config_file: Path | None = Field(default=None, exclude=True)

    title: str = "HardPy config"
    tests_name: str = ""
    database: DatabaseConfig = Field(default_factory=DatabaseConfig)
    frontend: FrontendConfig = Field(default_factory=FrontendConfig)
    stand_cloud: StandCloudConfig = Field(
        default_factory=StandCloudConfig,
        validation_alias=AliasChoices("SC", "stand_cloud"),
    )
    current_test_config: str = ""
    test_configs: list[TestConfig] = []

    @property
    def doc_id(self) -> str:
        """Update database document name."""
        return f"{self.frontend.host}_{self.frontend.port}"

    @property
    def api_url(self) -> str:
        """Build API URL."""
        return f"http://{self.frontend.host}:{self.frontend.port}/api"

    model_config = SettingsConfigDict(
        extra="allow",
        env_file=".env",
        env_prefix="HARDPY_",
        env_prefix_target="all",
        env_nested_delimiter="_",
        env_nested_max_split=1,
        frozen=False,
    )

    @classmethod
    def settings_customise_sources(  # noqa: D102
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        config_file =  init_settings.init_kwargs.get("config_file")

        if config_file is None:
            return(init_settings,)

        toml_settings = TomlConfigSettingsSource(
            settings_cls,
            toml_file=Path(config_file),
        )

        return (
            init_settings,
            env_settings,
            dotenv_settings,
            toml_settings,
            file_secret_settings,
        )


class ConfigManager(metaclass=SingletonMeta):
    """HardPy configuration manager."""

    def __init__(self) -> None:
        self._config: HardpyConfig | None = None
        self._tests_path = Path.cwd()

    @property
    def config(self) -> HardpyConfig:
        """Get HardPy configuration.

        Returns:
            HardpyConfig: HardPy configuration
        """
        return self._config

    @property
    def tests_path(self) -> Path:
        """Get tests path.

        Returns:
            Path: HardPy tests path
        """
        return self._tests_path

    def init_config(  # noqa: PLR0913
        self,
        tests_name: str,
        database_user: str,
        database_password: str,
        database_host: str,
        database_port: int,
        frontend_host: str,
        frontend_port: int,
        frontend_language: str,
        sc_address: str,
        sc_connection_only: bool,
        sc_autosync: bool,
        sc_api_key: str,
        storage_type: str,
    ) -> None:
        """Initialize the HardPy configuration.

        Only call once to create a configuration.

        Args:
            tests_name (str): Tests suite name.
            database_user (str): Database user name.
            database_password (str): Database password.
            database_host (str): Database host.
            database_port (int): Database port.
            frontend_host (str): Operator panel host.
            frontend_port (int): Operator panel port.
            frontend_language (str): Operator panel language.
            sc_address (str): StandCloud address.
            sc_connection_only (bool): StandCloud check availability.
            sc_autosync (bool): StandCloud auto syncronization.
            sc_api_key (str): StandCloud API key.
            storage_type (str): Database storage type.
        """
        self._config = HardpyConfig(
            config_file=None,
            tests_name=tests_name,
            database=DatabaseConfig(
                user=database_user,
                password=database_password,
                host=database_host,
                port=database_port,
                storage_type=StorageType(storage_type),
            ),
            frontend=FrontendConfig(
                host=frontend_host,
                port=frontend_port,
                language=frontend_language,
            ),
            stand_cloud=StandCloudConfig(
                address=sc_address,
                connection_only=sc_connection_only,
                autosync=sc_autosync,
                api_key=sc_api_key,
            ),
        )

    def create_config(self, parent_dir: Path) -> None:
        """Create HardPy configuration.

        Args:
            parent_dir (Path): Configuration file parent directory.
        """
        # test_config is filled in by the user as an array
        config_str = tomli_w.dumps(
            self._config.model_dump(
                exclude={"test_configs": True, "stand_cloud": {"api_key": True}},
            ),
        )
        with Path.open(parent_dir / "hardpy.toml", "w") as file:
            file.write(config_str)

    def read_config(self, toml_path: Path) -> HardpyConfig | None:
        """Read HardPy configuration.

        Args:
            toml_path (Path): hardpy.toml file path.

        Returns:
            HardpyConfig | None: HardPy configuration
        """
        self._tests_path = toml_path
        toml_file = toml_path / "hardpy.toml"
        if not toml_file.exists():
            error_msg = f"{toml_file} does not exists."
            raise FileExistsError(error_msg)
            # TODO (xorialexandrov): Add a log that cannot cause tests to fail
            return None
        self._config = HardpyConfig(config_file=toml_file)
        return self._config

    def warn_dotenv_overrides(self, env_paths: list[Path]) -> None:
        """Warn about .env settings that will override hardpy.toml.

        Args:
            env_paths (list[Path]): Paths to .env files to check.
        """
        for env_path in dict.fromkeys(env_paths):
            if not env_path.is_file():
                continue
            values = dotenv_values(env_path)
            overrides = [
                f"{key}={value}"
                for key, value in values.items()
                if key
                and key.startswith("HARDPY_")
                and key != "HARDPY_SC_API_KEY"
            ]
            if not overrides:
                continue
            msg = "\n".join(
                [
                    f"Settings in {env_path} will override hardpy.toml:",
                    *[f"  {override}" for override in overrides],
                    "Remove or update them if init values should take effect.",
                ],
            )
            logger.warning(msg)


    def set_current_test_config(self, config_name: str) -> None:
        """Set current test configuration.

        Args:
            config_name (str): Test configuration name
        """
        if self._config.test_configs == []:
            logger.warning("No test configurations available.")
            return

        available_configs = [config.name for config in self._config.test_configs]
        if config_name in available_configs:
            self._config.current_test_config = config_name
        else:
            msg = (
                f"Test configuration {config_name} not ",
                "found among available configurations.",
            )
            logger.warning(msg)
