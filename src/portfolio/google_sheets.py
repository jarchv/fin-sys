import os

from pathlib import Path

from dotenv import load_dotenv
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

# Location of root directory of the project
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Load environment variables from .env file
load_dotenv(PROJECT_ROOT / ".env")

def get_sheets_service():
    """
    Create a Google Sheets API service instance using service account credentials.

    Returns:
        googleapiclient.discovery.Resource: A Google Sheets API service instance.
    """
    # Load the service account credentials from the JSON file
    credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
    if not credentials_path:
        raise ValueError("GOOGLE_APPLICATION_CREDENTIALS environment variable is not set.")
    
    credential_file = PROJECT_ROOT / credentials_path
    if not credential_file.exists():
        raise FileNotFoundError(f"Service account credentials file not found: {credential_file}")

    credentials = Credentials.from_service_account_file(
        str(credential_file),
        scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"]
    )

    # Build the Google Sheets API service
    service = build("sheets", "v4", credentials=credentials)

    return service

def read_range(spreadsheet_id, range_name):
    """
    Read data from a specified range in a Google Sheet.

    Args:
        spreadsheet_id (str): The ID of the Google Sheet.
        range_name (str): The range of cells to read (e.g., "Sheet1!A1:C10").

    Returns:
        list: A list of rows, where each row is a list of cell values.
    """

    print("Spreadsheet ID:", repr(spreadsheet_id))
    print("Range:", repr(range_name))
    service = get_sheets_service()
    sheet = service.spreadsheets()

    result = sheet.values().get(spreadsheetId=spreadsheet_id, range=range_name).execute()
    values = result.get("values", [])

    return values