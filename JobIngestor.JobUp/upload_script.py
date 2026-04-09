#!/usr/bin/env python3
"""
JobTracker Upload Script

This script can be used to upload previously scraped JobUp data to the JobTracker backend.
It's useful for reprocessing existing scraped data or uploading data that was scraped
without the upload functionality enabled.
"""

import argparse
import json
import logging
import sys
from pathlib import Path
from datetime import datetime

from jobtracker_client import JobTrackerClient, JobTrackerAPIException
from upload_manager import JobTrackerUploadManager
from id_scraper import load_config


def setup_logging(log_level: str = "INFO", log_file: str = None):
    """Setup logging configuration."""
    level = getattr(logging, log_level.upper(), logging.INFO)
    
    handlers = [logging.StreamHandler(sys.stdout)]
    if log_file:
        handlers.append(logging.FileHandler(log_file, encoding='utf-8'))
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


def main():
    """Main function."""
    parser = argparse.ArgumentParser(
        description='Upload scraped JobUp data to JobTracker backend',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Upload from a specific run directory
  python upload_script.py -d scraped_data/20250101_120000
  
  # Upload with custom JobTracker URL
  python upload_script.py -d scraped_data/20250101_120000 --url http://localhost:8080
  
  # Skip existing jobs (no updates)
  python upload_script.py -d scraped_data/20250101_120000 --skip-existing
  
  # Dry run (check what would be uploaded)
  python upload_script.py -d scraped_data/20250101_120000 --dry-run
        """
    )
    
    parser.add_argument('--directory', '-d', type=str, required=True,
                       help='Directory containing scraped job data (e.g., scraped_data/20250101_120000)')
    parser.add_argument('--config', '-c', default='config.yml',
                       help='Configuration file path (default: config.yml)')
    parser.add_argument('--url', '-u', type=str,
                       help='JobTracker API base URL (overrides config)')
    parser.add_argument('--skip-existing', action='store_true',
                       help='Skip existing job postings (no updates)')
    parser.add_argument('--no-update', action='store_true',
                       help='Do not update existing job postings')
    parser.add_argument('--timeout', '-t', type=int, default=30,
                       help='Request timeout in seconds (default: 30)')
    parser.add_argument('--dry-run', action='store_true',
                       help='Show what would be uploaded without actually uploading')
    parser.add_argument('--log-level', choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'], 
                       default='INFO', help='Logging level (default: INFO)')
    parser.add_argument('--log-file', type=str,
                       help='Log file path (optional)')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.log_level, args.log_file)
    logger = logging.getLogger(__name__)
    
    try:
        # Validate directory
        data_dir = Path(args.directory)
        if not data_dir.exists():
            logger.error(f"Directory not found: {data_dir}")
            sys.exit(1)
        
        details_dir = data_dir / "details"
        if not details_dir.exists():
            logger.error(f"Details directory not found: {details_dir}")
            sys.exit(1)
        
        json_files = list(details_dir.glob("*.json"))
        if not json_files:
            logger.error(f"No JSON files found in: {details_dir}")
            sys.exit(1)
        
        logger.info(f"Found {len(json_files)} job files to process")
        
        # Load configuration
        config = load_config(args.config)
        if not config:
            logger.error(f"Failed to load configuration from: {args.config}")
            sys.exit(1)
        
        # Get JobTracker configuration
        upload_config = config.get('jobtracker_upload', {})
        
        # Determine base URL
        base_url = args.url or upload_config.get('base_url')
        if not base_url:
            logger.error("No JobTracker base URL provided (use --url or configure in config.yml)")
            sys.exit(1)
        
        # Dry run mode
        if args.dry_run:
            logger.info("DRY RUN MODE - No actual uploads will be performed")
            logger.info(f"Would upload {len(json_files)} jobs to: {base_url}")
            
            # Show sample of what would be uploaded
            for i, job_file in enumerate(json_files[:3]):  # Show first 3
                try:
                    with open(job_file, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    job_title = data.get('job_posting', {}).get('title', 'Unknown')
                    company_name = data.get('company', {}).get('name', 'Unknown')
                    logger.info(f"  {i+1}. {job_title} at {company_name}")
                except Exception as e:
                    logger.warning(f"  {i+1}. Error reading {job_file.name}: {e}")
            
            if len(json_files) > 3:
                logger.info(f"  ... and {len(json_files) - 3} more jobs")
            
            logger.info("Dry run completed successfully")
            return
        
        # Initialize API client
        logger.info(f"Connecting to JobTracker API: {base_url}")
        client = JobTrackerClient(base_url, timeout=args.timeout)
        
        # Test connection
        if not client.health_check():
            logger.error(f"JobTracker API health check failed for: {base_url}")
            sys.exit(1)
        
        logger.info("JobTracker API connection successful")
        
        # Initialize upload manager
        upload_manager = JobTrackerUploadManager(client)
        
        # Perform upload
        logger.info("Starting upload process...")
        start_time = datetime.now()
        
        upload_result = upload_manager.upload_scraped_data(
            data_dir,
            skip_existing=args.skip_existing,
            update_existing=not args.no_update
        )
        
        end_time = datetime.now()
        duration = end_time - start_time
        
        # Display results
        result_dict = upload_result.to_dict()
        summary = result_dict['summary']
        
        print("\n" + "="*60)
        print("JOBTRACKER UPLOAD RESULTS")
        print("="*60)
        print(f"Total processed: {summary['total_processed']}")
        print(f"Jobs created: {summary['jobs_created']}")
        print(f"Jobs updated: {summary['jobs_updated']}")
        print(f"Jobs skipped: {summary['jobs_skipped']}")
        print(f"Companies created: {summary['companies_created']}")
        print(f"Companies updated: {summary['companies_updated']}")
        print(f"Errors: {summary['error_count']}")
        print(f"Processing time: {summary['processing_time_seconds']:.2f}s")
        print("="*60)
        
        # Show errors if any
        if result_dict['errors']:
            print("\nERRORS:")
            for error in result_dict['errors'][:5]:  # Show first 5 errors
                print(f"  - {error['message']}")
            if len(result_dict['errors']) > 5:
                print(f"  ... and {len(result_dict['errors']) - 5} more errors")
        
        # Save detailed results
        results_file = data_dir / "logs" / f"upload_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        results_file.parent.mkdir(exist_ok=True)
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(result_dict, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Detailed results saved to: {results_file}")
        
        if summary['error_count'] > 0:
            logger.warning(f"Upload completed with {summary['error_count']} errors")
            sys.exit(1)
        else:
            logger.info("Upload completed successfully")
        
    except KeyboardInterrupt:
        logger.info("Upload interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Upload failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()