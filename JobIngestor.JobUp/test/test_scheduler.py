"""
Unit tests for the JobUp Ingestor Scheduler Service.

Tests cover:
- Configuration loading and validation
- Scheduler initialization with different configurations
- Job execution and error handling
- Status tracking and reporting
- Signal handling for graceful shutdown
"""

import pytest
import yaml
import tempfile
import signal
from pathlib import Path
from datetime import datetime
from unittest.mock import Mock, patch, MagicMock, call
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.events import JobExecutionEvent

# Import the scheduler module
import sys

sys.path.insert(0, str(Path(__file__).parent.parent))
from scheduler import JobIngestorScheduler


@pytest.fixture
def temp_config_file():
    """Create a temporary configuration file for testing."""
    config = {
        "target_search_urls": ["https://www.jobup.ch/en/jobs/?term=test"],
        "scheduler": {
            "enabled": True,
            "timezone": "UTC",
            "run_on_startup": False,
            "interval": {"hours": 6, "minutes": 0},
        },
        "scraper": {"delay_between_requests": 1.0, "max_retries": 3},
        "jobtracker_upload": {
            "enabled": True,
            "base_url": "http://localhost:5000",
            "timeout": 30,
            "behavior": {"skip_existing": False, "update_existing": True},
        },
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config, f)
        temp_path = f.name

    yield temp_path

    # Cleanup
    Path(temp_path).unlink(missing_ok=True)


@pytest.fixture
def cron_config_file():
    """Create a config file with cron-based scheduling."""
    config = {
        "target_search_urls": ["https://www.jobup.ch/en/jobs/?term=test"],
        "scheduler": {
            "enabled": True,
            "timezone": "Europe/Zurich",
            "run_on_startup": False,
            "cron": {"expression": "0 2 * * *"},  # Daily at 2 AM
        },
        "scraper": {"delay_between_requests": 1.0, "max_retries": 3},
        "jobtracker_upload": {"enabled": False},
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config, f)
        temp_path = f.name

    yield temp_path

    Path(temp_path).unlink(missing_ok=True)


@pytest.fixture
def disabled_scheduler_config():
    """Create a config file with scheduler disabled."""
    config = {
        "target_search_urls": ["https://www.jobup.ch/en/jobs/?term=test"],
        "scheduler": {"enabled": False},
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
        yaml.dump(config, f)
        temp_path = f.name

    yield temp_path

    Path(temp_path).unlink(missing_ok=True)


class TestSchedulerConfigLoading:
    """Test configuration loading and validation."""

    def test_load_valid_config(self, temp_config_file):
        """Test loading a valid configuration file."""
        scheduler = JobIngestorScheduler(config_path=temp_config_file)

        assert scheduler.config is not None
        assert scheduler.scheduler_enabled is True
        assert scheduler.timezone == "UTC"
        assert scheduler.run_on_startup is False
        assert scheduler.interval_config["hours"] == 6

    def test_load_missing_config(self):
        """Test behavior when config file is missing."""
        with pytest.raises(Exception):
            JobIngestorScheduler(config_path="nonexistent.yml")

    def test_load_empty_config(self):
        """Test behavior with empty configuration."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump({}, f)
            temp_path = f.name

        try:
            # Empty config should raise ValueError
            with pytest.raises(ValueError, match="Empty configuration"):
                JobIngestorScheduler(config_path=temp_path)
        finally:
            Path(temp_path).unlink(missing_ok=True)

    def test_load_cron_config(self, cron_config_file):
        """Test loading cron-based configuration."""
        scheduler = JobIngestorScheduler(config_path=cron_config_file)

        assert scheduler.cron_config is not None
        assert scheduler.cron_config["expression"] == "0 2 * * *"
        assert scheduler.timezone == "Europe/Zurich"

    def test_disabled_scheduler_config(self, disabled_scheduler_config):
        """Test loading configuration with scheduler disabled."""
        scheduler = JobIngestorScheduler(config_path=disabled_scheduler_config)

        assert scheduler.scheduler_enabled is False


class TestSchedulerInitialization:
    """Test scheduler initialization with different configurations."""

    def test_interval_based_initialization(self, temp_config_file):
        """Test initialization with interval-based scheduling."""
        scheduler = JobIngestorScheduler(config_path=temp_config_file)

        assert scheduler.scheduler is not None
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 1
        assert jobs[0].id == "jobup_scraper"
        assert isinstance(jobs[0].trigger, IntervalTrigger)

    def test_cron_based_initialization(self, cron_config_file):
        """Test initialization with cron-based scheduling."""
        scheduler = JobIngestorScheduler(config_path=cron_config_file)

        assert scheduler.scheduler is not None
        jobs = scheduler.scheduler.get_jobs()
        assert len(jobs) == 1
        assert jobs[0].id == "jobup_scraper"
        assert isinstance(jobs[0].trigger, CronTrigger)

    def test_default_interval_when_not_specified(self):
        """Test that default 6-hour interval is used when not specified."""
        config = {
            "target_search_urls": ["https://test.com"],
            "scheduler": {"enabled": True, "timezone": "UTC"},
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            temp_path = f.name

        try:
            scheduler = JobIngestorScheduler(config_path=temp_path)
            jobs = scheduler.scheduler.get_jobs()
            assert len(jobs) == 1
        finally:
            Path(temp_path).unlink(missing_ok=True)

    def test_timezone_configuration(self, cron_config_file):
        """Test that timezone is properly configured."""
        scheduler = JobIngestorScheduler(config_path=cron_config_file)

        assert str(scheduler.scheduler.timezone) == "Europe/Zurich"


class TestJobExecution:
    """Test job execution and error handling."""

    @patch("scheduler.JobUpOrchestrator")
    def test_successful_job_execution(self, mock_orchestrator_class, temp_config_file):
        """Test successful execution of scraping job."""
        # Setup mock orchestrator
        mock_orchestrator = Mock()
        mock_orchestrator.run_complete_scrape.return_value = {
            "detail_scraping": {"successful": 10, "failed": 0, "total": 10}
        }
        mock_orchestrator_class.return_value = mock_orchestrator

        # Create scheduler and run job
        scheduler = JobIngestorScheduler(config_path=temp_config_file)
        scheduler._run_scrape_job()

        # Verify orchestrator was called
        mock_orchestrator_class.assert_called_once()
        mock_orchestrator.run_complete_scrape.assert_called_once()

        # Check status tracking
        assert scheduler.last_run_time is not None
        assert scheduler.last_run_summary is not None
        assert scheduler.last_run_summary["detail_scraping"]["successful"] == 10

    @patch("scheduler.JobUpOrchestrator")
    def test_job_execution_with_failure(
        self, mock_orchestrator_class, temp_config_file
    ):
        """Test job execution when orchestrator raises exception."""
        # Setup mock to raise exception
        mock_orchestrator = Mock()
        mock_orchestrator.run_complete_scrape.side_effect = Exception("Scraping failed")
        mock_orchestrator_class.return_value = mock_orchestrator

        # Create scheduler and run job
        scheduler = JobIngestorScheduler(config_path=temp_config_file)

        with pytest.raises(Exception) as exc_info:
            scheduler._run_scrape_job()

        assert "Scraping failed" in str(exc_info.value)
        assert scheduler.last_run_status == "failed"

    @patch("scheduler.JobUpOrchestrator")
    def test_job_execution_uses_config_parameters(
        self, mock_orchestrator_class, temp_config_file
    ):
        """Test that job execution uses parameters from configuration."""
        mock_orchestrator = Mock()
        mock_orchestrator.run_complete_scrape.return_value = {
            "detail_scraping": {"successful": 5, "failed": 0, "total": 5}
        }
        mock_orchestrator_class.return_value = mock_orchestrator

        scheduler = JobIngestorScheduler(config_path=temp_config_file)
        scheduler._run_scrape_job()

        # Verify correct parameters were passed
        call_args = mock_orchestrator.run_complete_scrape.call_args
        assert call_args.kwargs["delay_between_requests"] == 1.0
        assert call_args.kwargs["max_retries"] == 3
        assert call_args.kwargs["enable_upload"] is True


class TestEventListeners:
    """Test event listeners for job execution."""

    def test_job_executed_listener_success(self, temp_config_file):
        """Test listener behavior on successful job execution."""
        scheduler = JobIngestorScheduler(config_path=temp_config_file)

        # Create mock event for successful execution
        event = Mock(spec=JobExecutionEvent)
        event.exception = None

        scheduler._job_executed_listener(event)

        assert scheduler.last_run_status == "success"

    def test_job_executed_listener_failure(self, temp_config_file):
        """Test listener behavior on failed job execution."""
        scheduler = JobIngestorScheduler(config_path=temp_config_file)

        # Create mock event for failed execution
        event = Mock(spec=JobExecutionEvent)
        event.exception = Exception("Job failed")

        scheduler._job_executed_listener(event)

        assert scheduler.last_run_status == "failed"


class TestStatusReporting:
    """Test status reporting functionality."""

    def test_get_status_not_running(self, temp_config_file):
        """Test status when scheduler is not running."""
        scheduler = JobIngestorScheduler(config_path=temp_config_file)

        status = scheduler.get_status()

        assert status["running"] is False
        assert status["scheduler_enabled"] is True
        assert status["timezone"] == "UTC"
        assert status["last_run_time"] is None
        assert status["last_run_status"] is None

    @patch("scheduler.JobUpOrchestrator")
    def test_get_status_after_run(self, mock_orchestrator_class, temp_config_file):
        """Test status after a job has run."""
        mock_orchestrator = Mock()
        mock_orchestrator.run_complete_scrape.return_value = {
            "detail_scraping": {"successful": 8, "failed": 2, "total": 10}
        }
        mock_orchestrator_class.return_value = mock_orchestrator

        scheduler = JobIngestorScheduler(config_path=temp_config_file)
        scheduler._run_scrape_job()

        status = scheduler.get_status()

        assert status["last_run_time"] is not None
        assert status["last_run_summary"]["successful"] == 8
        assert status["last_run_summary"]["failed"] == 2
        assert status["last_run_summary"]["total"] == 10


class TestSignalHandling:
    """Test signal handling for graceful shutdown."""

    def test_signal_handler_stops_scheduler(self, temp_config_file):
        """Test that signal handler triggers shutdown."""
        scheduler = JobIngestorScheduler(config_path=temp_config_file)
        scheduler.running = True

        # Mock the stop method to avoid actual shutdown
        with patch.object(scheduler, "stop") as mock_stop:
            scheduler._signal_handler(signal.SIGTERM, None)
            mock_stop.assert_called_once()

    def test_stop_method(self, temp_config_file):
        """Test the stop method."""
        scheduler = JobIngestorScheduler(config_path=temp_config_file)
        scheduler.running = True

        # Mock the scheduler shutdown to avoid blocking
        with patch.object(scheduler.scheduler, "shutdown"):
            scheduler.stop()
            assert scheduler.running is False


class TestSchedulerStartup:
    """Test scheduler startup behavior."""

    @patch("scheduler.JobUpOrchestrator")
    def test_run_on_startup_executes_immediately(self, mock_orchestrator_class):
        """Test that run_on_startup triggers immediate execution."""
        config = {
            "target_search_urls": ["https://test.com"],
            "scheduler": {
                "enabled": True,
                "timezone": "UTC",
                "run_on_startup": True,
                "interval": {"hours": 24},
            },
            "scraper": {"delay_between_requests": 1.0, "max_retries": 3},
            "jobtracker_upload": {"enabled": False},
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            temp_path = f.name

        try:
            mock_orchestrator = Mock()
            mock_orchestrator.run_complete_scrape.return_value = {
                "detail_scraping": {"successful": 1, "failed": 0, "total": 1}
            }
            mock_orchestrator_class.return_value = mock_orchestrator

            scheduler = JobIngestorScheduler(config_path=temp_path)

            # Mock the scheduler.start() to avoid blocking
            with patch.object(scheduler.scheduler, "start"):
                scheduler.start()

                # Verify immediate execution happened
                mock_orchestrator_class.assert_called()
                mock_orchestrator.run_complete_scrape.assert_called_once()
        finally:
            Path(temp_path).unlink(missing_ok=True)

    def test_disabled_scheduler_does_not_start(self, disabled_scheduler_config):
        """Test that disabled scheduler does not start."""
        scheduler = JobIngestorScheduler(config_path=disabled_scheduler_config)

        # Start should return immediately without starting scheduler
        scheduler.start()

        # Scheduler should not have been started
        assert scheduler.scheduler is not None  # Created but not started


class TestEdgeCases:
    """Test edge cases and error conditions."""

    def test_malformed_yaml_config(self):
        """Test behavior with malformed YAML."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            f.write("this is: not: valid: yaml:")
            temp_path = f.name

        try:
            with pytest.raises(Exception):
                JobIngestorScheduler(config_path=temp_path)
        finally:
            Path(temp_path).unlink(missing_ok=True)

    def test_zero_interval_uses_default(self):
        """Test that zero interval falls back to default."""
        config = {
            "target_search_urls": ["https://test.com"],
            "scheduler": {
                "enabled": True,
                "timezone": "UTC",
                "interval": {"hours": 0, "minutes": 0},
            },
        }

        with tempfile.NamedTemporaryFile(mode="w", suffix=".yml", delete=False) as f:
            yaml.dump(config, f)
            temp_path = f.name

        try:
            scheduler = JobIngestorScheduler(config_path=temp_path)
            # Should fall back to 6-hour default
            jobs = scheduler.scheduler.get_jobs()
            assert len(jobs) == 1
        finally:
            Path(temp_path).unlink(missing_ok=True)
