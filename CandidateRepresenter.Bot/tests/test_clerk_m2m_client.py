"""Tests for Clerk M2M token client."""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from datetime import datetime, timedelta

from src.clients.clerk_m2m_client import ClerkM2MClient, M2MToken


@pytest.fixture
def mock_token_response():
    """Mock M2M token response from Clerk API."""
    return {
        "id": "mt_test123",
        "subject": "mch_bot123",
        "scopes": ["mch_api456"],
        "claims": None,
        "revoked": False,
        "revocationReason": None,
        "expired": False,
        "expiration": int((datetime.utcnow() + timedelta(hours=1)).timestamp() * 1000),
        "createdAt": int(datetime.utcnow().timestamp() * 1000),
        "updatedAt": int(datetime.utcnow().timestamp() * 1000),
        "token": "mt_test_token_secret",
    }


@pytest.mark.asyncio
async def test_clerk_m2m_client_initialization():
    """Test ClerkM2MClient initializes with proper configuration."""
    client = ClerkM2MClient(
        machine_secret_key="ak_test_secret",
        api_base_url="https://api.clerk.com/v1",
    )

    assert client.machine_secret_key == "ak_test_secret"
    assert client.api_base_url == "https://api.clerk.com/v1"
    assert client.token_lifetime_seconds == 3600


@pytest.mark.asyncio
async def test_clerk_m2m_client_requires_secret_key():
    """Test ClerkM2MClient raises error without secret key."""
    # Mock settings to return None for the secret key
    with patch("src.clients.clerk_m2m_client.settings") as mock_settings:
        mock_settings.clerk_machine_secret_key = None
        mock_settings.clerk_api_base_url = "https://api.clerk.com/v1"

        with pytest.raises(ValueError, match="CLERK_MACHINE_SECRET_KEY"):
            ClerkM2MClient(machine_secret_key=None)


@pytest.mark.asyncio
async def test_get_token_creates_new_token(mock_token_response):
    """Test get_token creates a new token when none is cached."""
    with patch("httpx.AsyncClient") as mock_client_class:
        # Setup mock
        mock_client = AsyncMock()
        mock_client_class.return_value.__aenter__.return_value = mock_client

        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = mock_token_response

        mock_client.post.return_value = mock_response

        # Test
        client = ClerkM2MClient(
            machine_secret_key="ak_test_secret",
            api_base_url="https://api.clerk.com/v1",
        )

        token = await client.get_token()

        assert token == "mt_test_token_secret"
        assert client._cached_token is not None
        assert client._cached_token.token == "mt_test_token_secret"

        # Verify API was called correctly
        mock_client.post.assert_called_once()
        call_args = mock_client.post.call_args
        assert "m2m_tokens/create" in call_args[0][0]

        # Verify headers include auth
        headers = call_args[1]["headers"]
        assert "Authorization" in headers
        assert headers["Authorization"] == "Bearer ak_test_secret"


@pytest.mark.asyncio
async def test_get_token_uses_cached_token(mock_token_response):
    """Test get_token returns cached token when valid."""
    with patch("httpx.AsyncClient") as mock_client_class:
        # Setup mock for initial token creation
        mock_client = AsyncMock()
        mock_client_class.return_value.__aenter__.return_value = mock_client

        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = mock_token_response

        mock_client.post.return_value = mock_response

        # Test
        client = ClerkM2MClient(
            machine_secret_key="ak_test_secret",
            api_base_url="https://api.clerk.com/v1",
        )

        # First call creates token
        token1 = await client.get_token()
        assert token1 == "mt_test_token_secret"
        assert client._cached_token is not None
        assert client._token_expiry is not None

        # Manually ensure expiry is well in the future to avoid race conditions
        client._token_expiry = datetime.utcnow() + timedelta(hours=1)

        # Second call should use cache
        token2 = await client.get_token()
        assert token2 == "mt_test_token_secret"

        # API should only be called once
        assert mock_client.post.call_count == 1


@pytest.mark.asyncio
async def test_get_token_refreshes_expired_token(mock_token_response):
    """Test get_token creates new token when cache is expired."""
    with patch("httpx.AsyncClient") as mock_client_class:
        # Setup mock
        mock_client = AsyncMock()
        mock_client_class.return_value.__aenter__.return_value = mock_client

        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = mock_token_response

        mock_client.post.return_value = mock_response

        # Test
        client = ClerkM2MClient(
            machine_secret_key="ak_test_secret",
            api_base_url="https://api.clerk.com/v1",
        )

        # First call
        token1 = await client.get_token()
        assert token1 == "mt_test_token_secret"

        # Manually expire the cached token
        client._token_expiry = datetime.utcnow() - timedelta(minutes=1)

        # Second call should create new token
        token2 = await client.get_token()
        assert token2 == "mt_test_token_secret"

        # API should be called twice
        assert mock_client.post.call_count == 2


@pytest.mark.asyncio
async def test_get_token_force_refresh(mock_token_response):
    """Test get_token force_refresh parameter."""
    with patch("httpx.AsyncClient") as mock_client_class:
        # Setup mock
        mock_client = AsyncMock()
        mock_client_class.return_value.__aenter__.return_value = mock_client

        mock_response = MagicMock()
        mock_response.raise_for_status = MagicMock()
        mock_response.json.return_value = mock_token_response

        mock_client.post.return_value = mock_response

        # Test
        client = ClerkM2MClient(
            machine_secret_key="ak_test_secret",
            api_base_url="https://api.clerk.com/v1",
        )

        # First call
        token1 = await client.get_token()

        # Force refresh
        token2 = await client.get_token(force_refresh=True)

        # API should be called twice
        assert mock_client.post.call_count == 2


@pytest.mark.asyncio
async def test_invalidate_cache():
    """Test invalidate_cache clears cached token."""
    client = ClerkM2MClient(
        machine_secret_key="ak_test_secret",
        api_base_url="https://api.clerk.com/v1",
    )

    # Manually set cache
    client._cached_token = MagicMock()
    client._token_expiry = datetime.utcnow() + timedelta(hours=1)

    # Invalidate
    client.invalidate_cache()

    # Verify cache cleared
    assert client._cached_token is None
    assert client._token_expiry is None
