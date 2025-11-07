"""Clerk M2M token management client."""

import logging
from datetime import datetime, timedelta
from typing import Optional

import httpx
from pydantic import BaseModel, Field

from ..config import settings

logger = logging.getLogger(__name__)


class M2MToken(BaseModel):
    """M2M token response from Clerk API."""

    id: str
    subject: str
    scopes: list[str]
    claims: dict | None = None
    revoked: bool
    revocation_reason: str | None = Field(None, alias="revocationReason")
    expired: bool
    expiration: int | None = None  # Unix timestamp in milliseconds
    created_at: int = Field(alias="createdAt")
    updated_at: int = Field(alias="updatedAt")
    token: str

    class Config:
        populate_by_name = True


class ClerkM2MClient:
    """Client for managing Clerk M2M authentication tokens."""

    def __init__(
        self,
        machine_secret_key: str | None = None,
        api_base_url: str | None = None,
        token_lifetime_seconds: int = 3600,  # 1 hour default
    ):
        """Initialize Clerk M2M client.

        Args:
            machine_secret_key: Clerk machine secret key (defaults to settings)
            api_base_url: Clerk API base URL (defaults to settings)
            token_lifetime_seconds: How long tokens should be valid (default: 3600 = 1 hour)
        """
        # Validate secret key before falling back to settings
        if machine_secret_key is None:
            machine_secret_key = settings.clerk_machine_secret_key

        if not machine_secret_key:
            raise ValueError(
                "CLERK_MACHINE_SECRET_KEY must be set in environment or passed as parameter"
            )

        self.machine_secret_key = machine_secret_key
        self.api_base_url = (api_base_url or settings.clerk_api_base_url).rstrip("/")
        self.token_lifetime_seconds = token_lifetime_seconds

        self._cached_token: Optional[M2MToken] = None
        self._token_expiry: Optional[datetime] = None

    async def get_token(self, force_refresh: bool = False) -> str:
        """Get a valid M2M token, creating or refreshing as needed.

        Args:
            force_refresh: If True, force creation of a new token even if cached token is valid

        Returns:
            M2M token string

        Raises:
            httpx.HTTPStatusError: If token creation fails
        """
        now = datetime.utcnow()

        # Check if we have a valid cached token
        if (
            not force_refresh
            and self._cached_token
            and self._token_expiry
            and now < self._token_expiry
        ):
            logger.debug(
                "Using cached M2M token (expires in %s)", self._token_expiry - now
            )
            return self._cached_token.token

        # Create new token
        logger.info(
            "Creating new M2M token (lifetime: %ds)", self.token_lifetime_seconds
        )
        token_response = await self._create_token()

        # Cache the token with 5-minute buffer before actual expiration
        self._cached_token = token_response
        if token_response.expiration:
            # Convert milliseconds to seconds
            expiration_dt = datetime.utcfromtimestamp(token_response.expiration / 1000)
            # Subtract 5 minutes for safety buffer
            self._token_expiry = expiration_dt - timedelta(minutes=5)
        else:
            # If no expiration, use configured lifetime with buffer
            self._token_expiry = now + timedelta(
                seconds=self.token_lifetime_seconds - 300
            )

        logger.info(
            "M2M token created successfully (expires at %s, will refresh at %s)",
            (
                datetime.utcfromtimestamp(token_response.expiration / 1000)
                if token_response.expiration
                else "never"
            ),
            self._token_expiry,
        )

        return token_response.token

    async def _create_token(self) -> M2MToken:
        """Create a new M2M token via Clerk API.

        Returns:
            M2MToken object

        Raises:
            httpx.HTTPStatusError: If token creation fails
        """
        url = f"{self.api_base_url}/m2m_tokens/create"

        headers = {
            "Authorization": f"Bearer {self.machine_secret_key}",
            "Content-Type": "application/json",
        }

        payload = {"secondsUntilExpiration": self.token_lifetime_seconds}

        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(url, json=payload, headers=headers)
                response.raise_for_status()

                data = response.json()
                token = M2MToken.model_validate(data)

                logger.debug(
                    "M2M token created: ID=%s, Subject=%s, Scopes=%s",
                    token.id,
                    token.subject,
                    token.scopes,
                )

                return token

            except httpx.HTTPStatusError as e:
                logger.error(
                    "Failed to create M2M token. Status: %s, Response: %s",
                    e.response.status_code,
                    e.response.text,
                )
                raise
            except Exception as e:
                logger.error("Unexpected error creating M2M token: %s", e)
                raise

    def invalidate_cache(self):
        """Invalidate cached token, forcing a refresh on next get_token() call."""
        logger.debug("Invalidating cached M2M token")
        self._cached_token = None
        self._token_expiry = None
