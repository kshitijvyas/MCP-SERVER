
from mcpserver import config
from mcpserver.Authentication import auth_settings, token_verifier
from mcp.server.fastmcp import FastMCP


# Create the FastMCP instance here
mcp = FastMCP(
    "Caresmartz360 MCP Server",
    auth=auth_settings,
    token_verifier=token_verifier,
    host=config.host, port=config.port
)

import mcpserver.Scheduler.schedulerTools
import mcpserver.Caregiver.caregiverTools
import mcpserver.Agency.agencyTools
import mcpserver.Agency.officeTools
import mcpserver.Authentication.routes  # registers /auth routes on the same FastMCP


def main():
    # Runs the HTTP server on 127.0.0.1:8000 by default; set HOST/PORT with env if needed
    mcp.run(transport="streamable-http")

if __name__ == "__main__":
    main()
	