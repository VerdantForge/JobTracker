"""JobApplier.Bot server - RabbitMQ consumer for job application assignments."""

import logging
import sys

from src.config import settings
from src.messaging.consumer import ApplicationConsumer


def setup_logging():
    """Configure logging for the application."""
    logging.basicConfig(
        level=getattr(logging, settings.log_level.upper(), logging.INFO),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )


def main():
    """Main entry point for the JobApplier.Bot server."""
    setup_logging()
    logger = logging.getLogger(__name__)

    logger.info("=" * 60)
    logger.info("JobApplier.Bot Server")
    logger.info("=" * 60)
    logger.info(f"RabbitMQ Host: {settings.rabbitmq_host}:{settings.rabbitmq_port}")
    logger.info(f"RabbitMQ Queue: {settings.rabbitmq_queue}")
    logger.info(f"JobTracker API: {settings.jobtracker_api_url}")
    logger.info(f"CandidateRepresenter.Bot: {settings.candidate_representer_url}")
    logger.info(f"Temp Resume Directory: {settings.temp_resume_dir}")
    logger.info("=" * 60)

    # Create and start consumer
    consumer = ApplicationConsumer()

    try:
        consumer.start()
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
