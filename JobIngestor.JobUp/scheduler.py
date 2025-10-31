"""
JobUp Ingestor Scheduler Service

Runs the JobUp scraper periodically using APScheduler.
Provides a long-running service suitable for Docker containerization.
"""

import sys
import signal
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.events import EVENT_JOB_EXECUTED, EVENT_JOB_ERROR

from orchestrator import JobUpOrchestrator, load_config


class JobIngestorScheduler:
    """Scheduler for periodic job ingestion."""

    def __init__(self, config_path: str = "config.yml"):
        """
        Initialize the scheduler.

        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path
        self.config = {}
        self.scheduler = None
        self.running = False
        self.last_run_time: Optional[datetime] = None
        self.last_run_status: Optional[str] = None
        self.last_run_summary: Optional[dict] = None

        # Setup logging
        self._setup_logging()

        # Load configuration
        self._load_config()

        # Initialize scheduler
        self._init_scheduler()

        # Setup signal handlers for graceful shutdown
        self._setup_signal_handlers()

    def _setup_logging(self):
        """Setup logging configuration."""
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
            handlers=[logging.StreamHandler(sys.stdout)],
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info("JobIngestor Scheduler initializing...")

    def _load_config(self):
        """Load configuration from YAML file."""
        try:
            self.config = load_config(self.config_path)
            if not self.config:
                raise ValueError("Empty configuration")

            self.logger.info(f"Loaded configuration from {self.config_path}")

            # Get scheduler config with defaults
            scheduler_config = self.config.get("scheduler", {})
            self.scheduler_enabled = scheduler_config.get("enabled", True)
            self.run_on_startup = scheduler_config.get("run_on_startup", False)
            self.timezone = scheduler_config.get("timezone", "UTC")

            # Get scheduling parameters
            self.interval_config = scheduler_config.get("interval", {})
            self.cron_config = scheduler_config.get("cron", {})

            if not self.scheduler_enabled:
                self.logger.warning("Scheduler is disabled in configuration")

        except Exception as e:
            self.logger.error(f"Failed to load configuration: {e}")
            raise

    def _init_scheduler(self):
        """Initialize APScheduler."""
        try:
            # Create scheduler with timezone support
            self.scheduler = BlockingScheduler(timezone=self.timezone)

            # Add job execution listener for logging
            self.scheduler.add_listener(
                self._job_executed_listener, EVENT_JOB_EXECUTED | EVENT_JOB_ERROR
            )

            # Add the scraping job based on configuration
            if self.cron_config and self.cron_config.get("expression"):
                # Cron-based scheduling
                cron_expr = self.cron_config["expression"]
                trigger = CronTrigger.from_crontab(cron_expr, timezone=self.timezone)
                self.scheduler.add_job(
                    self._run_scrape_job,
                    trigger=trigger,
                    id="jobup_scraper",
                    name="JobUp Scraper",
                    max_instances=1,  # Prevent concurrent runs
                    replace_existing=True,
                )
                self.logger.info(
                    f"Scheduled job with cron expression: {cron_expr} (timezone: {self.timezone})"
                )

            elif self.interval_config:
                # Interval-based scheduling
                hours = self.interval_config.get("hours", 0)
                minutes = self.interval_config.get("minutes", 0)

                if hours == 0 and minutes == 0:
                    # Default to 6 hours if not specified
                    hours = 6
                    self.logger.warning(
                        "No interval specified, using default of 6 hours"
                    )

                trigger = IntervalTrigger(
                    hours=hours, minutes=minutes, timezone=self.timezone
                )
                self.scheduler.add_job(
                    self._run_scrape_job,
                    trigger=trigger,
                    id="jobup_scraper",
                    name="JobUp Scraper",
                    max_instances=1,
                    replace_existing=True,
                )

                interval_desc = []
                if hours > 0:
                    interval_desc.append(f"{hours} hour{'s' if hours > 1 else ''}")
                if minutes > 0:
                    interval_desc.append(
                        f"{minutes} minute{'s' if minutes > 1 else ''}"
                    )

                self.logger.info(
                    f"Scheduled job to run every {' '.join(interval_desc)} (timezone: {self.timezone})"
                )
            else:
                # Default to 6-hour interval
                self.logger.warning(
                    "No scheduling configuration found, using default 6-hour interval"
                )
                trigger = IntervalTrigger(hours=6, timezone=self.timezone)
                self.scheduler.add_job(
                    self._run_scrape_job,
                    trigger=trigger,
                    id="jobup_scraper",
                    name="JobUp Scraper",
                    max_instances=1,
                    replace_existing=True,
                )
                self.logger.info("Scheduled job to run every 6 hours (default)")

            self.logger.info("Scheduler initialized successfully")

        except Exception as e:
            self.logger.error(f"Failed to initialize scheduler: {e}")
            raise

    def _job_executed_listener(self, event):
        """Listener for job execution events."""
        if event.exception:
            self.logger.error(f"Job execution failed: {event.exception}")
            self.last_run_status = "failed"
        else:
            self.logger.info("Job execution completed successfully")
            self.last_run_status = "success"

    def _run_scrape_job(self):
        """Execute the scraping job."""
        try:
            self.logger.info("=" * 70)
            self.logger.info("Starting scheduled scraping job")
            self.logger.info("=" * 70)

            start_time = datetime.now()
            self.last_run_time = start_time

            # Create orchestrator instance
            orchestrator = JobUpOrchestrator(
                config_path=self.config_path, output_dir="scraped_data"
            )

            # Get scraping parameters from config
            scraper_config = self.config.get("scraper", {})
            delay = scraper_config.get("delay_between_requests", 1.0)
            retries = scraper_config.get("max_retries", 3)

            # Get upload parameters from config
            upload_config = self.config.get("jobtracker_upload", {})
            enable_upload = upload_config.get("enabled", True)
            behavior = upload_config.get("behavior", {})
            skip_existing = behavior.get("skip_existing", False)
            update_existing = behavior.get("update_existing", True)

            # Run the complete scraping process
            summary = orchestrator.run_complete_scrape(
                delay_between_requests=delay,
                max_retries=retries,
                enable_upload=enable_upload,
                skip_existing_jobs=skip_existing,
                update_existing_jobs=update_existing,
            )

            self.last_run_summary = summary

            # Calculate duration
            end_time = datetime.now()
            duration = end_time - start_time

            self.logger.info("=" * 70)
            self.logger.info(f"Scraping job completed in {duration}")
            self.logger.info(
                f"Jobs scraped: {summary.get('detail_scraping', {}).get('successful', 0)}"
            )

            # Log upload results if available
            if "jobtracker_upload" in summary:
                upload_summary = summary["jobtracker_upload"].get("summary", {})
                self.logger.info(
                    f"Jobs uploaded: {upload_summary.get('jobs_created', 0)} created, "
                    f"{upload_summary.get('jobs_updated', 0)} updated"
                )

            self.logger.info("=" * 70)

        except Exception as e:
            self.logger.error(f"Error during scraping job: {e}", exc_info=True)
            self.last_run_status = "failed"
            raise

    def _setup_signal_handlers(self):
        """Setup signal handlers for graceful shutdown."""
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully."""
        self.logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.stop()

    def start(self):
        """Start the scheduler."""
        if not self.scheduler_enabled:
            self.logger.error("Scheduler is disabled in configuration. Exiting.")
            return

        try:
            self.running = True

            # Run immediately on startup if configured
            if self.run_on_startup:
                self.logger.info("Running initial scrape job on startup...")
                try:
                    self._run_scrape_job()
                except Exception as e:
                    self.logger.error(f"Initial scrape job failed: {e}")
                    # Continue with scheduling even if initial run fails

            # Print next run time
            jobs = self.scheduler.get_jobs()
            if jobs:
                # Get next run time from the job trigger
                job = jobs[0]
                try:
                    next_run = job.next_run_time
                    self.logger.info(f"Next scheduled run: {next_run}")
                except AttributeError:
                    # Fallback if next_run_time is not available
                    self.logger.info("Scheduler started (next run time not available)")
            else:
                self.logger.info("Scheduler started (no jobs scheduled)")
            self.logger.info("Press Ctrl+C to stop.")

            # Start the scheduler (blocking call)
            self.scheduler.start()

        except (KeyboardInterrupt, SystemExit):
            self.logger.info("Scheduler stopped by user")
        except Exception as e:
            self.logger.error(f"Scheduler error: {e}", exc_info=True)
            raise
        finally:
            self.stop()

    def stop(self):
        """Stop the scheduler."""
        if self.scheduler and self.scheduler.running:
            self.logger.info("Stopping scheduler...")
            self.scheduler.shutdown(wait=True)
            self.logger.info("Scheduler stopped")
        self.running = False

    def get_status(self) -> dict:
        """Get current scheduler status."""
        status = {
            "running": self.running,
            "scheduler_enabled": self.scheduler_enabled,
            "timezone": self.timezone,
            "last_run_time": (
                self.last_run_time.isoformat() if self.last_run_time else None
            ),
            "last_run_status": self.last_run_status,
        }

        if self.scheduler and self.scheduler.running:
            jobs = self.scheduler.get_jobs()
            if jobs:
                next_run = jobs[0].next_run_time
                status["next_run_time"] = next_run.isoformat() if next_run else None

        if self.last_run_summary:
            detail_stats = self.last_run_summary.get("detail_scraping", {})
            status["last_run_summary"] = {
                "successful": detail_stats.get("successful", 0),
                "failed": detail_stats.get("failed", 0),
                "total": detail_stats.get("total", 0),
            }

        return status


def main():
    """Main function to run the scheduler."""
    import argparse

    parser = argparse.ArgumentParser(description="JobUp Ingestor Scheduler Service")
    parser.add_argument(
        "--config",
        "-c",
        default="config.yml",
        help="Configuration file path (default: config.yml)",
    )

    args = parser.parse_args()

    try:
        # Create and start the scheduler
        scheduler = JobIngestorScheduler(config_path=args.config)
        scheduler.start()

    except KeyboardInterrupt:
        print("\nScheduler stopped by user")
        sys.exit(0)
    except Exception as e:
        print(f"\nFatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
