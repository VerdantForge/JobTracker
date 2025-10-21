"""Handler for processing job application assignment messages."""

import logging
from pathlib import Path
from uuid import UUID

from ..clients.jobtracker_client import JobTrackerClient
from ..config import settings
from ..messaging.message_models import JobApplicationAssignedMessage
from main import apply_to_job_with_candidate_bot

logger = logging.getLogger(__name__)


class ApplicationHandler:
    """Handler for processing job application assignments."""

    def __init__(self):
        """Initialize the application handler."""
        self.jobtracker_client = JobTrackerClient()

    async def handle_application_assigned(
        self, message: JobApplicationAssignedMessage
    ) -> None:
        """
        Process a job application assignment message.

        Flow:
        1. Update status to Preparing
        2. Fetch application data from JobTracker
        3. Download resume
        4. Execute application bot
        5. Update status (Submitted on success, Preparing + reassign on failure)
        6. Cleanup temp files

        Args:
            message: The job application assigned message

        Raises:
            Exception: Any exception during processing (will be caught by consumer)
        """
        app_id = message.job_application_id
        logger.info(f"Processing job application assignment: {app_id}")

        resume_path: Path | None = None

        try:
            async with self.jobtracker_client as client:
                # Step 1: Update status to Preparing
                logger.info(f"Updating status to Preparing for application {app_id}")
                await client.update_status(app_id, status=1)  # 1 = Preparing

                # Step 2: Fetch application data
                logger.info(f"Fetching application data for {app_id}")
                application = await client.get_job_application(app_id)

                # Validate required data
                if not application.job_posting:
                    raise ValueError("Job posting data not loaded with application")

                if not application.job_posting.application_link:
                    error_msg = "Job posting has no application link"
                    logger.error(error_msg)
                    await self._reassign_to_human(
                        client, app_id, application.applicant_user_id, error_msg
                    )
                    return

                if not application.applicant_user:
                    raise ValueError("Applicant user data not loaded with application")

                if not application.resume_id:
                    error_msg = "No resume associated with application"
                    logger.error(error_msg)
                    await self._reassign_to_human(
                        client, app_id, application.applicant_user_id, error_msg
                    )
                    return

                # Step 3: Download resume
                logger.info(f"Downloading resume {application.resume_id}")
                resume_filename = f"{app_id}_{application.resume_id}.pdf"
                resume_path = settings.temp_resume_path / resume_filename

                await client.download_resume(application.resume_id, resume_path)

                # Step 4: Prepare applicant details
                applicant_details = self._extract_applicant_details(application)

                # Get application type name
                application_type_name = self._get_application_type_name(
                    application.job_posting.application_type
                )

                logger.info(
                    f"Starting application bot for {app_id} at {application.job_posting.application_link}"
                )

            # Step 5: Execute application bot (outside client context for long-running operation)
            # Note: apply_to_job_with_candidate_bot is now async
            history = await apply_to_job_with_candidate_bot(
                start_url=application.job_posting.application_link,
                job_application_id=str(app_id),
                job_application_type=application_type_name,
                applicant_details=applicant_details,
                cv_path=resume_path,
                motivation_letter_path=resume_path,  # Use CV for now, will be updated later
                candidate_representer_url=settings.candidate_representer_url,
            )

            logger.info(f"Application bot completed for {app_id}")

            # Step 6: Check success status and update accordingly
            success_status = history.is_successful()

            async with self.jobtracker_client as client:
                if success_status is True:
                    # Step 6a: Update status to Submitted on success
                    logger.info(
                        f"Updating status to Submitted for application {app_id}"
                    )
                    await client.update_status(app_id, status=2)  # 2 = Submitted
                    await client.add_note(
                        app_id, "Application submitted successfully by AI bot"
                    )
                    logger.info(f"Successfully processed application {app_id}")
                elif success_status is False:
                    # Step 6b: Bot completed but failed - reassign to human
                    error_msg = "Bot completed but failed to submit application"
                    logger.warning(f"{error_msg} for application {app_id}")
                    await self._reassign_to_human(
                        client, app_id, application.applicant_user_id, error_msg
                    )
                    return
                else:  # success_status is None
                    # Step 6c: Bot didn't complete - reassign to human
                    error_msg = "Bot did not complete the application process"
                    logger.warning(f"{error_msg} for application {app_id}")
                    await self._reassign_to_human(
                        client, app_id, application.applicant_user_id, error_msg
                    )
                    return

        except Exception as e:
            # Step 6b: On failure, reassign to human
            logger.error(f"Error processing application {app_id}: {e}", exc_info=True)

            try:
                async with self.jobtracker_client as client:
                    # Fetch applicant user ID if not already available
                    if "application" in locals():
                        applicant_user_id = application.applicant_user_id
                    else:
                        app_data = await client.get_job_application(app_id)
                        applicant_user_id = app_data.applicant_user_id

                    await self._reassign_to_human(
                        client, app_id, applicant_user_id, f"Bot error: {str(e)}"
                    )
            except Exception as reassign_error:
                logger.error(
                    f"Failed to reassign application {app_id}: {reassign_error}",
                    exc_info=True,
                )
                # Re-raise original exception
                raise e

        finally:
            # Step 7: Cleanup temp files
            if resume_path and resume_path.exists() and settings.cleanup_temp_files:
                try:
                    resume_path.unlink()
                    logger.info(f"Cleaned up temporary resume file: {resume_path}")
                except Exception as cleanup_error:
                    logger.warning(
                        f"Failed to cleanup resume file {resume_path}: {cleanup_error}"
                    )

    async def _reassign_to_human(
        self,
        client: JobTrackerClient,
        app_id: UUID,
        applicant_user_id: UUID,
        reason: str,
    ) -> None:
        """
        Reassign application to human applicant with a note.

        Args:
            client: JobTracker client instance
            app_id: Application ID
            applicant_user_id: User ID to assign to
            reason: Reason for reassignment
        """
        logger.info(f"Reassigning application {app_id} to human: {reason}")
        await client.update_status(app_id, status=1)  # Back to Preparing
        await client.assign_application(app_id, applicant_user_id)
        await client.add_note(
            app_id, f"Reassigned to applicant - AI bot could not complete: {reason}"
        )
        logger.info(f"Successfully reassigned application {app_id}")

    def _extract_applicant_details(self, application) -> dict:
        """
        Extract applicant details from the application for the bot.

        Args:
            application: JobApplicationDto with loaded applicant user

        Returns:
            Dictionary with applicant details
        """
        user = application.applicant_user
        details = {
            "name": user.display_name,
            # Additional fields can be extracted from user profile fields
        }

        # Parse profile fields if available
        if user.profile_values:
            details["profile_values"] = user.profile_values

        if user.profile_skills_and_strengths:
            details["skills"] = user.profile_skills_and_strengths

        if user.profile_industries_and_roles:
            details["industries_and_roles"] = user.profile_industries_and_roles

        if user.profile_career_ambitions:
            details["career_ambitions"] = user.profile_career_ambitions

        return details

    def _get_application_type_name(self, application_type: int | None) -> str:
        """
        Convert application type enum to string name.

        Args:
            application_type: Application type code (0-3)

        Returns:
            String name of application type
        """
        type_mapping = {
            0: "LinkedIn EasyApply",
            1: "External Portal",
            2: "Internal ATS",
            3: "Generic Form",
        }
        return type_mapping.get(application_type or 3, "Generic Form")
