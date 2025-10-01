"""
JobTracker Upload Manager

This module provides functionality to upload scraped JobUp data to the JobTracker backend,
handling duplicate detection, company management, and job posting creation/updates.
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path

from jobtracker_client import JobTrackerClient, JobTrackerAPIException
from data_mapper import JobUpDataMapper


class UploadResult:
    """Container for upload operation results."""
    
    def __init__(self):
        self.total_processed = 0
        self.jobs_created = 0
        self.jobs_updated = 0
        self.jobs_skipped = 0
        self.companies_created = 0
        self.companies_updated = 0
        self.errors = []
        self.processing_time = 0.0
        
        # Detailed tracking
        self.successful_jobs = []
        self.failed_jobs = []
        self.created_companies = []
    
    def add_error(self, error_msg: str, job_data: Optional[Dict] = None):
        """Add an error to the results."""
        error_entry = {
            'message': error_msg,
            'timestamp': datetime.now().isoformat(),
            'job_title': job_data.get('job_posting', {}).get('title', 'Unknown') if job_data else None
        }
        self.errors.append(error_entry)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert results to dictionary for serialization."""
        return {
            'summary': {
                'total_processed': self.total_processed,
                'jobs_created': self.jobs_created,
                'jobs_updated': self.jobs_updated,
                'jobs_skipped': self.jobs_skipped,
                'companies_created': self.companies_created,
                'companies_updated': self.companies_updated,
                'error_count': len(self.errors),
                'processing_time_seconds': self.processing_time
            },
            'successful_jobs': self.successful_jobs,
            'failed_jobs': self.failed_jobs,
            'created_companies': self.created_companies,
            'errors': self.errors
        }


class JobTrackerUploadManager:
    """Manages the upload of scraped JobUp data to JobTracker backend."""
    
    def __init__(self, api_client: JobTrackerClient, data_mapper: Optional[JobUpDataMapper] = None):
        """
        Initialize the upload manager.
        
        Args:
            api_client: JobTracker API client
            data_mapper: Data mapper for JobUp to JobTracker format conversion
        """
        self.client = api_client
        self.mapper = data_mapper or JobUpDataMapper()
        self.logger = logging.getLogger(__name__)
        
        # Caches to avoid repeated API calls
        self._company_cache = {}  # external_id -> company_data
        self._job_cache = {}  # external_id -> job_data
    
    def upload_scraped_data(self, scraped_data_dir: Path, skip_existing: bool = False, 
                           update_existing: bool = True) -> UploadResult:
        """
        Upload all scraped job data from a directory to JobTracker.
        
        Args:
            scraped_data_dir: Path to directory containing scraped job JSON files
            skip_existing: If True, skip jobs that already exist (no updates)
            update_existing: If True, update existing jobs with new data
            
        Returns:
            UploadResult containing detailed results
        """
        start_time = datetime.now()
        result = UploadResult()
        
        self.logger.info(f"Starting upload from directory: {scraped_data_dir}")
        
        # Find all JSON files in the details directory
        details_dir = scraped_data_dir / "details"
        if not details_dir.exists():
            result.add_error(f"Details directory not found: {details_dir}")
            return result
        
        json_files = list(details_dir.glob("*.json"))
        self.logger.info(f"Found {len(json_files)} job files to process")
        
        # Process each job file
        for job_file in json_files:
            try:
                result.total_processed += 1
                self.logger.info(f"Processing job file: {job_file.name}")
                
                # Load scraped data
                with open(job_file, 'r', encoding='utf-8') as f:
                    scraped_data = json.load(f)
                
                # Upload this job
                job_result = self._upload_single_job(scraped_data, skip_existing, update_existing)
                
                # Update results
                if job_result['success']:
                    if job_result['action'] == 'created':
                        result.jobs_created += 1
                    elif job_result['action'] == 'updated':
                        result.jobs_updated += 1
                    elif job_result['action'] == 'skipped':
                        result.jobs_skipped += 1
                    
                    result.successful_jobs.append({
                        'file': job_file.name,
                        'title': scraped_data.get('job_posting', {}).get('title', 'Unknown'),
                        'action': job_result['action'],
                        'job_id': job_result.get('job_id'),
                        'company_id': job_result.get('company_id')
                    })
                else:
                    result.failed_jobs.append({
                        'file': job_file.name,
                        'title': scraped_data.get('job_posting', {}).get('title', 'Unknown'),
                        'error': job_result['error']
                    })
                    result.add_error(f"Failed to upload {job_file.name}: {job_result['error']}", scraped_data)
                
                # Track company creation
                if job_result.get('company_created'):
                    result.companies_created += 1
                    result.created_companies.append({
                        'name': scraped_data.get('company', {}).get('name', 'Unknown'),
                        'company_id': job_result.get('company_id')
                    })
                elif job_result.get('company_updated'):
                    result.companies_updated += 1
                
            except Exception as e:
                self.logger.error(f"Error processing {job_file.name}: {str(e)}")
                result.add_error(f"Error processing {job_file.name}: {str(e)}")
                result.failed_jobs.append({
                    'file': job_file.name,
                    'title': 'Unknown',
                    'error': str(e)
                })
        
        # Calculate processing time
        end_time = datetime.now()
        result.processing_time = (end_time - start_time).total_seconds()
        
        self.logger.info(f"Upload completed in {result.processing_time:.2f} seconds")
        self.logger.info(f"Results: {result.jobs_created} created, {result.jobs_updated} updated, "
                        f"{result.jobs_skipped} skipped, {len(result.errors)} errors")
        
        return result
    
    def _upload_single_job(self, scraped_data: Dict[str, Any], skip_existing: bool = False,
                          update_existing: bool = True) -> Dict[str, Any]:
        """
        Upload a single job posting with its company.
        
        Args:
            scraped_data: Complete scraped data for one job
            skip_existing: If True, skip existing jobs
            update_existing: If True, update existing jobs
            
        Returns:
            Dictionary with upload results
        """
        try:
            # Step 1: Handle company
            company_result = self._ensure_company_exists(scraped_data)
            if not company_result['success']:
                return {
                    'success': False,
                    'error': f"Company handling failed: {company_result['error']}"
                }
            
            company_id = company_result['company_id']
            
            # Step 2: Check if job posting already exists
            external_ids = self.mapper.extract_external_ids(scraped_data)
            job_external_ids = external_ids.get('job_posting', [])
            
            existing_job = None
            for ext_id in job_external_ids:
                existing_job = self._find_existing_job(ext_id['system'], ext_id['value'])
                if existing_job:
                    break
            
            # Step 3: Create or update job posting
            if existing_job:
                if skip_existing:
                    return {
                        'success': True,
                        'action': 'skipped',
                        'job_id': existing_job['id'],
                        'company_id': company_id,
                        'company_created': company_result.get('created', False),
                        'company_updated': company_result.get('updated', False)
                    }
                elif update_existing:
                    return self._update_existing_job(existing_job, scraped_data, company_id, company_result)
                else:
                    return {
                        'success': True,
                        'action': 'skipped',
                        'job_id': existing_job['id'],
                        'company_id': company_id,
                        'company_created': company_result.get('created', False),
                        'company_updated': company_result.get('updated', False)
                    }
            else:
                return self._create_new_job(scraped_data, company_id, company_result)
                
        except Exception as e:
            self.logger.error(f"Error in _upload_single_job: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _ensure_company_exists(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ensure the company exists in JobTracker, creating or updating as needed.
        
        Args:
            scraped_data: Complete scraped data
            
        Returns:
            Dictionary with company handling results
        """
        try:
            company_data = scraped_data.get('company', {})
            company_name = company_data.get('name', '').strip()
            
            # Handle undisclosed companies (empty name)
            if not company_name:
                return self._handle_undisclosed_company(scraped_data)
            
            # Check for existing company by external ID
            external_ids = self.mapper.extract_external_ids(scraped_data)
            company_external_ids = external_ids.get('company', [])
            
            existing_company = None
            for ext_id in company_external_ids:
                cache_key = f"{ext_id['system']}:{ext_id['value']}"
                if cache_key in self._company_cache:
                    existing_company = self._company_cache[cache_key]
                    break
                
                existing_company = self._find_existing_company(ext_id['system'], ext_id['value'])
                if existing_company:
                    self._company_cache[cache_key] = existing_company
                    break
            
            if existing_company:
                # Update existing company if data has changed
                return self._update_existing_company(existing_company, scraped_data)
            else:
                # Create new company
                return self._create_new_company(scraped_data)
                
        except Exception as e:
            self.logger.error(f"Error in _ensure_company_exists: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _handle_undisclosed_company(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle jobs from undisclosed companies by creating/reusing a placeholder company.
        
        Args:
            scraped_data: Complete scraped data
            
        Returns:
            Dictionary with company handling results
        """
        try:
            # Use a standardized placeholder company for undisclosed companies
            placeholder_company_name = "Undisclosed Company"
            placeholder_external_id = {
                'system': 'jobup.ch',
                'value': 'undisclosed'
            }
            
            # Check if placeholder company already exists
            cache_key = f"{placeholder_external_id['system']}:{placeholder_external_id['value']}"
            if cache_key in self._company_cache:
                existing_company = self._company_cache[cache_key]
                return {
                    'success': True,
                    'company_id': existing_company['id'],
                    'created': False,
                    'updated': False
                }
            
            # Try to find existing placeholder company
            existing_company = self._find_existing_company(
                placeholder_external_id['system'], 
                placeholder_external_id['value']
            )
            
            if existing_company:
                # Cache the result
                self._company_cache[cache_key] = existing_company
                return {
                    'success': True,
                    'company_id': existing_company['id'],
                    'created': False,
                    'updated': False
                }
            
            # Create new placeholder company
            placeholder_company_data = {
                'name': placeholder_company_name,
                'description': 'Placeholder for job postings from undisclosed companies',
                'location': None,
                'employeeCount': None,
                'externalIds': [placeholder_external_id]
            }
            
            new_company = self.client.create_company(placeholder_company_data)
            
            # Cache the new company
            self._company_cache[cache_key] = new_company
            
            self.logger.info(f"Created placeholder company: {placeholder_company_name} (ID: {new_company['id']})")
            
            return {
                'success': True,
                'company_id': new_company['id'],
                'created': True,
                'updated': False
            }
            
        except JobTrackerAPIException as e:
            self.logger.error(f"Failed to handle undisclosed company: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _find_existing_company(self, system: str, value: str) -> Optional[Dict[str, Any]]:
        """Find an existing company by external ID."""
        return self.client.find_company_by_external_id(system, value)
    
    def _find_existing_job(self, system: str, value: str) -> Optional[Dict[str, Any]]:
        """Find an existing job posting by external ID."""
        cache_key = f"{system}:{value}"
        if cache_key in self._job_cache:
            return self._job_cache[cache_key]
        
        job = self.client.find_job_posting_by_external_id(system, value)
        if job:
            self._job_cache[cache_key] = job
        return job
    
    def _create_new_company(self, scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new company in JobTracker."""
        try:
            company_dto = self.mapper.map_company_to_create_dto(scraped_data)
            
            # Create company
            created_company = self.client.create_company(company_dto)
            company_id = created_company['id']
            
            # Add external IDs
            external_ids = self.mapper.extract_external_ids(scraped_data)
            for ext_id in external_ids.get('company', []):
                try:
                    self.client.add_company_external_id(company_id, ext_id['system'], ext_id['value'])
                    # Update cache
                    cache_key = f"{ext_id['system']}:{ext_id['value']}"
                    self._company_cache[cache_key] = created_company
                except JobTrackerAPIException as e:
                    self.logger.warning(f"Failed to add external ID to company {company_id}: {str(e)}")
            
            self.logger.info(f"Created new company: {company_dto['name']} (ID: {company_id})")
            
            return {
                'success': True,
                'company_id': company_id,
                'created': True
            }
            
        except JobTrackerAPIException as e:
            self.logger.error(f"Failed to create company: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _update_existing_company(self, existing_company: Dict[str, Any], 
                               scraped_data: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing company if data has changed."""
        try:
            company_id = existing_company['id']
            update_dto = self.mapper.map_company_to_update_dto(scraped_data)
            
            # Check if any fields actually changed
            changed = False
            for key, new_value in update_dto.items():
                if key in existing_company and existing_company[key] != new_value:
                    changed = True
                    break
            
            if changed:
                self.client.update_company(company_id, update_dto)
                self.logger.info(f"Updated company: {existing_company['name']} (ID: {company_id})")
                
                return {
                    'success': True,
                    'company_id': company_id,
                    'updated': True
                }
            else:
                return {
                    'success': True,
                    'company_id': company_id,
                    'updated': False
                }
                
        except JobTrackerAPIException as e:
            self.logger.error(f"Failed to update company {existing_company['id']}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _create_new_job(self, scraped_data: Dict[str, Any], company_id: str, 
                       company_result: Dict[str, Any]) -> Dict[str, Any]:
        """Create a new job posting in JobTracker."""
        try:
            job_dto = self.mapper.map_job_posting_to_create_dto(scraped_data, company_id)
            
            # Debug logging
            self.logger.debug(f"Creating job posting with DTO: {json.dumps(job_dto, indent=2)}")
            
            # Create job posting
            created_job = self.client.create_job_posting(job_dto)
            job_id = created_job['id']
            
            # Add external IDs
            external_ids = self.mapper.extract_external_ids(scraped_data)
            for ext_id in external_ids.get('job_posting', []):
                try:
                    self.client.add_job_posting_external_id(job_id, ext_id['system'], ext_id['value'])
                    # Update cache
                    cache_key = f"{ext_id['system']}:{ext_id['value']}"
                    self._job_cache[cache_key] = created_job
                except JobTrackerAPIException as e:
                    self.logger.warning(f"Failed to add external ID to job {job_id}: {str(e)}")
            
            # Add language requirements if any
            lang_reqs = job_dto.get('spokenLanguageRequirements', [])
            for lang_req in lang_reqs:
                try:
                    self.client.add_job_posting_language_requirement(
                        job_id, lang_req['languageCode'], lang_req['level']
                    )
                except JobTrackerAPIException as e:
                    self.logger.warning(f"Failed to add language requirement to job {job_id}: {str(e)}")
            
            self.logger.info(f"Created new job posting: {job_dto['title']} (ID: {job_id})")
            
            return {
                'success': True,
                'action': 'created',
                'job_id': job_id,
                'company_id': company_id,
                'company_created': company_result.get('created', False),
                'company_updated': company_result.get('updated', False)
            }
            
        except JobTrackerAPIException as e:
            self.logger.error(f"Failed to create job posting: {str(e)}")
            if hasattr(e, 'status_code'):
                self.logger.error(f"HTTP Status Code: {e.status_code}")
            if hasattr(e, 'response_data') and e.response_data:
                self.logger.error(f"Response Data: {json.dumps(e.response_data, indent=2)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _update_existing_job(self, existing_job: Dict[str, Any], scraped_data: Dict[str, Any],
                           company_id: str, company_result: Dict[str, Any]) -> Dict[str, Any]:
        """Update an existing job posting if data has changed."""
        try:
            job_id = existing_job['id']
            update_dto = self.mapper.map_job_posting_to_update_dto(scraped_data, company_id)
            
            # Check if any fields actually changed
            changed = False
            for key, new_value in update_dto.items():
                if key in existing_job and existing_job[key] != new_value:
                    changed = True
                    break
            
            if changed:
                self.client.update_job_posting(job_id, update_dto)
                self.logger.info(f"Updated job posting: {existing_job['title']} (ID: {job_id})")
                
                return {
                    'success': True,
                    'action': 'updated',
                    'job_id': job_id,
                    'company_id': company_id,
                    'company_created': company_result.get('created', False),
                    'company_updated': company_result.get('updated', False)
                }
            else:
                return {
                    'success': True,
                    'action': 'skipped',
                    'job_id': job_id,
                    'company_id': company_id,
                    'company_created': company_result.get('created', False),
                    'company_updated': company_result.get('updated', False)
                }
                
        except JobTrackerAPIException as e:
            self.logger.error(f"Failed to update job posting {job_id}: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def clear_caches(self):
        """Clear internal caches."""
        self._company_cache.clear()
        self._job_cache.clear()
        self.logger.debug("Cleared upload manager caches")
    
    def health_check(self) -> bool:
        """Check if the JobTracker API is accessible."""
        return self.client.health_check()