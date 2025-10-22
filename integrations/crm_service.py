"""
CRM integrations (HubSpot, Salesforce, etc.)
"""
import logging
from typing import Optional, Dict, Any
from config import settings
import requests

logger = logging.getLogger(__name__)


class CRMService:
    """
    Unified CRM service interface
    """
    
    def __init__(self):
        self.hubspot_key = settings.hubspot_api_key
        self.salesforce_url = settings.salesforce_instance_url
        self.salesforce_token = settings.salesforce_access_token
    
    def sync_lead(self, lead_data: Dict[str, Any], crm_type: str = "hubspot") -> Dict[str, Any]:
        """
        Sync lead to external CRM
        """
        logger.info(f"Syncing lead to {crm_type}")
        
        try:
            if crm_type == "hubspot" and self.hubspot_key:
                return self._sync_to_hubspot(lead_data)
            elif crm_type == "salesforce" and self.salesforce_token:
                return self._sync_to_salesforce(lead_data)
            else:
                return {"success": False, "error": "CRM not configured"}
        except Exception as e:
            logger.error(f"CRM sync failed: {e}")
            return {"success": False, "error": str(e)}
    
    def _sync_to_hubspot(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync to HubSpot"""
        url = "https://api.hubapi.com/crm/v3/objects/contacts"
        headers = {
            "Authorization": f"Bearer {self.hubspot_key}",
            "Content-Type": "application/json"
        }
        
        # Map our lead data to HubSpot fields
        hubspot_data = {
            "properties": {
                "email": lead_data.get("email"),
                "firstname": lead_data.get("first_name"),
                "lastname": lead_data.get("last_name"),
                "company": lead_data.get("company"),
                "jobtitle": lead_data.get("title"),
                "phone": lead_data.get("phone"),
                "hs_lead_status": lead_data.get("status"),
            }
        }
        
        response = requests.post(url, headers=headers, json=hubspot_data)
        
        if response.status_code in [200, 201]:
            return {
                "success": True,
                "crm_id": response.json().get("id"),
                "crm_type": "hubspot"
            }
        else:
            return {
                "success": False,
                "error": response.text
            }
    
    def _sync_to_salesforce(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Sync to Salesforce"""
        url = f"{self.salesforce_url}/services/data/v57.0/sobjects/Lead"
        headers = {
            "Authorization": f"Bearer {self.salesforce_token}",
            "Content-Type": "application/json"
        }
        
        # Map our lead data to Salesforce fields
        salesforce_data = {
            "Email": lead_data.get("email"),
            "FirstName": lead_data.get("first_name"),
            "LastName": lead_data.get("last_name"),
            "Company": lead_data.get("company"),
            "Title": lead_data.get("title"),
            "Phone": lead_data.get("phone"),
            "Status": lead_data.get("status"),
        }
        
        response = requests.post(url, headers=headers, json=salesforce_data)
        
        if response.status_code in [200, 201]:
            return {
                "success": True,
                "crm_id": response.json().get("id"),
                "crm_type": "salesforce"
            }
        else:
            return {
                "success": False,
                "error": response.text
            }
    
    def get_lead(self, crm_id: str, crm_type: str = "hubspot") -> Optional[Dict[str, Any]]:
        """Get lead from CRM"""
        try:
            if crm_type == "hubspot":
                return self._get_from_hubspot(crm_id)
            elif crm_type == "salesforce":
                return self._get_from_salesforce(crm_id)
        except Exception as e:
            logger.error(f"Error getting lead from CRM: {e}")
            return None
    
    def _get_from_hubspot(self, contact_id: str) -> Optional[Dict[str, Any]]:
        """Get contact from HubSpot"""
        url = f"https://api.hubapi.com/crm/v3/objects/contacts/{contact_id}"
        headers = {"Authorization": f"Bearer {self.hubspot_key}"}
        
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        return None
    
    def _get_from_salesforce(self, lead_id: str) -> Optional[Dict[str, Any]]:
        """Get lead from Salesforce"""
        url = f"{self.salesforce_url}/services/data/v57.0/sobjects/Lead/{lead_id}"
        headers = {"Authorization": f"Bearer {self.salesforce_token}"}
        
        response = requests.get(url, headers=headers)
        
        if response.status_code == 200:
            return response.json()
        return None

