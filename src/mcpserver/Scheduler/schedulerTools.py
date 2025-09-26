from mcpserver.config import config
from mcpserver.Authentication import auth_settings, token_verifier
import logging
import httpx
from fastmcp.server.dependencies import get_access_token, AccessToken
from mcpserver.__main__ import mcp

log = logging.getLogger("scheduler_tools")
logging.basicConfig(level=logging.INFO)

@mcp.tool()
async def get_open_shifts_details(
	start_date: str,
	end_date: str,
	office_id: str = "",
	client_id: str = "",
	schedule_status: str = "",
	schedule_service_type: str = ""
) -> dict:
	"""
	Fetches open shift, schedule or visit details from the SmartScheduler API.

    This tool retrieves all available (open) work slots—shifts, schedules or
    client visits—within a given date range.  Use keywords like:
      • shifts
      • schedules
      • visits
      • open shifts
      • available schedules
      • client visit slots

    You can further filter by office, client, schedule status (e.g., Open,
    Approved) or service type (e.g., 2 Hour Shift).

    Args:
        start_date (str): Start date in ISO format (YYYY-MM-DD).
        end_date (str): End date in ISO format (YYYY-MM-DD).
        office_id (str, optional): UUID of the office to filter by.
        client_id (str, optional): UUID of the client to filter by.
        schedule_status (str, optional): Schedule status filter.
        schedule_service_type (str, optional): Service type filter.

    Returns:
        dict: JSON response from the SmartScheduler API containing a list of
              matching open shifts/schedules or an error description.
    """
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for open shifts API call: {token_string[:10]}... officeId: {office_id}")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/open-shifts-details"
	headers = {
		"Authorization": f"Bearer {token_string}",
		"accept": "*/*"
	}
	params = {
		"startDate": start_date,
		"endDate": end_date
	}
	if office_id:
		params["officeId"] = office_id
	if client_id:
		params["clientId"] = client_id
	if schedule_status:
		params["scheduleStatus"] = schedule_status
	if schedule_service_type:
		params["scheduleServiceType"] = schedule_service_type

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
async def get_caregiver_assigned_shifts_detail(
    start_date: str,
    end_date: str,
    office_id: str = "",
    caregiver_id: str = "",
    schedule_status: str = "",
    schedule_service_type: str = ""
) -> dict:
    """
     Fetches assigned shifts, schedules or visit assignments for a specific caregiver.

    This tool retrieves all work slots—scheduled or completed shifts, client visits
    or service assignments—allocated to a caregiver within the given date range.
    Use keywords like:
      • caregiver shifts
      • assigned shifts
      • schedules
      • visits
      • caregiver assignments
      • completed shifts

    You can further filter results by:
      • office ID
      • caregiver ID
      • schedule status (e.g., Approved, Completed, Scheduled)
      • service type (e.g., 2 Hour Shift)

    Args:
        start_date (str): Start date in ISO format (YYYY-MM-DD).
        end_date (str): End date in ISO format (YYYY-MM-DD).
        office_id (str, optional): UUID of the office to filter by.
        caregiver_id (str, optional): UUID of the caregiver to retrieve assignments for.
        schedule_status (str, optional): Schedule status filter.
        schedule_service_type (str, optional): Service type filter.

    Returns:
        dict: JSON response from the SmartScheduler API containing:
              • success flag
              • list of assigned shifts/schedules/visits
              • or error details if the call fails.
    """
    try:
        access_token: AccessToken = get_access_token()
        token_string = access_token.token
        log.info(
            f"Using access token for caregiver assigned shifts API call: {token_string[:10]}... "
            f"officeId: {office_id}, caregiverId: {caregiver_id}"
        )
    except Exception as e:
        log.error(f"Failed to extract access token: {e}")
        return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

    base_url = config.base_url.rstrip("/") + "/"
    url = f"{base_url}api/v1/SmartScheduler/caregiver-assigned-shifts-detail"
    headers = {
        "Authorization": f"Bearer {token_string}",
        "accept": "*/*"
    }
    params = {
        "startDate": start_date,
        "endDate": end_date,
        "officeId": office_id,
        "caregiverId": caregiver_id
    }
    if schedule_status:
        params["scheduleStatus"] = schedule_status
    if schedule_service_type:
        params["scheduleServiceType"] = schedule_service_type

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
