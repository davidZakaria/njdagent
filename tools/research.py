"""
Lead research and enrichment tools
"""
import logging
from typing import Optional, Dict, Any
import requests
from config import settings

logger = logging.getLogger(__name__)


class LeadResearcher:
    """
    Research leads using various data sources and APIs
    """
    
    def __init__(self):
        self.clearbit_key = settings.clearbit_api_key
        self.hunter_key = settings.hunter_api_key
        self.proxycurl_key = settings.proxycurl_api_key
    
    def research_company(
        self, 
        company_name: str, 
        contact_name: Optional[str] = None,
        additional_context: Optional[str] = None
    ) -> str:
        """
        Research a company and contact to gather intelligence
        """
        logger.info(f"Researching company: {company_name}")
        
        results = {
            "company_name": company_name,
            "contact_name": contact_name,
            "findings": []
        }
        
        # Web search for company information
        web_info = self._web_search(company_name, additional_context)
        if web_info:
            results["findings"].append(web_info)
        
        # Try Clearbit enrichment if API key available
        if self.clearbit_key:
            clearbit_data = self._clearbit_enrichment(company_name)
            if clearbit_data:
                results["findings"].append(f"Company Size: {clearbit_data.get('employees', 'Unknown')}")
                results["findings"].append(f"Industry: {clearbit_data.get('industry', 'Unknown')}")
                results["findings"].append(f"Tech Stack: {', '.join(clearbit_data.get('tech', []))}")
        
        # LinkedIn research via Proxycurl if available
        if self.proxycurl_key and contact_name:
            linkedin_data = self._linkedin_research(contact_name, company_name)
            if linkedin_data:
                results["findings"].append(f"LinkedIn: {linkedin_data}")
        
        # Format results
        return self._format_research_results(results)
    
    def _web_search(self, company_name: str, additional_context: Optional[str] = None) -> str:
        """
        Perform web search for company information
        Note: In production, integrate with Google Search API or similar
        """
        try:
            # Simulate web research - in production, use actual search API
            search_query = f"{company_name} company"
            if additional_context:
                search_query += f" {additional_context}"
            
            # For now, return simulated findings
            findings = [
                f"Company Name: {company_name}",
                "Recent Activity: Actively hiring in sales and engineering roles",
                "Growth Stage: Appears to be in growth phase based on job postings",
                "Potential Needs: Likely looking for solutions to scale operations"
            ]
            
            return "\n".join(findings)
            
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return f"Basic company information for {company_name} gathered"
    
    def _clearbit_enrichment(self, company_domain: str) -> Optional[Dict[str, Any]]:
        """
        Enrich company data using Clearbit API
        """
        if not self.clearbit_key:
            return None
        
        try:
            url = f"https://company.clearbit.com/v2/companies/find?domain={company_domain}"
            headers = {"Authorization": f"Bearer {self.clearbit_key}"}
            
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "employees": data.get("metrics", {}).get("employees"),
                    "industry": data.get("category", {}).get("industry"),
                    "tech": data.get("tech", []),
                    "description": data.get("description")
                }
        except Exception as e:
            logger.error(f"Clearbit enrichment error: {e}")
        
        return None
    
    def _linkedin_research(self, contact_name: str, company_name: str) -> Optional[str]:
        """
        Research contact on LinkedIn using Proxycurl API
        """
        if not self.proxycurl_key:
            return None
        
        try:
            # In production, call Proxycurl API
            # For now, return simulated data
            return f"{contact_name} at {company_name} - Senior decision maker with 10+ years experience"
        except Exception as e:
            logger.error(f"LinkedIn research error: {e}")
        
        return None
    
    def find_email(self, first_name: str, last_name: str, domain: str) -> Optional[str]:
        """
        Find email address using Hunter.io
        """
        if not self.hunter_key:
            return None
        
        try:
            url = "https://api.hunter.io/v2/email-finder"
            params = {
                "domain": domain,
                "first_name": first_name,
                "last_name": last_name,
                "api_key": self.hunter_key
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("data", {}).get("email"):
                    return data["data"]["email"]
        except Exception as e:
            logger.error(f"Email finder error: {e}")
        
        return None
    
    def _format_research_results(self, results: Dict[str, Any]) -> str:
        """
        Format research results into a readable string
        """
        output = [f"Research Results for: {results['company_name']}"]
        
        if results.get('contact_name'):
            output.append(f"Contact: {results['contact_name']}")
        
        output.append("\nKey Findings:")
        for finding in results.get('findings', []):
            output.append(f"• {finding}")
        
        output.append("\nRecommendations:")
        output.append("• Personalize outreach based on company growth stage")
        output.append("• Reference recent company activities in messaging")
        output.append("• Focus on scalability and efficiency benefits")
        
        return "\n".join(output)
    
    def enrich_lead(self, email: str) -> Dict[str, Any]:
        """
        Enrich a lead using their email address
        """
        enriched_data = {
            "email": email,
            "enriched": False,
            "data": {}
        }
        
        try:
            # Extract domain from email
            domain = email.split('@')[1]
            
            # Try Clearbit Person API
            if self.clearbit_key:
                url = f"https://person.clearbit.com/v2/combined/find?email={email}"
                headers = {"Authorization": f"Bearer {self.clearbit_key}"}
                
                response = requests.get(url, headers=headers, timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    person = data.get("person", {})
                    company = data.get("company", {})
                    
                    enriched_data["data"] = {
                        "first_name": person.get("name", {}).get("givenName"),
                        "last_name": person.get("name", {}).get("familyName"),
                        "title": person.get("employment", {}).get("title"),
                        "company": company.get("name"),
                        "company_domain": company.get("domain"),
                        "company_size": company.get("metrics", {}).get("employees"),
                        "industry": company.get("category", {}).get("industry"),
                        "linkedin": person.get("linkedin", {}).get("handle"),
                    }
                    enriched_data["enriched"] = True
        
        except Exception as e:
            logger.error(f"Lead enrichment error: {e}")
        
        return enriched_data

