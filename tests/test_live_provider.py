"""Opt-in Google Cloud Secret Manager checks using a dedicated test secret."""

from __future__ import annotations

import os

import pytest
from orbit_secrets import SecretReference

from orbit_secrets_gcp import GCPSecretsConfig, GCPSecretsProvider

_ENABLED = os.environ.get("ORBIT_SECRETS_RUN_LIVE_TESTS") == "1"
_SECRET_NAME = os.environ.get("ORBIT_GCP_SECRETS_TEST_SECRET_NAME")
_VERSION = os.environ.get("ORBIT_GCP_SECRETS_TEST_VERSION")


@pytest.mark.skipif(
    not _ENABLED or not _SECRET_NAME,
    reason="requires explicit opt-in and a dedicated GCP Secret Manager test secret",
)
async def test_live_secret_manager_resolve_and_refresh() -> None:
    """Read the configured secret twice through the real GAPIC client without exposing bytes."""
    provider = GCPSecretsProvider(GCPSecretsConfig())
    reference = SecretReference(name=_SECRET_NAME or "", version=_VERSION)
    try:
        first = await provider.resolve(reference)
        second = await provider.refresh(reference)
        assert first.version
        assert second.version
        if _VERSION is not None:
            assert first.version == _VERSION
            assert second.version == _VERSION
    finally:
        await provider.aclose()
