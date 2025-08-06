"""Settings configuration for Braintrust TrueSkill."""

from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import (
    BaseSettings,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
    YamlConfigSettingsSource,
)


class BraintrustSettings(BaseSettings):
    """Braintrust configuration settings."""

    model_config = SettingsConfigDict(
        env_prefix="BRAINTRUST_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="forbid",
        env_parse_none_str="",
    )

    api_key: SecretStr = Field(
        default=SecretStr(""),
        description="Braintrust API key (preferably from .env file)",
        min_length=1,
    )

    experiments: list[str] = Field(
        default_factory=list,
        description="List of experiment names",
    )

    project_name: str = Field(
        default="",
        description="Braintrust project name",
    )

    input_key: str | None = Field(
        default="input",
        description="Key to use for the input if it is a dictionary",
    )

    output_key: str | None = Field(
        default="output",
        description="Key to use for the output if it is a dictionary",
    )

    @field_validator("api_key")
    @classmethod
    def validate_api_key(cls, v: SecretStr) -> SecretStr:
        """Validate that API key is provided and not empty."""
        if not v.get_secret_value().strip():
            raise ValueError("API key is required and cannot be empty")
        return v

    @classmethod
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        env_settings: PydanticBaseSettingsSource,
        dotenv_settings: PydanticBaseSettingsSource,
        file_secret_settings: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """
        Define the sources and their order for loading settings.

        Priority order (highest to lowest):
        1. Arguments passed to the Settings class initialiser
        2. Environment variables
        3. Variables loaded from dotenv file (.env)
        4. Variables loaded from YAML config file
        5. Variables loaded from secrets directory
        6. Default field values
        """
        return (
            init_settings,
            env_settings,
            dotenv_settings,
            YamlConfigSettingsSource(settings_cls, yaml_file=Path("config.yaml")),
            file_secret_settings,
        )


def get_settings(config_path: str = "config.yaml") -> BraintrustSettings:
    """Get a new settings instance with optional custom config path.

    Args:
        config_path: Path to the YAML config file. Defaults to "config.yaml".

    Raises:
        ValueError: If required settings (like API key) are not provided.
    """
    try:
        # Create a custom settings class with the specified config path
        class CustomBraintrustSettings(BraintrustSettings):
            @classmethod
            def settings_customise_sources(
                cls,
                settings_cls: type[BaseSettings],
                init_settings: PydanticBaseSettingsSource,
                env_settings: PydanticBaseSettingsSource,
                dotenv_settings: PydanticBaseSettingsSource,
                file_secret_settings: PydanticBaseSettingsSource,
            ) -> tuple[PydanticBaseSettingsSource, ...]:
                """
                Define the sources and their order for loading settings.

                Priority order (highest to lowest):
                1. Arguments passed to the Settings class initialiser
                2. Environment variables
                3. Variables loaded from dotenv file (.env)
                4. Variables loaded from custom YAML config file
                5. Variables loaded from secrets directory
                6. Default field values
                """
                return (
                    init_settings,
                    env_settings,
                    dotenv_settings,
                    YamlConfigSettingsSource(settings_cls, yaml_file=Path(config_path)),
                    file_secret_settings,
                )

        return CustomBraintrustSettings()
    except Exception as e:
        raise ValueError(f"Failed to load settings from {config_path}: {e}") from e
