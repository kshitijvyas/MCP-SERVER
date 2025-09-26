import os
from dotenv import load_dotenv
from pathlib import Path

class Config:
    def __init__(self):
        # Load .env from repo root or src
        here = Path(__file__).resolve()
        root_env = here.parents[2] / ".env"
        src_env = here.parents[1] / ".env"
        if root_env.exists():
            load_dotenv(root_env)
        elif src_env.exists():
            load_dotenv(src_env)

        # Downstream API
        self.base_url = os.getenv("BASE_URL", "").rstrip("/") + "/"
        self.verify_ssl = os.getenv("VERIFY_SSL", "true").lower() == "true"
        self.request_timeout = int(os.getenv("REQUEST_TIMEOUT", "100"))

        # OIDC / OAuth
        self.issuer = os.getenv("OIDC_ISSUER", "").rstrip("/") + "/"
        self.jwks_url = os.getenv("OIDC_JWKS_URL", "")


        # MCP server
        self.host = os.getenv("HOST")
        self.port = int(os.getenv("PORT"))

        # Metadata paths
        self.metadata_path_singular_mcp = os.getenv("METADATA_PATH_SINGULAR_MCP", "/mcp/.well-known/oauth-protected-resource")

        if not self.base_url:
            raise ValueError("BASE_URL missing")
        if not self.metadata_path_singular_mcp:
            raise ValueError("METADATA_PATH_SINGULAR_MCP missing")
        if not self.host:
            raise ValueError("HOST missing")
        if not self.port:
            raise ValueError("PORT missing")
        if not self.issuer:
            raise ValueError("OIDC_ISSUER missing")
        if not self.jwks_url:
            raise ValueError("OIDC_JWKS_URL missing")
        
config = Config()
