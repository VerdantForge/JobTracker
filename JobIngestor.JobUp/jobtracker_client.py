"""
JobTracker API Client

This module provides a Python client for interacting with the JobTracker backend API.
It handles job posting and company operations including creation, updates, and duplicate detection.
"""

import json
import logging
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional, Union
from urllib.parse import urljoin


class JobTrackerAPIException(Exception):
    """Custom exception for JobTracker API errors."""
    def __init__(self, message: str, status_code: Optional[int] = None, response_data: Optional[Dict] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data


class JobTrackerClient:
    """Client for interacting with the JobTracker backend API."""
    
    def __init__(self, base_url: str, timeout: int = 30):
        """
        Initialize the JobTracker API client.
        
        Args:
            base_url: Base URL of the JobTracker API (e.g., 'http://localhost:5000')
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json',
            'User-Agent': 'JobIngestor-JobUp/1.0'
        })
        
        self.logger = logging.getLogger(__name__)
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None, 
                     params: Optional[Dict] = None) -> requests.Response:
        """
        Make an HTTP request to the JobTracker API.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint (e.g., '/api/jobpostings')
            data: Request body data (for POST/PUT)
            params: Query parameters
            
        Returns:
            Response object
            
        Raises:
            JobTrackerAPIException: If the request fails
        """
        url = urljoin(self.base_url, endpoint)
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                json=data,
                params=params,
                timeout=self.timeout
            )
            
            self.logger.debug(f"{method} {url} - Status: {response.status_code}")
            
            return response
            
        except requests.exceptions.RequestException as e:
            raise JobTrackerAPIException(f"Request failed: {str(e)}")
    
    def _handle_response(self, response: requests.Response, expected_status: Union[int, List[int]] = 200) -> Optional[Dict]:
        """
        Handle API response and extract JSON data.
        
        Args:
            response: Response object
            expected_status: Expected status code(s)
            
        Returns:
            JSON response data if successful, None if 404
            
        Raises:
            JobTrackerAPIException: If the response indicates an error
        """
        if isinstance(expected_status, int):
            expected_status = [expected_status]
        
        if response.status_code in expected_status:
            if response.status_code == 204:  # No Content
                return None
            try:
                return response.json() if response.content else None
            except json.JSONDecodeError:
                return None
        
        if response.status_code == 404:
            return None
        
        # Handle error responses
        try:
            error_data = response.json()
            error_message = error_data.get('detail') or error_data.get('title') or error_data.get('message') or 'Unknown error'
        except json.JSONDecodeError:
            error_message = response.text or f"HTTP {response.status_code} error"
        
        raise JobTrackerAPIException(
            f"API request failed with status {response.status_code}: {error_message}",
            status_code=response.status_code,
            response_data=error_data if 'error_data' in locals() else None
        )
    
    # Company operations
    
    def get_companies(self, params: Optional[Dict] = None) -> List[Dict]:
        """
        Get all companies.
        
        Args:
            params: Query parameters
            
        Returns:
            List of company dictionaries
        """
        response = self._make_request('GET', '/api/companies', params=params)
        return self._handle_response(response) or []
    
    def get_company_by_id(self, company_id: str) -> Optional[Dict]:
        """
        Get a company by ID.
        
        Args:
            company_id: Company UUID
            
        Returns:
            Company dictionary or None if not found
        """
        response = self._make_request('GET', f'/api/companies/{company_id}')
        return self._handle_response(response)
    
    def create_company(self, company_data: Dict) -> Dict:
        """
        Create a new company.
        
        Args:
            company_data: Company data (CreateCompanyDto format)
            
        Returns:
            Created company dictionary
        """
        response = self._make_request('POST', '/api/companies', data=company_data)
        return self._handle_response(response, 201)
    
    def update_company(self, company_id: str, company_data: Dict) -> None:
        """
        Update an existing company.
        
        Args:
            company_id: Company UUID
            company_data: Updated company data (UpdateCompanyDto format)
        """
        response = self._make_request('PUT', f'/api/companies/{company_id}', data=company_data)
        self._handle_response(response, 204)
    
    def add_company_external_id(self, company_id: str, system: str, value: str) -> None:
        """
        Add an external ID to a company.
        
        Args:
            company_id: Company UUID
            system: External system name (e.g., 'jobup')
            value: External ID value
        """
        data = {"system": system, "value": value}
        response = self._make_request('POST', f'/api/companies/{company_id}/external-ids', data=data)
        self._handle_response(response, 204)
    
    # Job posting operations
    
    def get_job_postings(self, params: Optional[Dict] = None) -> List[Dict]:
        """
        Get all job postings.
        
        Args:
            params: Query parameters
            
        Returns:
            List of job posting dictionaries
        """
        response = self._make_request('GET', '/api/jobpostings', params=params)
        return self._handle_response(response) or []
    
    def get_job_posting_by_id(self, job_posting_id: str) -> Optional[Dict]:
        """
        Get a job posting by ID.
        
        Args:
            job_posting_id: Job posting UUID
            
        Returns:
            Job posting dictionary or None if not found
        """
        response = self._make_request('GET', f'/api/jobpostings/{job_posting_id}')
        return self._handle_response(response)
    
    def search_job_postings(self, title: Optional[str] = None, location: Optional[str] = None,
                           company_id: Optional[str] = None, contract_type: Optional[str] = None,
                           application_type: Optional[str] = None) -> List[Dict]:
        """
        Search job postings with filters.
        
        Args:
            title: Job title filter
            location: Location filter
            company_id: Company ID filter
            contract_type: Contract type filter
            application_type: Application type filter
            
        Returns:
            List of matching job posting dictionaries
        """
        params = {}
        if title:
            params['title'] = title
        if location:
            params['location'] = location
        if company_id:
            params['companyId'] = company_id
        if contract_type:
            params['contractType'] = contract_type
        if application_type:
            params['applicationType'] = application_type
        
        response = self._make_request('GET', '/api/jobpostings/search', params=params)
        return self._handle_response(response) or []
    
    def create_job_posting(self, job_posting_data: Dict) -> Dict:
        """
        Create a new job posting.
        
        Args:
            job_posting_data: Job posting data (CreateJobPostingDto format)
            
        Returns:
            Created job posting dictionary
        """
        response = self._make_request('POST', '/api/jobpostings', data=job_posting_data)
        return self._handle_response(response, 201)
    
    def update_job_posting(self, job_posting_id: str, job_posting_data: Dict) -> None:
        """
        Update an existing job posting.
        
        Args:
            job_posting_id: Job posting UUID
            job_posting_data: Updated job posting data (UpdateJobPostingDto format)
        """
        response = self._make_request('PUT', f'/api/jobpostings/{job_posting_id}', data=job_posting_data)
        self._handle_response(response, 204)
    
    def add_job_posting_external_id(self, job_posting_id: str, system: str, value: str) -> None:
        """
        Add an external ID to a job posting.
        
        Args:
            job_posting_id: Job posting UUID
            system: External system name (e.g., 'jobup')
            value: External ID value
        """
        data = {"system": system, "value": value}
        response = self._make_request('POST', f'/api/jobpostings/{job_posting_id}/external-ids', data=data)
        self._handle_response(response, 204)
    
    def set_job_posting_salary_range(self, job_posting_id: str, min_salary: float, max_salary: float, 
                                   currency: str = "CHF", period: str = "Annual") -> None:
        """
        Set salary range for a job posting.
        
        Args:
            job_posting_id: Job posting UUID
            min_salary: Minimum salary
            max_salary: Maximum salary
            currency: Currency code (default: CHF)
            period: Salary period (default: Annual)
        """
        data = {
            "min": min_salary,
            "max": max_salary,
            "currency": currency,
            "period": period
        }
        response = self._make_request('POST', f'/api/jobpostings/{job_posting_id}/salary-range', data=data)
        self._handle_response(response, 204)
    
    def add_job_posting_language_requirement(self, job_posting_id: str, language_code: str, level: str) -> None:
        """
        Add a language requirement to a job posting.
        
        Args:
            job_posting_id: Job posting UUID
            language_code: Language code (e.g., 'en', 'de', 'fr')
            level: Language level (e.g., 'Native', 'Fluent', 'Intermediate', 'Basic')
        """
        data = {
            "languageCode": language_code,
            "level": level
        }
        response = self._make_request('POST', f'/api/jobpostings/{job_posting_id}/language-requirements', data=data)
        self._handle_response(response, 204)
    
    # Utility methods for duplicate detection
    
    def find_company_by_external_id(self, system: str, value: str) -> Optional[Dict]:
        """
        Find a company by external ID.
        
        Args:
            system: External system name
            value: External ID value
            
        Returns:
            Company dictionary if found, None otherwise
        """
        companies = self.get_companies()
        for company in companies:
            external_ids = company.get('externalIds', [])
            for ext_id in external_ids:
                if ext_id.get('system') == system and ext_id.get('value') == value:
                    return company
        return None
    
    def find_job_posting_by_external_id(self, system: str, value: str) -> Optional[Dict]:
        """
        Find a job posting by external ID.
        
        Args:
            system: External system name
            value: External ID value
            
        Returns:
            Job posting dictionary if found, None otherwise
        """
        job_postings = self.get_job_postings()
        for job_posting in job_postings:
            external_ids = job_posting.get('externalIds', [])
            for ext_id in external_ids:
                if ext_id.get('system') == system and ext_id.get('value') == value:
                    return job_posting
        return None
    
    def health_check(self) -> bool:
        """
        Check if the JobTracker API is accessible.
        
        Returns:
            True if API is accessible, False otherwise
        """
        try:
            response = self._make_request('GET', '/api/jobpostings')
            return response.status_code in [200, 204]
        except JobTrackerAPIException:
            return False