from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from typing import Optional
from dotenv import load_dotenv
import os
from functools import lru_cache
import logging

load_dotenv()

logger = logging.getLogger(__name__)

@lru_cache()
def get_secret_from_vault(vault_url: str, secret_name: str) -> str:
    """Fetch a secret from Azure Key Vault. Fail if not available."""
    try:
        from azure.identity import DefaultAzureCredential
        from azure.keyvault.secrets import SecretClient

        credential = DefaultAzureCredential()
        client = SecretClient(vault_url=vault_url, credential=credential)

        secret = client.get_secret(secret_name)

        if not secret.value:
            raise ValueError(f"Secret '{secret_name}' is empty")

        return secret.value

    except Exception as e:
        logger.error(f"CRITICAL: Failed to fetch secret '{secret_name}' from Key Vault: {e}")
        raise RuntimeError(
            f"Key Vault error: Unable to retrieve '{secret_name}'. Check identity, access policies, and vault URL."
        ) from e


class Settings(BaseSettings):
    PROJECT_NAME: str = "Conecta Endpoint"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "LOCAL"

    AZURE_KEYVAULT_URL: Optional[str] = None

    POSTGRES_CONNECTION_STRING: Optional[str] = None

    AZURE_OPENAI_ENDPOINT: Optional[str] = None
    AZURE_OPENAI_API_KEY: Optional[str] = None
    AZURE_OPENAI_DEPLOYMENT_NAME: Optional[str] = None
    AZURE_OPENAI_API_VERSION: str = "2024-12-01-preview"

    model_config = ConfigDict(
        case_sensitive=True,
        env_file=".env",
        extra="ignore",
    )

    def __init__(self, **values):
        super().__init__(**values)

        if self.ENVIRONMENT.upper() == "DEV":
            if not self.AZURE_KEYVAULT_URL:
                raise ValueError("AZURE_KEYVAULT_URL must be set in DEV environment")

            logger.info(f"Loading secrets from Key Vault: {self.AZURE_KEYVAULT_URL}")

            self.POSTGRES_CONNECTION_STRING = get_secret_from_vault(
                self.AZURE_KEYVAULT_URL,
                "POSTGRES-CONNECTION-STRING"
            )

            self.AZURE_OPENAI_DEPLOYMENT_NAME = get_secret_from_vault(
                self.AZURE_KEYVAULT_URL,
                "AZURE-OPENAI-DEPLOYMENT-NAME-NANO"
            )

            self.AZURE_OPENAI_API_KEY = get_secret_from_vault(
                self.AZURE_KEYVAULT_URL,
                "AZURE-OPENAI-KEY-NANO"
            )

            self.AZURE_OPENAI_ENDPOINT = get_secret_from_vault(
                self.AZURE_KEYVAULT_URL,
                "AZURE-OPENAI-ENDPOINT-NANO"
            )

        missing = []

        if not self.AZURE_OPENAI_ENDPOINT:
            missing.append("AZURE_OPENAI_ENDPOINT")

        if not self.AZURE_OPENAI_API_KEY:
            missing.append("AZURE_OPENAI_API_KEY")

        if not self.AZURE_OPENAI_DEPLOYMENT_NAME:
            missing.append("AZURE_OPENAI_DEPLOYMENT_NAME")

        if missing:
            raise ValueError(f"Missing required configuration: {', '.join(missing)}")

settings = Settings()