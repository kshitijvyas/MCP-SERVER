
from mcpserver.config import config
from mcpserver.Authentication import auth_settings, token_verifier
from mcpserver.__main__ import mcp

from fastmcp.server.dependencies import get_access_token, AccessToken
from starlette.requests import Request as StarletteRequest
from starlette.responses import JSONResponse, Response
import requests
import logging
import httpx


log = logging.getLogger("caregiver_tools")
logging.basicConfig(level=logging.INFO)



# -----------------------
# Example Tool
# -----------------------

@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two integers."""
    return a + b


@mcp.tool()
async def get_caregiver_data_api(page_number: int =1, page_size: int = 500, search_text: str = "", office_id: str = "") -> dict:
    """
    Retrieves caregiver profiles and comprehensive details from the SmartScheduler API.

    This tool returns paginated or filtered lists of caregivers including:
      • Personal info (caregiverId, firstName, lastName, gender, status)
      • HireDate and role
      • Demographics (address, city, state, zip, country, geo-coordinates)
      • Availability & unavailability slots (shifts, visits)
      • Attribute categories (skills, certifications)
      • Restriction categories (restrictions, holds)
      • Office configuration (break settings, GPS thresholds)

    Use keywords for LLM/tool selection:
      • caregivers
      • caregiver profiles
      • directory
      • personal details
      • demographics
      • availability
      • skills
      • certifications
      • restrictions
      • schedules

    Note: `search_text` filters only by caregiver firstName or lastName.

    Args:
        page_number (int, optional): Page number for pagination. Defaults to 1.
        page_size (int, optional): Records per page. Defaults to 500.
        search_text (str, optional): Matches only caregiver first or last name.
        office_id (str, optional): UUID of the office to filter caregivers.

    Returns:
        dict: API response containing:
          - totalRecords (int)
          - caregivers (list of caregiver objects)
          - error (string) if the call fails
    """

    try:
        access_token: AccessToken = get_access_token()
        token_string = access_token.token
        log.info(f"Using access token for caregiver API call: {token_string[:10]}...")
    except Exception as e:
        log.error(f"Failed to extract access token: {e}")
        return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

    base_url = config.base_url.rstrip("/") + "/"
    url = f"{base_url}api/v1/SmartScheduler/caregivers-details"
    headers = {
        "Authorization": f"Bearer {token_string}",
        "accept": "*/*"
    }
    
    # Build parameters dictionary, only include non-empty values
    params = {
        "pageNumber": page_number,
        "pageSize": page_size
    }
    
    # Add optional parameters only if they have values
    if search_text:
        params["searchText"] = search_text
    if office_id:
        params["officeId"] = office_id

    try:
        async with httpx.AsyncClient(verify=config.verify_ssl, timeout=config.request_timeout) as client:
            response = await client.get(url, params=params, headers=headers)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        return {
            "error": f"HTTP {e.response.status_code}",
            "url": url,
            "params": params,
            "response_body": e.response.text
        }
    except Exception as e:
        return {"error": str(e)}
    
@mcp.tool()
async def get_caregiver_service_rates_api(caregiver_ids: list[str] = None, office_id: str = "") -> dict:
    """
   Retrieves service rate and compensation details for caregivers from the SmartScheduler API.

    This tool fetches detailed pay and billing rate information, including:
      • pay rates (hourly, per visit, per day)
      • effective date ranges (start/end)
      • unit types (Hour, Visit, Day)
      • service types (e.g., 2 Hour Shift, Live-in Care)
      • billing rates and markups
      • compensation structures

    Use keywords for LLM/tool selection:
      • caregiver rates
      • serviceRates
      • pay rates
      • billing rates
      • compensation
      • salary
      • unit cost
      • rate schedule

    Endpoint: `/api/v1/SmartScheduler/caregiver-service-rates`

    Args:
        caregiver_ids (list[str], optional): List of caregiver UUIDs to retrieve rates for.
        office_id     (str, optional): UUID of the office to retrieve rates for all its caregivers.

    Notes:
      - At least one of `caregiver_ids` or `office_id` must be provided.
      - You can supply both to narrow the scope further.

    Returns:
        dict:
          success (bool): True if the API call succeeded.
          serviceRates (list): 
            - caregiverId (str)
            - rate (float)
            - unitType (str)
            - serviceType (str)
            - effectiveFrom (str, ISO date)
            - effectiveTo (str, ISO date)
          message (str, optional): Informational message.
          error (str, optional): Error details if the call fails.
    """
    
    # Validate that at least one parameter is provided
    if not caregiver_ids and not office_id:
        return {
            "error": "At least one parameter is required: either caregiver_ids or office_id must be provided.",
            "success": False
        }
    
    try:
        access_token: AccessToken = get_access_token()
        token_string = access_token.token
        log.info(f"Using access token for caregiver service rates API call: {token_string[:10]}...")
        if caregiver_ids:
            log.info(f"Caregiver IDs: {caregiver_ids}")
        if office_id:
            log.info(f"Office ID: {office_id}")
    except Exception as e:
        log.error(f"Failed to extract access token: {e}")
        return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

    base_url = config.base_url.rstrip("/") + "/"
    url = f"{base_url}api/v1/SmartScheduler/caregiver-service-rates"
    headers = {
        "Authorization": f"Bearer {token_string}",
        "accept": "*/*"
    }
    
    # Build parameters based on what's provided
    params = {}
    
    if caregiver_ids:
        # API expects comma-separated caregiverIds in query string
        params["caregiverIds"] = ",".join(caregiver_ids)
    
    if office_id:
        params["officeId"] = office_id

    try:
        async with httpx.AsyncClient(verify=config.verify_ssl, timeout=config.request_timeout) as client:
            response = await client.get(url, headers=headers, params=params)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        return {
            "error": f"HTTP {e.response.status_code}",
            "url": url,
            "params": params,
            "response_body": e.response.text
        }
    except Exception as e:
        return {"error": str(e)}

