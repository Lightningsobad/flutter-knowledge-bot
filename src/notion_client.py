import logging
import requests

NOTION_API_VERSION = "2022-06-28"
NOTION_BASE_URL = "https://api.notion.com/v1"
DEFAULT_TIMEOUT = 15

logger = logging.getLogger(__name__)

def _get_headers(token: str) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "Notion-Version": NOTION_API_VERSION,
        "Content-Type": "application/json",
    }

def fetch_pages_by_status(database_id: str, status_name: str, token: str) -> list[dict]:
    """Query database for all pages matching a given Status select value."""
    url = f"{NOTION_BASE_URL}/databases/{database_id}/query"
    results: list[dict] = []
    next_cursor: str | None = None

    while True:
        payload: dict = {
            "filter": {
                "property": "Status",
                "select": {"equals": status_name},
            }
        }
        if next_cursor:
            payload["start_cursor"] = next_cursor

        response = requests.post(
            url, headers=_get_headers(token), json=payload, timeout=DEFAULT_TIMEOUT
        )
        if not response.ok:
            raise RuntimeError(f"Notion API error: {response.status_code} - {response.text}")

        data = response.json()
        results.extend(data.get("results", []))
        if not data.get("has_more"):
            break
        next_cursor = data.get("next_cursor")

    return results

def fetch_done_pages(database_id: str, token: str) -> list[dict]:
    """Query database for pages where Status == 'Done 🙌'."""
    return fetch_pages_by_status(database_id, "Done 🙌", token)

def update_page_status(page_id: str, status_name: str, token: str) -> bool:
    """Update a Notion page's Status select property."""
    url = f"{NOTION_BASE_URL}/pages/{page_id}"
    payload = {
        "properties": {
            "Status": {
                "select": {"name": status_name}
            }
        }
    }
    try:
        response = requests.patch(url, headers=_get_headers(token), json=payload, timeout=DEFAULT_TIMEOUT)
        if not response.ok:
            logger.error(f"Failed to update page {page_id} status: {response.status_code} - {response.text}")
            return False
        return True
    except Exception as e:
        logger.error(f"Exception updating page {page_id} status: {e}")
        return False
