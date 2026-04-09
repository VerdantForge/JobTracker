"""
JobUp.ch Orchestrator Script

This script coordinates the ID scraper and detail scraper to:
1. Extract job detail URLs from all configured search URLs
2. Scrape detailed information for each job posting
3. Save all job posting data as organized JSON files

The script creates the following directory structure:
/scraped_data/
  /{run_id}/
    /urls/          # Job URLs from each search query
    /details/       # Detailed job posting data
    /logs/          # Processing logs and metadata
"""

import json
import time
import os
import yaml
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import hashlib
import logging

# Import our custom modules
from id_scraper import scrape_all_job_detail_urls_from_search_url, load_config
from detail_scraper import JobUpDetailScraper
from jobtracker_client import JobTrackerClient, JobTrackerAPIException
from upload_manager import JobTrackerUploadManager


class JobUpOrchestrator:
    """Orchestrates the complete job scraping process."""
    
    def __init__(self, config_path: str = "config.yml", output_dir: str = "scraped_data"):
        """
        Initialize the orchestrator.
        
        Args:
            config_path: Path to the configuration YAML file
            output_dir: Base directory for all scraped data
        """
        self.config_path = config_path
        self.output_dir = Path(output_dir)
        self.config = {}
        self.scraper = JobUpDetailScraper()
        
        # Create run ID based on timestamp
        self.run_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.run_dir = self.output_dir / self.run_id
        
        # Create directory structure
        self.urls_dir = self.run_dir / "urls"
        self.details_dir = self.run_dir / "details"
        self.logs_dir = self.run_dir / "logs"
        
        # Setup logging
        self._setup_logging()
        
        # Load configuration
        self._load_config()
        
        # Initialize upload manager if enabled
        self.upload_manager = None
        self._init_upload_manager()
    
    def _setup_logging(self):
        """Setup logging configuration."""
        # Create directories
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup logger
        log_file = self.logs_dir / f"orchestrator_{self.run_id}.log"
        
        # Configure logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()  # Also log to console
            ]
        )
        
        self.logger = logging.getLogger(__name__)
        self.logger.info(f"Starting JobUp orchestrator run: {self.run_id}")
    
    def _load_config(self):
        """Load configuration from YAML file."""
        try:
            self.config = load_config(self.config_path)
            if not self.config:
                raise ValueError("Empty configuration")
            
            self.logger.info(f"Loaded configuration from {self.config_path}")
            self.logger.info(f"Found {len(self.config.get('target_search_urls', []))} search URLs")
            
        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            raise
    
    def _init_upload_manager(self):
        """Initialize the upload manager if enabled in configuration."""
        try:
            upload_config = self.config.get('jobtracker_upload', {})
            if not upload_config.get('enabled', False):
                self.logger.info("JobTracker upload is disabled in configuration")
                return
            
            base_url = upload_config.get('base_url')
            if not base_url:
                self.logger.warning("JobTracker upload enabled but no base_url provided")
                return
            
            # Initialize API client
            timeout = upload_config.get('timeout', 30)
            client = JobTrackerClient(base_url, timeout=timeout)
            
            # Test connection
            if not client.health_check():
                self.logger.warning(f"JobTracker API health check failed for {base_url}")
                return
            
            # Initialize upload manager
            self.upload_manager = JobTrackerUploadManager(client)
            self.logger.info(f"JobTracker upload manager initialized for {base_url}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize upload manager: {e}")
            self.upload_manager = None
    
    def _generate_url_filename(self, search_url: str) -> str:
        """Generate a filename for storing URLs from a search URL."""
        # Create a hash of the URL to ensure unique, safe filenames
        url_hash = hashlib.md5(search_url.encode('utf-8')).hexdigest()[:8]
        
        # Extract meaningful terms from the URL
        terms = []
        if 'term=' in search_url:
            import re
            term_match = re.search(r'term=([^&]+)', search_url)
            if term_match:
                term = term_match.group(1).replace('%20', '_').replace('%', '')
                terms.append(term)
        
        if 'region=' in search_url:
            import re
            region_matches = re.findall(r'region=(\d+)', search_url)
            if region_matches:
                terms.append(f"regions_{'_'.join(region_matches)}")
        
        # Create filename
        if terms:
            filename = f"urls_{'+'.join(terms)}_{url_hash}.json"
        else:
            filename = f"urls_{url_hash}.json"
        
        return filename
    
    def _generate_detail_filename(self, job_url: str, job_id: str = None) -> str:
        """Generate a filename for storing job detail data."""
        if job_id:
            # Use job ID if available
            return f"job_{job_id}.json"
        else:
            # Extract ID from URL or use hash
            import re
            match = re.search(r'/([a-f0-9-]{36})/', job_url)
            if match:
                return f"job_{match.group(1)}.json"
            else:
                # Use URL hash as fallback
                url_hash = hashlib.md5(job_url.encode('utf-8')).hexdigest()[:12]
                return f"job_{url_hash}.json"
    
    def scrape_all_urls(self) -> Dict[str, List[str]]:
        """
        Scrape job URLs from all configured search URLs.
        
        Returns:
            Dictionary mapping search URL to list of job URLs
        """
        self.logger.info("Starting URL scraping phase")
        
        # Create URLs directory
        self.urls_dir.mkdir(parents=True, exist_ok=True)
        
        search_urls = self.config.get('target_search_urls', [])
        if not search_urls:
            self.logger.error("No search URLs found in configuration")
            return {}
        
        all_urls = {}
        total_jobs = 0
        
        for i, search_url in enumerate(search_urls, 1):
            self.logger.info(f"Processing search URL {i}/{len(search_urls)}: {search_url}")
            
            try:
                # Scrape URLs from this search page
                job_urls = scrape_all_job_detail_urls_from_search_url(search_url)
                
                if job_urls:
                    all_urls[search_url] = job_urls
                    total_jobs += len(job_urls)
                    
                    # Save URLs to file
                    filename = self._generate_url_filename(search_url)
                    filepath = self.urls_dir / filename
                    
                    url_data = {
                        "search_url": search_url,
                        "scraped_at": datetime.now().isoformat(),
                        "total_jobs": len(job_urls),
                        "job_urls": job_urls
                    }
                    
                    with open(filepath, 'w', encoding='utf-8') as f:
                        json.dump(url_data, f, indent=2, ensure_ascii=False)
                    
                    self.logger.info(f"Found {len(job_urls)} jobs, saved to {filename}")
                else:
                    self.logger.warning(f"No job URLs found for search URL: {search_url}")
                    
            except Exception as e:
                self.logger.error(f"Error processing search URL {search_url}: {e}")
                continue
        
        self.logger.info(f"URL scraping completed. Total jobs found: {total_jobs}")
        return all_urls
    
    def scrape_job_details(self, all_urls: Dict[str, List[str]], 
                          delay_between_requests: float = 1.0,
                          max_retries: int = 3) -> Dict[str, Any]:
        """
        Scrape detailed information for all job URLs.
        
        Args:
            all_urls: Dictionary mapping search URLs to job URLs
            delay_between_requests: Delay in seconds between requests
            max_retries: Maximum number of retry attempts for failed requests
            
        Returns:
            Dictionary with scraping statistics
        """
        self.logger.info("Starting job details scraping phase")
        
        # Create details directory
        self.details_dir.mkdir(parents=True, exist_ok=True)
        
        # Flatten all URLs and track their source
        all_job_urls = []
        url_sources = {}
        
        for search_url, job_urls in all_urls.items():
            for job_url in job_urls:
                all_job_urls.append(job_url)
                url_sources[job_url] = search_url
        
        if not all_job_urls:
            self.logger.warning("No job URLs to process")
            return {"total": 0, "successful": 0, "failed": 0, "errors": []}
        
        # Remove duplicates while preserving order
        unique_urls = list(dict.fromkeys(all_job_urls))
        duplicates_removed = len(all_job_urls) - len(unique_urls)
        
        if duplicates_removed > 0:
            self.logger.info(f"Removed {duplicates_removed} duplicate URLs")
        
        self.logger.info(f"Processing {len(unique_urls)} unique job postings")
        
        stats = {
            "total": len(unique_urls),
            "successful": 0,
            "failed": 0,
            "errors": [],
            "duplicate_jobs_removed": duplicates_removed
        }
        
        for i, job_url in enumerate(unique_urls, 1):
            self.logger.info(f"Processing job {i}/{len(unique_urls)}: {job_url}")
            
            # Generate filename for this job
            filename = self._generate_detail_filename(job_url)
            filepath = self.details_dir / filename
            
            # Skip if already processed
            if filepath.exists():
                self.logger.info(f"Job already processed, skipping: {filename}")
                stats["successful"] += 1
                continue
            
            # Attempt to scrape with retries
            success = False
            for attempt in range(max_retries):
                try:
                    # Add delay between requests to be respectful
                    if i > 1:  # Don't delay before the first request
                        time.sleep(delay_between_requests)
                    
                    # Scrape job details
                    job_data = self.scraper.scrape_from_url(job_url)
                    
                    # Add orchestrator metadata
                    job_data["orchestrator_metadata"] = {
                        "scraped_at": datetime.now().isoformat(),
                        "run_id": self.run_id,
                        "source_search_url": url_sources.get(job_url, "unknown"),
                        "processing_order": i,
                        "filename": filename
                    }
                    
                    # Save to file
                    with open(filepath, 'w', encoding='utf-8') as f:
                        json.dump(job_data, f, indent=2, ensure_ascii=False)
                    
                    self.logger.info(f"Successfully scraped and saved: {filename}")
                    stats["successful"] += 1
                    success = True
                    break
                    
                except Exception as e:
                    self.logger.warning(f"Attempt {attempt + 1} failed for {job_url}: {e}")
                    if attempt < max_retries - 1:
                        self.logger.info(f"Retrying in {delay_between_requests * 2} seconds...")
                        time.sleep(delay_between_requests * 2)
            
            if not success:
                error_msg = f"Failed to scrape after {max_retries} attempts: {job_url}"
                self.logger.error(error_msg)
                stats["failed"] += 1
                stats["errors"].append({
                    "url": job_url,
                    "error": error_msg,
                    "timestamp": datetime.now().isoformat()
                })
        
        self.logger.info(f"Job details scraping completed. Success: {stats['successful']}, Failed: {stats['failed']}")
        return stats
    
    def upload_to_jobtracker(self, skip_existing: bool = False, update_existing: bool = True) -> Dict[str, Any]:
        """
        Upload scraped job details to JobTracker backend.
        
        Args:
            skip_existing: If True, skip jobs that already exist (no updates)
            update_existing: If True, update existing jobs with new data
            
        Returns:
            Dictionary containing upload statistics
        """
        if not self.upload_manager:
            error_msg = "Upload manager not initialized - check configuration"
            self.logger.error(error_msg)
            return {"error": error_msg}
        
        self.logger.info("Starting upload to JobTracker backend")
        
        # Upload all scraped data
        upload_result = self.upload_manager.upload_scraped_data(
            self.run_dir, 
            skip_existing=skip_existing,
            update_existing=update_existing
        )
        
        # Convert to dictionary for logging and return
        result_dict = upload_result.to_dict()
        
        # Log summary
        summary = result_dict['summary']
        self.logger.info(f"JobTracker upload completed:")
        self.logger.info(f"  Jobs created: {summary['jobs_created']}")
        self.logger.info(f"  Jobs updated: {summary['jobs_updated']}")
        self.logger.info(f"  Jobs skipped: {summary['jobs_skipped']}")
        self.logger.info(f"  Companies created: {summary['companies_created']}")
        self.logger.info(f"  Companies updated: {summary['companies_updated']}")
        self.logger.info(f"  Errors: {summary['error_count']}")
        self.logger.info(f"  Processing time: {summary['processing_time_seconds']:.2f}s")
        
        return result_dict
    
    def generate_summary(self, url_stats: Dict[str, List[str]], detail_stats: Dict[str, Any], 
                        upload_stats: Optional[Dict[str, Any]] = None):
        """Generate a summary report of the scraping run."""
        summary = {
            "run_id": self.run_id,
            "started_at": datetime.now().isoformat(),
            "configuration": {
                "config_file": self.config_path,
                "search_urls_count": len(self.config.get('target_search_urls', [])),
                "search_urls": self.config.get('target_search_urls', []),
                "upload_enabled": bool(self.upload_manager)
            },
            "url_scraping": {
                "total_search_urls": len(url_stats),
                "total_job_urls_found": sum(len(urls) for urls in url_stats.values()),
                "urls_by_search": {url: len(jobs) for url, jobs in url_stats.items()}
            },
            "detail_scraping": detail_stats,
            "directories": {
                "run_directory": str(self.run_dir),
                "urls_directory": str(self.urls_dir),
                "details_directory": str(self.details_dir),
                "logs_directory": str(self.logs_dir)
            }
        }
        
        # Add upload statistics if available
        if upload_stats:
            summary["jobtracker_upload"] = upload_stats
        
        # Save summary
        summary_file = self.logs_dir / f"summary_{self.run_id}.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        self.logger.info(f"Summary saved to: {summary_file}")
        
        # Print summary to console
        print("\n" + "="*60)
        print("SCRAPING RUN SUMMARY")
        print("="*60)
        print(f"Run ID: {self.run_id}")
        print(f"Search URLs processed: {summary['url_scraping']['total_search_urls']}")
        print(f"Job URLs found: {summary['url_scraping']['total_job_urls_found']}")
        print(f"Job details scraped successfully: {detail_stats['successful']}")
        print(f"Job details failed: {detail_stats['failed']}")
        if detail_stats.get('duplicate_jobs_removed', 0) > 0:
            print(f"Duplicate jobs removed: {detail_stats['duplicate_jobs_removed']}")
        
        # Print upload summary if available
        if upload_stats and 'summary' in upload_stats:
            upload_summary = upload_stats['summary']
            print("\nJOBTRACKER UPLOAD SUMMARY")
            print("-" * 30)
            print(f"Jobs created: {upload_summary['jobs_created']}")
            print(f"Jobs updated: {upload_summary['jobs_updated']}")
            print(f"Jobs skipped: {upload_summary['jobs_skipped']}")
            print(f"Companies created: {upload_summary['companies_created']}")
            print(f"Companies updated: {upload_summary['companies_updated']}")
            print(f"Upload errors: {upload_summary['error_count']}")
            print(f"Upload time: {upload_summary['processing_time_seconds']:.2f}s")
        
        print(f"Output directory: {self.run_dir}")
        print("="*60)
        
        return summary
    
    def run_complete_scrape(self, delay_between_requests: float = 1.0, 
                           max_retries: int = 3, enable_upload: bool = True,
                           skip_existing_jobs: bool = False, update_existing_jobs: bool = True) -> Dict[str, Any]:
        """
        Run the complete scraping process.
        
        Args:
            delay_between_requests: Delay in seconds between job detail requests
            max_retries: Maximum number of retry attempts for failed requests
            enable_upload: If True, upload scraped data to JobTracker backend
            skip_existing_jobs: If True, skip jobs that already exist (no updates)
            update_existing_jobs: If True, update existing jobs with new data
            
        Returns:
            Dictionary containing the complete summary
        """
        try:
            self.logger.info(f"Starting complete scraping run: {self.run_id}")
            start_time = datetime.now()
            
            # Phase 1: Scrape all job URLs
            url_stats = self.scrape_all_urls()
            
            if not url_stats:
                self.logger.error("No URLs found, aborting detail scraping")
                return {"error": "No URLs found"}
            
            # Phase 2: Scrape job details
            detail_stats = self.scrape_job_details(
                url_stats, 
                delay_between_requests=delay_between_requests,
                max_retries=max_retries
            )
            
            # Phase 3: Upload to JobTracker (if enabled and successful scraping)
            upload_stats = None
            if enable_upload and detail_stats.get('successful', 0) > 0:
                try:
                    upload_stats = self.upload_to_jobtracker(
                        skip_existing=skip_existing_jobs,
                        update_existing=update_existing_jobs
                    )
                except Exception as e:
                    self.logger.error(f"Upload phase failed: {e}")
                    upload_stats = {"error": str(e)}
            elif enable_upload:
                self.logger.info("Skipping upload phase - no successful job details scraped")
            else:
                self.logger.info("Upload phase disabled")
            
            # Phase 4: Generate summary
            end_time = datetime.now()
            duration = end_time - start_time
            
            detail_stats["duration_seconds"] = duration.total_seconds()
            detail_stats["duration_formatted"] = str(duration)
            
            summary = self.generate_summary(url_stats, detail_stats, upload_stats)
            
            self.logger.info(f"Complete scraping run finished in {duration}")
            return summary
            
        except Exception as e:
            self.logger.error(f"Critical error in scraping run: {e}")
            raise


def main():
    """Main function with command-line interface."""
    import argparse
    
    parser = argparse.ArgumentParser(description='JobUp.ch Complete Scraping Orchestrator')
    parser.add_argument('--config', '-c', default='config.yml', 
                       help='Configuration file path (default: config.yml)')
    parser.add_argument('--output', '-o', default='scraped_data',
                       help='Output directory for scraped data (default: scraped_data)')
    parser.add_argument('--delay', '-d', type=float, default=1.0,
                       help='Delay between requests in seconds (default: 1.0)')
    parser.add_argument('--retries', '-r', type=int, default=3,
                       help='Maximum retry attempts for failed requests (default: 3)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Only scrape URLs, do not fetch job details')
    parser.add_argument('--no-upload', action='store_true',
                       help='Disable upload to JobTracker backend')
    parser.add_argument('--skip-existing', action='store_true',
                       help='Skip existing job postings (no updates)')
    parser.add_argument('--no-update', action='store_true',
                       help='Do not update existing job postings')
    
    args = parser.parse_args()
    
    try:
        # Initialize orchestrator
        orchestrator = JobUpOrchestrator(
            config_path=args.config,
            output_dir=args.output
        )
        
        if args.dry_run:
            # Only scrape URLs
            print("Running in dry-run mode (URLs only)")
            url_stats = orchestrator.scrape_all_urls()
            
            # Generate partial summary
            total_urls = sum(len(urls) for urls in url_stats.values())
            print(f"\nDry run completed:")
            print(f"Search URLs processed: {len(url_stats)}")
            print(f"Job URLs found: {total_urls}")
            print(f"URLs saved to: {orchestrator.urls_dir}")
        else:
            # Run complete scraping
            summary = orchestrator.run_complete_scrape(
                delay_between_requests=args.delay,
                max_retries=args.retries,
                enable_upload=not args.no_upload,
                skip_existing_jobs=args.skip_existing,
                update_existing_jobs=not args.no_update
            )
        
        print("\nScraping completed successfully!")
        
    except KeyboardInterrupt:
        print("\nScraping interrupted by user")
    except Exception as e:
        print(f"\nError during scraping: {e}")
        raise


if __name__ == "__main__":
    main()