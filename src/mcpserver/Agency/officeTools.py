from mcpserver.config import config
from mcpserver.Authentication import auth_settings, token_verifier
import logging
import httpx
from fastmcp.server.dependencies import get_access_token, AccessToken

log = logging.getLogger("office_tools")
logging.basicConfig(level=logging.INFO)

# Import FastMCP instance from main server setup
from mcpserver.__main__ import mcp

@mcp.tool()
async def get_office_alert_types_api(office_id: str) -> dict:
	"""
	Fetches alert types for a given office from the SmartScheduler API.
	This tool calls the endpoint `/api/v1/SmartScheduler/office-alert-types?officeId=...` to retrieve alert types for the specified office, including alert, noAlert, and prohibit flags for each type.

	Args:
		office_id (str): The unique identifier of the office to fetch alert types for.

	Returns:
		dict: Contains a list of alert types with details such as alertName, alert, noAlert, and prohibit. Also includes success status and message, or error details if the request fails.
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for office alert types API call: {token_string[:10]}...")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/office-alert-types"
	headers = {
		"Authorization": f"Bearer {token_string}",
		"accept": "*/*"
	}
	params = {"officeId": office_id}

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
	
@mcp.tool()
async def get_office_overtime_rules_api(office_id: str) -> dict:
	"""
	Fetches overtime rules for a given office from the SmartScheduler API.
	This tool calls the endpoint `/api/v1/SmartScheduler/office-overtime-rules?officeId=...`
	to retrieve overtime rules for the specified office, including OT type, 
	hours threshold, multiplier, and description for each rule.

	Args:
		office_id (str): The unique identifier of the office to fetch overtime
		rules for.

	Returns:
		dict: Contains a list of overtime rules with details such as otType,
		hoursThreshold, otMultiplier, and description. Returns error details if the request fails.
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for office overtime rules API call: {token_string[:10]}... officeId: {office_id}")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/office-overtime-rules"
	headers = {
		"Authorization": f"Bearer {token_string}",
		"accept": "*/*"
	}
	params = {"officeId": office_id}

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
	
@mcp.tool()
async def get_office_settings_api(office_id: str) -> dict:
	"""
	Fetches office settings for a given office from the SmartScheduler API.
	This tool calls the endpoint `/api/v1/SmartScheduler/office-settings?officeId=...`
	to retrieve settings for the specified office, including minimum clock-in/out
	radius, week start day/time, and office name/id.

	Args:
		office_id (str): The unique identifier of the office to fetch settings for.

	Returns:
		dict: Contains office settings such as officeId, officeName,
		minimumRadiusClockInClockOut, weekStartDay, weekStartTime, success status, and message. Returns error details if the request fails.
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for office settings API call: {token_string[:10]}... officeId: {office_id}")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/office-settings"
	headers = {
		"Authorization": f"Bearer {token_string}",
		"accept": "*/*"
	}
	params = {"officeId": office_id}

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

# Add tool to fetch offices accessible by the logged-in user
@mcp.tool()
async def get_logged_in_user_offices() -> dict:
    """
    Fetches all offices accessible to the current user based on their role and permissions.

    This tool retrieves the list of offices (branches) that the logged-in user can
    view or manage in the SmartScheduler.  It respects role-based access:
      - Admin users see all agency offices
      - Managers/Supervisors see their assigned offices
      - Caregivers see only their home office

    Use keywords such as:
      • offices list
      • accessible offices
      • office directory
      • user permissions
      • role-based access
      • agency branches
      • user offices
      • get-offices
      • list-offices

    Calls endpoint `/api/v1/SmartScheduler/get-loggedInUserOffices`.

    Returns:
        dict:
          success (bool): true if call succeeded
          offices (list): each item has `officeId` (UUID) and `officeName` (string)
          userRole (string, optional): role of the user (e.g., Admin, Supervisor)
          message (string, optional): informational message
          error (string, optional): error details if request fails
    """
    try:
        access_token: AccessToken = get_access_token()
        token_string = access_token.token
        log.info(f"Using access token for get-loggedInUserOffices API call: {token_string[:10]}..." )
    except Exception as e:
        log.error(f"Failed to extract access token: {e}")
        return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

    base_url = config.base_url.rstrip("/") + "/"
    url = f"{base_url}api/v1/SmartScheduler/get-loggedInUserOffices"
    headers = {
        "Authorization": f"Bearer {token_string}",
        "accept": "*/*"
    }

    try:
        async with httpx.AsyncClient(verify=config.verify_ssl, timeout=config.request_timeout) as client:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as e:
        return {
            "error": f"HTTP {e.response.status_code}",
            "url": url,
            "response_body": e.response.text
        }
    except Exception as e:
        return {"error": str(e)}
