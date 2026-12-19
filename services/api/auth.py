"""Verify Cognito ID tokens (RS256, checked against the user pool's published keys)."""

import jwt

from ippt.common.exceptions import AuthError
from ippt.common.settings import Settings


class Verifier:
    def __init__(self, settings: Settings, jwks_client=None):
        self.issuer = (
            f"https://cognito-idp.{settings.cognito_region}.amazonaws.com/{settings.cognito_user_pool_id}"
        )
        self.client_id = settings.cognito_client_id
        self.jwks = jwks_client or jwt.PyJWKClient(f"{self.issuer}/.well-known/jwks.json")

    def verify(self, token: str) -> dict:
        """Claims of a valid ID token for this app client; AuthError otherwise."""
        try:
            key = self.jwks.get_signing_key_from_jwt(token).key
            claims = jwt.decode(
                token,
                key,
                algorithms=["RS256"],
                audience=self.client_id,
                issuer=self.issuer,
                options={"require": ["exp", "iss", "aud", "sub"]},
            )
        except jwt.PyJWTError as e:
            raise AuthError(f"invalid token: {e}") from e
        if claims.get("token_use") != "id":
            raise AuthError("expected an ID token")
        return claims
