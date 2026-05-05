from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from core.config import settings, get_secret_from_vault

def get_database_url():
    """Determine database URL based on environment."""
    if settings.ENVIRONMENT.upper() == "DEV" and settings.AZURE_KEYVAULT_URL:
        # Use Key Vault for DEV
        vault_url = settings.AZURE_KEYVAULT_URL
        return get_secret_from_vault(vault_url, "POSTGRES-CONNECTION-STRING")
    
    # Use environment variable for LOCAL or fallback
    url = settings.POSTGRES_CONNECTION_STRING
    if not url:
        raise ValueError("POSTGRES_CONNECTION_STRING not found in environment or settings.")
    return url

engine = create_async_engine(get_database_url(), echo=True)
AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)
Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
 