"""
Data Mapping for JobUp to JobTracker

This module provides functionality to map scraped JobUp.ch data to JobTracker API format.
It handles field transformations, data validation, and type conversions.
"""

import re
import logging
from datetime import datetime, timezone
from typing import Dict, List, Any, Optional


class JobUpDataMapper:
    """Maps JobUp scraped data to JobTracker API format."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
        # Mapping for application types (string to enum integer)
        self.application_type_mapping = {
            'JobUp Easy Apply': 1,  # ExternalPortal
            'External Portal': 1,   # ExternalPortal
            'LinkedIn Easy Apply': 0,  # LinkedInEasyApply
            'Internal ATS': 2,      # InternalATS
            'Generic Form': 3       # GenericForm
        }
        
        # Enum integer values for reference
        # LinkedInEasyApply = 0, ExternalPortal = 1, InternalATS = 2, GenericForm = 3
        
        # Mapping for contract types (string to enum integer)
        self.contract_type_mapping = {
            'Permanent': 0,      # Permanent
            'Full-time': 0,      # Permanent
            'Part-time': 0,      # Permanent (still permanent, just different workload)
            'Internship': 1,     # Internship
            'Contractor': 2,     # Contractor
            'Contract': 2,       # Contractor
            'Fixed Term': 3,     # FixedTerm
            'Temporary': 3       # FixedTerm
        }
        
        # Enum integer values for reference
        # Permanent = 0, Internship = 1, Contractor = 2, FixedTerm = 3
        
        # Language mappings
        self.language_code_mapping = {
            'english': 'en',
            'deutsch': 'de',
            'german': 'de',
            'français': 'fr',
            'french': 'fr',
            'italiano': 'it',
            'italian': 'it'
        }
        
        # Language level mappings
        self.language_level_mapping = {
            'native': 'Native',
            'fluent': 'Fluent',
            'advanced': 'Fluent',
            'intermediate': 'Intermediate',
            'conversational': 'Intermediate',
            'basic': 'Basic',
            'beginner': 'Basic'
        }
    
    def map_job_posting_to_create_dto(self, scraped_data: Dict[str, Any], company_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Map scraped job posting data to CreateJobPostingDto format.
        
        Args:
            scraped_data: Complete scraped data from JobUp detail scraper
            company_id: JobTracker company ID if already known
            
        Returns:
            Dictionary in CreateJobPostingDto format
        """
        job_posting_data = scraped_data.get('job_posting', {})
        
        dto = {
            'organizationId': None,  # Public job postings
            'title': self._clean_string(job_posting_data.get('title', '')),
            'description': self._clean_string(job_posting_data.get('description')),
            'descriptionLanguageCode': self._map_language_code(job_posting_data.get('descriptionLanguageCode')),
            'applicationLink': self._clean_string(job_posting_data.get('applicationLink')),
            'applicationType': self._map_application_type(job_posting_data.get('applicationType')),
            'location': self._clean_string(job_posting_data.get('location')),
            'workloadFte': self._map_workload_fte(job_posting_data.get('workloadFte')),
            'contractType': self._map_contract_type(job_posting_data.get('contractType')),
            'publishedAt': self._map_published_date(job_posting_data.get('publishedAt')),
            'externalIds': self._map_external_ids(job_posting_data.get('externalIds', [])),
            'spokenLanguageRequirements': self._map_language_requirements(job_posting_data.get('spokenLanguageRequirements', []))
        }
        
        # Add company ID if provided (convert to proper format)
        if company_id:
            dto['companyId'] = str(company_id)  # Ensure it's a string representation of GUID
        
        # Remove None values except for explicitly nullable fields
        nullable_fields = {'organizationId', 'description', 'descriptionLanguageCode', 'applicationLink', 
                          'applicationType', 'location', 'workloadFte', 'contractType', 'publishedAt', 'companyId'}
        
        # Only remove None values for non-nullable fields
        dto = {k: v for k, v in dto.items() if v is not None or k in nullable_fields}
        
        self.logger.debug(f"Mapped job posting: {dto.get('title', 'Unknown')}")
        return dto
    
    def map_job_posting_to_update_dto(self, scraped_data: Dict[str, Any], company_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Map scraped job posting data to UpdateJobPostingDto format.
        
        Args:
            scraped_data: Complete scraped data from JobUp detail scraper
            company_id: JobTracker company ID if changed
            
        Returns:
            Dictionary in UpdateJobPostingDto format
        """
        job_posting_data = scraped_data.get('job_posting', {})
        
        dto = {
            'organizationId': None,  # Public job postings
            'title': self._clean_string(job_posting_data.get('title')),
            'description': self._clean_string(job_posting_data.get('description')),
            'descriptionLanguageCode': self._map_language_code(job_posting_data.get('descriptionLanguageCode')),
            'applicationLink': self._clean_string(job_posting_data.get('applicationLink')),
            'applicationType': self._map_application_type(job_posting_data.get('applicationType')),
            'location': self._clean_string(job_posting_data.get('location')),
            'workloadFte': self._map_workload_fte(job_posting_data.get('workloadFte')),
            'contractType': self._map_contract_type(job_posting_data.get('contractType')),
            'publishedAt': self._map_published_date(job_posting_data.get('publishedAt'))
        }
        
        # Add company ID if provided (convert to proper format)
        if company_id:
            dto['companyId'] = str(company_id)  # Ensure it's a string representation of GUID
        
        # Remove None values (UpdateDto only includes fields to update)
        dto = {k: v for k, v in dto.items() if v is not None}
        
        self.logger.debug(f"Mapped job posting update: {dto.get('title', 'Unknown')}")
        return dto
    
    def map_company_to_create_dto(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map scraped company data to CreateCompanyDto format.
        
        Args:
            scraped_data: Complete scraped data from JobUp detail scraper
            
        Returns:
            Dictionary in CreateCompanyDto format
        """
        company_data = scraped_data.get('company', {})
        
        dto = {
            'name': self._clean_string(company_data.get('name', ''), required=True),
            'description': self._clean_string(company_data.get('description')),
            'location': self._clean_string(company_data.get('location')),
            'employeeCount': self._map_employee_count(company_data.get('employeeCount')),
            'externalIds': self._map_external_ids(company_data.get('externalIds', []))
        }
        
        # Remove None values except for explicitly nullable fields
        nullable_fields = {'description', 'location', 'employeeCount'}
        dto = {k: v for k, v in dto.items() if v is not None or k in nullable_fields}
        
        self.logger.debug(f"Mapped company: {dto.get('name', 'Unknown')}")
        return dto
    
    def map_company_to_update_dto(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map scraped company data to UpdateCompanyDto format.
        
        Args:
            scraped_data: Complete scraped data from JobUp detail scraper
            
        Returns:
            Dictionary in UpdateCompanyDto format
        """
        company_data = scraped_data.get('company', {})
        
        dto = {
            'name': self._clean_string(company_data.get('name')),
            'description': self._clean_string(company_data.get('description')),
            'location': self._clean_string(company_data.get('location')),
            'employeeCount': self._map_employee_count(company_data.get('employeeCount'))
        }
        
        # Remove None values (UpdateDto only includes fields to update)
        dto = {k: v for k, v in dto.items() if v is not None}
        
        self.logger.debug(f"Mapped company update: {dto.get('name', 'Unknown')}")
        return dto
    
    def extract_external_ids(self, scraped_data: Dict[str, Any]) -> Dict[str, List[Dict[str, str]]]:
        """
        Extract external IDs for both job posting and company.
        
        Args:
            scraped_data: Complete scraped data from JobUp detail scraper
            
        Returns:
            Dictionary with 'job_posting' and 'company' external ID lists
        """
        return {
            'job_posting': self._map_external_ids(scraped_data.get('job_posting', {}).get('externalIds', [])),
            'company': self._map_external_ids(scraped_data.get('company', {}).get('externalIds', []))
        }
    
    def _clean_string(self, value: Any, required: bool = False) -> Optional[str]:
        """Clean and validate string values."""
        if value is None:
            return None if not required else ''
        
        if not isinstance(value, str):
            value = str(value)
        
        # Clean up whitespace and normalize
        cleaned = value.strip()
        
        # Replace multiple whitespaces with single space
        cleaned = re.sub(r'\s+', ' ', cleaned)
        
        # Remove empty strings unless required
        if not cleaned and not required:
            return None
        
        return cleaned or ('' if required else None)
    
    def _map_application_type(self, value: Any) -> Optional[int]:
        """Map application type to JobTracker enum integer value."""
        if not value:
            return None
        
        value_str = str(value).strip()
        
        # Direct mapping
        if value_str in self.application_type_mapping:
            return self.application_type_mapping[value_str]
        
        # Fuzzy matching
        value_lower = value_str.lower()
        if 'linkedin' in value_lower:
            return 0  # LinkedInEasyApply
        elif 'external' in value_lower or 'portal' in value_lower:
            return 1  # ExternalPortal
        elif 'internal' in value_lower or 'ats' in value_lower:
            return 2  # InternalATS
        elif 'form' in value_lower:
            return 3  # GenericForm
        
        # Default
        return 1  # ExternalPortal
    
    def _map_contract_type(self, value: Any) -> Optional[int]:
        """Map contract type to JobTracker enum integer value."""
        if not value:
            return None
        
        value_str = str(value).strip()
        
        # Direct mapping
        if value_str in self.contract_type_mapping:
            return self.contract_type_mapping[value_str]
        
        # Fuzzy matching
        value_lower = value_str.lower()
        if 'intern' in value_lower:
            return 1  # Internship
        elif 'contract' in value_lower or 'freelance' in value_lower:
            return 2  # Contractor
        elif 'fixed' in value_lower or 'temporary' in value_lower or 'temp' in value_lower:
            return 3  # FixedTerm
        
        # Default
        return 0  # Permanent
    
    def _map_workload_fte(self, value: Any) -> Optional[float]:
        """Map workload to FTE decimal value."""
        if value is None:
            return None
        
        if isinstance(value, (int, float)):
            # Ensure it's between 0 and 1
            fte = float(value)
            if fte > 1:
                fte = fte / 100  # Convert percentage to decimal
            return max(0.0, min(1.0, fte))
        
        if isinstance(value, str):
            value_str = value.strip().lower()
            
            # Handle percentage strings
            if '%' in value_str:
                try:
                    percent = float(value_str.replace('%', ''))
                    return max(0.0, min(1.0, percent / 100))
                except ValueError:
                    pass
            
            # Handle fraction strings
            if '/' in value_str:
                try:
                    parts = value_str.split('/')
                    if len(parts) == 2:
                        return max(0.0, min(1.0, float(parts[0]) / float(parts[1])))
                except ValueError:
                    pass
            
            # Handle common terms
            if 'full' in value_str or 'vollzeit' in value_str:
                return 1.0
            elif 'part' in value_str or 'teilzeit' in value_str:
                return 0.8  # Assume 80% for part-time
            elif 'half' in value_str:
                return 0.5
            
            # Try to parse as float
            try:
                fte = float(value_str)
                if fte > 1:
                    fte = fte / 100  # Convert percentage to decimal
                return max(0.0, min(1.0, fte))
            except ValueError:
                pass
        
        # Default to full-time
        return 1.0
    
    def _map_published_date(self, value: Any) -> Optional[str]:
        """Map published date to ISO format with UTC timezone (Z suffix)."""
        if not value:
            return None
        
        if isinstance(value, str):
            # Try to parse various date formats
            value_str = value.strip()
            
            # If already in ISO format with Z, return as-is
            if re.match(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$', value_str):
                return value_str
            
            # If ISO format with timezone offset, convert to UTC with Z
            if re.match(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?[+-]\d{2}:\d{2}$', value_str):
                try:
                    # Parse with timezone and convert to UTC
                    parsed_date = datetime.fromisoformat(value_str)
                    return parsed_date.astimezone(timezone.utc).isoformat().replace('+00:00', 'Z')
                except ValueError:
                    pass
            
            # If ISO format without timezone, assume UTC and add Z
            if re.match(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?$', value_str):
                return value_str + 'Z' if not value_str.endswith('Z') else value_str
            
            # Try common date formats
            date_formats = [
                '%Y-%m-%d %H:%M:%S',
                '%Y-%m-%d',
                '%d.%m.%Y',
                '%d/%m/%Y',
                '%m/%d/%Y'
            ]
            
            for fmt in date_formats:
                try:
                    parsed_date = datetime.strptime(value_str, fmt)
                    # Always return as UTC with Z suffix
                    return parsed_date.replace(tzinfo=timezone.utc).isoformat().replace('+00:00', 'Z')
                except ValueError:
                    continue
        
        return None
    
    def _map_language_code(self, value: Any) -> Optional[str]:
        """Map language to ISO language code."""
        if not value:
            return None
        
        value_str = str(value).strip().lower()
        
        # Direct mapping
        if value_str in self.language_code_mapping:
            return self.language_code_mapping[value_str]
        
        # Check if it's already a language code
        if len(value_str) == 2 and value_str.isalpha():
            return value_str
        
        # Default to English
        return 'en'
    
    def _map_employee_count(self, value: Any) -> Optional[int]:
        """Map employee count to integer."""
        if value is None:
            return None
        
        if isinstance(value, int):
            return max(0, value)
        
        if isinstance(value, str):
            value_str = value.strip()
            
            # Handle range formats like "51-100", "101-250"
            if '-' in value_str:
                try:
                    parts = value_str.split('-')
                    if len(parts) == 2:
                        # Take the lower bound of the range
                        return max(0, int(parts[0]))
                except ValueError:
                    pass
            
            # Handle "1000+" format
            if '+' in value_str:
                try:
                    return max(0, int(value_str.replace('+', '')))
                except ValueError:
                    pass
            
            # Try direct conversion
            try:
                return max(0, int(value_str))
            except ValueError:
                pass
        
        return None
    
    def _map_external_ids(self, external_ids: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Map external IDs to the expected format."""
        if not external_ids:
            return []
        
        mapped_ids = []
        for ext_id in external_ids:
            if isinstance(ext_id, dict) and 'system' in ext_id and 'value' in ext_id:
                system = self._clean_string(ext_id['system'], required=True)
                value = self._clean_string(ext_id['value'], required=True)
                
                if system and value:
                    mapped_ids.append({
                        'system': system,
                        'value': value
                    })
        
        return mapped_ids
    
    def _map_language_requirements(self, language_reqs: List[Dict[str, str]]) -> List[Dict[str, str]]:
        """Map language requirements to the expected format."""
        if not language_reqs:
            return []
        
        mapped_reqs = []
        for lang_req in language_reqs:
            if isinstance(lang_req, dict):
                language_code = self._map_language_code(lang_req.get('languageCode'))
                level = self._map_language_level(lang_req.get('level'))
                
                if language_code and level:
                    mapped_reqs.append({
                        'languageCode': language_code,
                        'level': level
                    })
        
        return mapped_reqs
    
    def _map_language_level(self, value: Any) -> Optional[str]:
        """Map language level to JobTracker enum value."""
        if not value:
            return None
        
        value_str = str(value).strip().lower()
        
        # Direct mapping
        if value_str in self.language_level_mapping:
            return self.language_level_mapping[value_str]
        
        # Fuzzy matching
        if 'native' in value_str or 'mother' in value_str:
            return 'Native'
        elif 'fluent' in value_str or 'advanced' in value_str or 'proficient' in value_str:
            return 'Fluent'
        elif 'intermediate' in value_str or 'conversational' in value_str:
            return 'Intermediate'
        elif 'basic' in value_str or 'beginner' in value_str or 'elementary' in value_str:
            return 'Basic'
        
        # Default
        return 'Intermediate'