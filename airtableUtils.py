from pyairtable import Api, Table
from typing import Dict, List, Optional, Any
import dotenv
import os
import sys

def get_env_file_path():
    """Get path to .env file, supporting both development and packaged environments"""
    if getattr(sys, 'frozen', False):
        # If running in packaged environment
        return os.path.join(sys._MEIPASS, '.env')
    else:
        # Development environment
        return os.path.join(os.path.dirname(__file__), '.env')

class AirtableObj:
    def __init__(self, base_key: str = None, personal_access_token: str = None):
        """
        Initialize Airtable Utils class
        
        Args:
            base_key: Airtable base ID
            personal_access_token: Airtable personal access token
        """
        dotenv.load_dotenv(get_env_file_path())
        self.base_key = base_key or os.getenv('AIRTABLE_BASE_KEY')
        self.api = Api(personal_access_token or os.getenv('AIRTABLE_ACCESS_TOKEN'))
    
    def get_table(self, table_name: str) -> Table:
        """
        Get Airtable instance for specified table
        
        Args:
            table_name: Name of the table
        Returns:
            Table instance
        """
        return self.api.table(self.base_key, table_name)
    
    def get_all_records(self, table_name: str) -> List[Dict]:
        """
        Get all records from the table
        
        Args:
            table_name: Name of the table
        Returns:
            List of records
        """
        table = self.get_table(table_name)
        return table.all()
    
    def insert_record(self, table_name: str, fields: Dict) -> Dict:
        """
        Insert a new record
        
        Args:
            table_name: Name of the table
            fields: Record field data
        Returns:
            Inserted record
        """
        table = self.get_table(table_name)
        return table.create(fields)
    
    def update_record(self, table_name: str, record_id: str, fields: Dict) -> Dict:
        """
        Update specified record
        
        Args:
            table_name: Name of the table
            record_id: Record ID
            fields: Field data to update
        Returns:
            Updated record
        """
        table = self.get_table(table_name)
        return table.update(record_id, fields)
    
    def delete_record(self, table_name: str, record_id: str) -> Dict:
        """
        Delete specified record
        
        Args:
            table_name: Name of the table
            record_id: Record ID
        Returns:
            Delete operation result
        """
        table = self.get_table(table_name)
        return table.delete(record_id)
    
    def search_records(self, table_name: str, formula: str) -> List[Dict]:
        """
        Search records using formula
        
        Args:
            table_name: Name of the table
            formula: Airtable formula string
        Returns:
            List of matching records
        """
        table = self.get_table(table_name)
        return table.all(formula=formula)

def testlogProcess(rawDataTitle: str, airtableObj: AirtableObj) -> bool:
    """
    Process test log data and update Airtable record
    
    Args:
        rawDataTitle: Raw data title string in format 'deviceSN-barcode-sampleId-assayVersion'
        airtableObj: AirtableObj instance for database operations
    
    Returns:
        bool: True if successful, False otherwise
        
    Raises:
        ValueError: If rawDataTitle format is invalid
        IndexError: If no matching record found
    """
    try:
        # Validate input string format
        if not rawDataTitle or not isinstance(rawDataTitle, str):
            raise ValueError("Invalid rawDataTitle format")
            
        # Extract fields from title
        parts = rawDataTitle.split('-')
        if len(parts) != 4:
            raise ValueError("rawDataTitle must contain 4 parts separated by '-'")
            
        deviceSN, barcode, sampleId, assayVersion = parts
        
        # Validate barcode is not empty
        if not barcode:
            raise ValueError("Barcode cannot be empty")
            
        # Search for matching record: for all records with barcode, match exact sampleId
        formula = f"AND({{Kit/Cartridge Barcode}}='{barcode}', {{Sample ID}}='{sampleId}')"
        targetRecords = airtableObj.search_records('testlog', formula)
        
        if not targetRecords:
            raise IndexError(f"No record found with barcode: {barcode}")
            
        # Update record with run UID
        airtableObj.update_record('testlog', targetRecords[0]['id'], {'Run UID': rawDataTitle})
        
        return True
        
    except (ValueError, IndexError) as e:
        print(f"Error processing test log: {str(e)}")
        return False
    except Exception as e:
        print(f"Unexpected error: {str(e)}")
        return False

    
if __name__ == '__main__':
    # Initialize utils using environment variables
    airtable_utils = AirtableObj()

    try:
        records = airtable_utils.get_all_records('testlog')  
        print(f"Successfully retrieved {len(records)} records")
        # show all records in a table

    except Exception as e:
        print(f"Error accessing Airtable: {str(e)}")

    # # Insert new record
    # new_record = airtable_utils.insert_record('testlog', {
    #     'Run UID': 'testFromPython',
    #     'Kit/Cartridge Barcode': '1234567890',
    # })

    # # Update record
    # updated_record = airtable_utils.update_record('table_name', 'record_id', {
    #     'Name': 'Updated Name'
    # })

    # Search records
    search_results = airtable_utils.search_records('testlog', "{Run UID}='testFromPython'")
    # extract the record id of all records
    record_ids = [result['id'] for result in search_results]
    print(f"Search results: {search_results}")

    # delete record 
    for record_id in record_ids:
        delete_result = airtable_utils.delete_record('testlog', record_id)
        print(f"Delete result: {delete_result}")
