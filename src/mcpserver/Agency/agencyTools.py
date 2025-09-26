from mcpserver.config import config
from mcpserver.Authentication import auth_settings, token_verifier
import logging
import httpx
from fastmcp.server.dependencies import get_access_token, AccessToken

log = logging.getLogger("agency_tools")
logging.basicConfig(level=logging.INFO)

# If FastMCP instance is needed, import or create here (pattern from caregiverTools.py)
from mcpserver.__main__ import mcp

@mcp.tool()
async def get_agency_attributes_api() -> dict:
	"""
	Fetches all agency-level attribute categories and metadata from the SmartScheduler API.

    This tool retrieves definitions of agency attributes used for clients and caregivers,
    including categories, codes, display names, and whether they apply to clients,
    caregivers or both.  Use keywords such as:
      • agency attributes
      • attribute categories
      • metadata
      • client attributes
      • caregiver attributes
      • restriction categories
      • certification categories
      • attribute definitions

    Calls endpoint `/api/v1/SmartScheduler/agency-attributes`.

    Returns:
        dict:
          success (bool): true if the API call succeeds
          attributeCategories (list): 
            - categoryId (str)
            - categoryName (str)
            - isClientAttribute (bool)
            - isCaregiverAttribute (bool)
          attributes (list):
            - attributeId (str)
            - categoryId (str)
            - attributeText (str)
          message (str, optional): informational message
          error (str, optional): error details if the request fails
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for agency API call: {token_string[:10]}...")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/agency-attributes"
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
	
@mcp.tool()
async def get_agency_restrictions_api() -> dict:
	"""
	Fetches agency-level restriction definitions and codes from the SmartScheduler API.

    This tool retrieves all restriction categories and their associated codes, 
    including soft or hard restrictions applied to clients and caregivers.
    Use keywords such as:
      • restrictions
      • agency restrictions
      • restriction codes
      • client restrictions
      • caregiver restrictions
      • holds
      • disqualifications
      • access limitations

    Calls endpoint `/api/v1/SmartScheduler/agency-restrictions`.

    Returns:
        dict:
          success (bool): true if the API call succeeds
          restrictionCategories (list):
            - categoryId (str)
            - categoryName (str)
          restrictions (list):
            - attributeCategoryDetailId (str)
            - clientAttributeText (str)
            - caregiverAttributeText (str)
            - categoryId (str)
            - categoryName (str)
            - isHardRestriction (bool)
          message (str, optional): informational message
          error (str, optional): error details if the request fails
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for agency restrictions API call: {token_string[:10]}...")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/agency-restrictions"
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
	
@mcp.tool()
async def get_agency_service_types_api() -> dict:
	"""
	Fetches agency service types definitions used for scheduling, billing, and payroll.

    This tool retrieves all available service types (e.g., 2 Hour Shift, Live-In Care,
    Respite) along with their billing and pay settings.  Use keywords such as:
      • service types
      • billing types
      • pay types
      • shifts
      • schedules
      • open shifts
      • rate units
      • holiday pay
      • overtime pay
      • work units

    Calls endpoint `/api/v1/SmartScheduler/agency-service-types`.

    Returns:
        dict:
          success (bool): True if the API call succeeds.
          serviceTypes (list): Each item includes:
            - serviceType (str)
            - defaultBillFlag (bool)
            - defaultBillUnit (str)
            - defaultPayFlag (bool)
            - defaultPayUnit (str)
            - isIncludeHolidayPay (bool)
            - isIncludeHolidayBill (bool)
            - isOTPay (bool)
          message (str, optional): Informational message.
          error (str, optional): Error details if the request fails.
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for agency service types API call: {token_string[:10]}...")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/agency-service-types"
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
	
@mcp.tool()
async def get_agency_caregiver_skills_api() -> dict:
	"""
	Fetches agency caregiver skills from the SmartScheduler API.
	This tool calls the endpoint `/api/v1/SmartScheduler/agency-caregiver-skills` 
	to retrieve all caregiver skills available for agencies.

	Returns:
		dict: Contains a list of caregiver skills (caregiverSkills), success status 
		(isSuccess), and a message. Returns error details if the request fails.
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for agency caregiver skills API call: {token_string[:10]}...")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/agency-caregiver-skills"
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
	
@mcp.tool()
async def get_client_caregiver_bill_rates_api(client_id: str) -> dict:
	"""
	Fetches all caregiver skill definitions available to the agency from the SmartScheduler API.

    This tool retrieves the list of skills, competencies or qualifications that can
    be assigned to caregivers for service matching, scheduling and reporting. Use keywords:
      • caregiver skills
      • agency skills
      • skill sets
      • competencies
      • qualifications
      • skill categories
      • skill codes
      • caregiver competencies

    Endpoint: `/api/v1/SmartScheduler/agency-caregiver-skills`

    Returns:
        dict:
          success (bool): true if the API call succeeds
          caregiverSkills (list): each item includes:
            - skillId (str)
            - skillName (str)
            - categoryId (str)
            - categoryName (str)
            - description (str, optional)
          message (str, optional): informational message
          error (str, optional): error details if the request fails
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for client-caregiver bill rates API call: {token_string[:10]}... clientId: {client_id}")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/client-caregiver-bill-rates"
	headers = {
		"Authorization": f"Bearer {token_string}",
		"accept": "*/*"
	}
	params = {"clientId": client_id}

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
async def get_client_caregiver_pay_rates_api(client_id: str) -> dict:
	"""
	 Fetches pay and billing rates for caregivers associated with a specific client.

    This tool retrieves detailed compensation and billing information for all caregivers
    linked to the given client, including:
      • caregiver pay rates (hourly, per visit, per day)
      • client-specific billing rates and markups
      • unit types (Hour, Visit, Day)
      • service types (e.g., 2 Hour Shift, Live-in Care)
      • effective date ranges (effectiveFrom, effectiveTo)
      • notes or overrides

    Use keywords for LLM/tool selection:
      • client pay rates
      • caregiver pay rates
      • billing rates
      • compensation
      • rate schedule
      • service rates
      • pay unit
      • client rates
      • pay details

    Calls endpoint `/api/v1/SmartScheduler/client-caregiver-pay-rates?clientId={clientId}`.

    Args:
        client_id (str): UUID of the client to fetch caregiver pay rates for.

    Returns:
        dict:
          success (bool): True if the API call succeeded.
          payRates (list): Each item includes:
            - caregiverId (str)
            - serviceType (str)
            - unitType (str)
            - payRate (float)
            - billingRate (float, optional)
            - effectiveFrom (str, ISO date)
            - effectiveTo (str, ISO date)
            - notes (str, optional)
          message (str, optional): Informational message.
          error (str, optional): Error details if the request fails.
	"""
	try:
		access_token: AccessToken = get_access_token()
		token_string = access_token.token
		log.info(f"Using access token for client-caregiver pay rates API call: {token_string[:10]}... clientId: {client_id}")
	except Exception as e:
		log.error(f"Failed to extract access token: {e}")
		return {"error": "Unauthorized: missing or invalid access token from MCP client request."}

	base_url = config.base_url.rstrip("/") + "/"
	url = f"{base_url}api/v1/SmartScheduler/client-caregiver-pay-rates"
	headers = {
		"Authorization": f"Bearer {token_string}",
		"accept": "*/*"
	}
	params = {"clientId": client_id}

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
