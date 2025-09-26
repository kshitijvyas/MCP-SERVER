from starlette.requests import Request, Request as StarletteRequest
from starlette.responses import JSONResponse, PlainTextResponse, RedirectResponse
from mcpserver.Authentication import (
    build_metadata_json,
    METADATA_PATH_SINGULAR_MCP
)
from mcpserver.Caregiver.caregiverTools import mcp
import httpx
import logging
import os



@mcp.custom_route(path=METADATA_PATH_SINGULAR_MCP, methods=["GET", "OPTIONS"])
def oauth_metadata_singular(request: StarletteRequest) -> JSONResponse:
    return JSONResponse(build_metadata_json())


#  These use by the Github Copilot to connect to the mcp server
# When need to locally test with the copilot then we can use these routes

# Define OIDC_ISSUER or import from your config
# Replace with actual value or import if available

OIDC_ISSUER = os.getenv("OIDC_ISSUER")  

logger = logging.getLogger("mcp.token")
logging.basicConfig(level=logging.DEBUG)  # or INFO

HARD_CODED_PAR_TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJVSUQiOiI0NGVkN2JkNi05MWViLWUyMTEtYmFhYy0wMDE1NWQwYTE5MTQiLCJBSUQiOiIyMjkiLCJMU0lEIjoiZmY1Y2ExNTktZGVjZC00YWY4LTliZWItZjdjYWQ3MjY0NmNiIiwibmJmIjoxNzU4MDg3NjI4LCJleHAiOjE3NTgxMTY0MjgsImlhdCI6MTc1ODA4NzYyOH0.V0tOH_NzO9xpbOW8BtpPU3IX6SjdAD-d1-8Phud0q-Q"  # <-- replace with real value

@mcp.custom_route(path="/authorize", methods=["GET", "OPTIONS"])
async def authorize_proxy(request: StarletteRequest):
    if request.method == "OPTIONS":
        return PlainTextResponse("", status_code=200, headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,OPTIONS",
            "Access-Control-Allow-Headers": "authorization,content-type"
        })

    issuer = (OIDC_ISSUER).rstrip("/")
    par_endpoint = f"{issuer}/connect/par"
    auth_endpoint = f"{issuer}/connect/authorize"

    # incoming query params from GitHub Copilot request
    params = dict(request.query_params)
    logger.debug("Incoming /authorize query params: %s", params)

    # add JwtToken param (needed by your PAR server)
    params["JwtToken"] = f"Bearer {HARD_CODED_PAR_TOKEN}"
    params["isAlreadyLoggedIn"] = "true"

    #headers = {"Authorization": f"Bearer {HARD_CODED_PAR_TOKEN}"}

    # Step 1 → Call PAR endpoint
    async with httpx.AsyncClient(verify=False) as client:
        resp = await client.post(par_endpoint, data=params)
        logger.debug("PAR request body sent: %s", params)
        logger.debug("PAR response status: %s", resp.status_code)
        logger.debug("PAR response text: %s", resp.text)

        if resp.status_code not in (200, 201):
            return JSONResponse(
                {"error": "par_request_failed", "details": resp.text},
                status_code=resp.status_code
            )

        resp_json = resp.json()

    request_uri = resp_json.get("request_uri")
    if not request_uri:
        return JSONResponse(
            {"error": "invalid_par_response", "details": resp_json},
            status_code=500
        )

    # Step 2 → Redirect client to proper /connect/authorize
    redirect_url = f"{auth_endpoint}?client_id={params.get('client_id')}&request_uri={request_uri}"
    logger.debug("Redirecting to final authorize URL: %s", redirect_url)

    return RedirectResponse(redirect_url, status_code=302)

@mcp.custom_route(path="/token", methods=["POST", "OPTIONS"])
async def token_proxy(request: Request):
    if request.method == "OPTIONS":
        return JSONResponse({}, status_code=200, headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "POST,OPTIONS",
            "Access-Control-Allow-Headers": "authorization,content-type"
        })

    # log headers
    logger.debug("Incoming headers: %s", dict(request.headers))

    # log body
    form = await request.form()
    data = dict(form)
    logger.debug("Incoming form-data: %s", data)

    issuer = (OIDC_ISSUER).rstrip("/")
    token_endpoint = f"{issuer}/connect/token"
    logger.debug("Forwarding request to: %s", token_endpoint)

    async with httpx.AsyncClient(verify=False) as client:
        resp = await client.post(token_endpoint, data=data)
        logger.debug("Response status: %s", resp.status_code)

        try:
            resp_json = resp.json()
        except Exception:
            logger.error("Failed to parse token response: %s", resp.text)
            return JSONResponse({"error": "invalid_response"}, status_code=500)

        # Log full response (optional)
        logger.debug("Response JSON: %s", resp_json)

        # Specifically log access_token (if present)
        access_token = resp_json.get("access_token")
        if access_token:
            logger.info("Received full access token: %s", access_token)
        else:
            logger.warning("No access_token found in response")

        return JSONResponse(resp_json, status_code=resp.status_code)