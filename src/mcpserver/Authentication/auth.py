from starlette.responses import JSONResponse, Response
from starlette.requests import Request as StarletteRequest
import os
from fastmcp.server.auth.providers.jwt import JWTVerifier
import jwt

# Import the JWTVerifier implementation from FastMCP
import logging

log = logging.getLogger("mcp_auth")
logging.basicConfig(level=logging.INFO)

OIDC_ISSUER = os.getenv("OIDC_ISSUER")
OIDC_AUDIENCE = os.getenv("OIDC_AUDIENCE")
OIDC_JWKS_URL = os.getenv("OIDC_JWKS_URL")
RESOURCE_URL = os.getenv("RESOURCE_URL")

METADATA_PATH_SINGULAR_MCP = os.getenv("METADATA_PATH_SINGULAR_MCP")

# Auth settings

auth_settings = {
    "issuer_url": OIDC_ISSUER,
    "resource_server_url": RESOURCE_URL,
    "audience": OIDC_AUDIENCE,
    "algorithm": "RS256",
    "jwks_uri": OIDC_JWKS_URL,
}

class DebugJWTVerifier(JWTVerifier):
    def load_access_token(self, token: str):
        try:
            return super().load_access_token(token)
        except Exception as e:
            log.exception("JWT verification failed: %s", e)
            try:
                decoded = jwt.decode(token, options={"verify_signature": False})
                log.error("Decoded payload (no sig check): %s", decoded)
            except Exception as inner_e:
                log.error("Failed to decode JWT without signature: %s", inner_e)
            return None

# Instantiate the verifier used by FastMCP
token_verifier = DebugJWTVerifier(
    jwks_uri=OIDC_JWKS_URL,
    audience=OIDC_AUDIENCE,
    issuer=OIDC_ISSUER,
    algorithm="RS256",
)

# def build_metadata_json():
#     return {
#          "resource": RESOURCE_URL,  # e.g. http://127.0.0.1:8000/mcp
#         "authorization_servers": [
#             {
#                 "issuer": OIDC_ISSUER.rstrip("/"),  # http://localhost:5002
#                 "authorization_endpoint": f"{OIDC_ISSUER.rstrip('/')}/connect/authorize",
#                 "token_endpoint": f"{OIDC_ISSUER.rstrip('/')}/connect/token",
#                 "scopes_supported": ["read", "write"],
#                 "response_types_supported": ["code"],
#                 "code_challenge_methods_supported": ["S256"]
#             }
#         ],
#         "bearer_methods_supported": ["header"]
#     }

def build_metadata_json():
    resource = RESOURCE_URL.rstrip("/")
    issuer = OIDC_ISSUER.rstrip("/")
    return {
        "resource": resource,  # "http://127.0.0.1:8000/mcp"
        "authorization_servers": [
            {
                "issuer": issuer,  # "http://localhost:5002"
                "authorization_endpoint": f"{issuer}/connect/authorize",
                "token_endpoint": f"{issuer}/connect/token",
                "scopes_supported": ["read", "write"],
                "response_types_supported": ["code"],
                "code_challenge_methods_supported": ["S256"]
            }
        ],
        "bearer_methods_supported": ["header"]
    }



