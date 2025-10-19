"""RabbitMQ consumer for job application assignment messages."""

import asyncio
import json
import logging
import signal
from typing import Callable

import pika
from pika.adapters.asyncio_connection import AsyncioConnection
from pika.channel import Channel
from pika.spec import Basic, BasicProperties

from ..config import settings
from ..handlers.application_handler import ApplicationHandler
from .message_models import JobApplicationAssignedMessage

logger = logging.getLogger(__name__)


class ApplicationConsumer:
    """
    RabbitMQ consumer for job application assignments.

    This consumer:
    - Connects to RabbitMQ queue
    - Deserializes messages
    - Delegates to application handler
    - Implements error handling and retry logic
    - Supports graceful shutdown
    """

    def __init__(self):
        """Initialize the consumer."""
        self.connection: AsyncioConnection | None = None
        self.channel: Channel | None = None
        self.handler = ApplicationHandler()
        self.should_stop = False

        # Setup connection parameters
        self.connection_params = pika.ConnectionParameters(
            host=settings.rabbitmq_host,
            port=settings.rabbitmq_port,
            credentials=pika.PlainCredentials(
                settings.rabbitmq_username, settings.rabbitmq_password
            ),
            heartbeat=600,
            blocked_connection_timeout=300,
        )

    def start(self) -> None:
        """
        Start the consumer.

        This will block until stop() is called or an unrecoverable error occurs.
        """
        logger.info("Starting RabbitMQ consumer...")

        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)

        # Start the asyncio event loop
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)

        try:
            loop.run_until_complete(self._connect_and_consume())
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        except Exception as e:
            logger.error(f"Consumer error: {e}", exc_info=True)
        finally:
            logger.info("Shutting down consumer...")
            if self.connection and not self.connection.is_closed:
                self.connection.close()
            loop.close()
            logger.info("Consumer shutdown complete")

    def stop(self) -> None:
        """Stop the consumer gracefully."""
        logger.info("Stop requested")
        self.should_stop = True
        if self.connection and not self.connection.is_closed:
            self.connection.close()

    def _signal_handler(self, signum, frame):
        """Handle shutdown signals."""
        logger.info(f"Received signal {signum}")
        self.stop()

    async def _connect_and_consume(self) -> None:
        """Connect to RabbitMQ and start consuming messages."""
        while not self.should_stop:
            try:
                logger.info(
                    f"Connecting to RabbitMQ at {settings.rabbitmq_host}:{settings.rabbitmq_port}"
                )

                # Create connection
                connection = pika.BlockingConnection(self.connection_params)
                channel = connection.channel()

                # Declare queue (idempotent)
                channel.queue_declare(
                    queue=settings.rabbitmq_queue, durable=True, exclusive=False
                )

                # Set QoS - only process one message at a time
                channel.basic_qos(prefetch_count=settings.rabbitmq_prefetch_count)

                logger.info(
                    f"Connected to RabbitMQ, listening on queue: {settings.rabbitmq_queue}"
                )

                # Start consuming
                channel.basic_consume(
                    queue=settings.rabbitmq_queue,
                    on_message_callback=self._on_message,
                    auto_ack=False,
                )

                logger.info("Waiting for messages. Press CTRL+C to exit.")
                channel.start_consuming()

            except pika.exceptions.AMQPConnectionError as e:
                if not self.should_stop:
                    logger.error(
                        f"Connection to RabbitMQ failed: {e}. Retrying in 5s..."
                    )
                    await asyncio.sleep(5)
            except Exception as e:
                logger.error(f"Unexpected error in consumer loop: {e}", exc_info=True)
                if not self.should_stop:
                    await asyncio.sleep(5)

    def _on_message(
        self,
        channel: Channel,
        method: Basic.Deliver,
        properties: BasicProperties,
        body: bytes,
    ) -> None:
        """
        Callback when a message is received.

        Args:
            channel: The channel object
            method: Delivery method with routing info
            properties: Message properties
            body: Message body
        """
        try:
            # Deserialize message
            message_dict = json.loads(body.decode("utf-8"))
            logger.info(f"Received message: {message_dict}")

            message = JobApplicationAssignedMessage.model_validate(message_dict)
            logger.info(
                f"Processing job application assignment: {message.job_application_id}"
            )

            # Process message in event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(
                    self.handler.handle_application_assigned(message)
                )
                # Acknowledge message on success
                channel.basic_ack(delivery_tag=method.delivery_tag)
                logger.info(
                    f"Successfully processed and acknowledged message for application {message.job_application_id}"
                )
            finally:
                loop.close()

        except json.JSONDecodeError as e:
            logger.error(f"Failed to decode message JSON: {e}")
            # Reject and don't requeue - bad message format
            channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)

        except Exception as e:
            logger.error(f"Error processing message: {e}", exc_info=True)
            # Reject and requeue - processing error, might succeed on retry
            channel.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
