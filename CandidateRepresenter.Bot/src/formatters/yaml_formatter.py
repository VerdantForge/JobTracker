"""YAML formatter for interview question examples."""

import yaml

from ..clients.jobtracker_client import InterviewContextDto, UserDto


class YamlFormatter:
    """Format interview contexts and user profile as YAML."""

    @staticmethod
    def format_interview_examples(
        user: UserDto,
        contexts: list[InterviewContextDto],
    ) -> str:
        """Format user profile and interview contexts as YAML.

        Args:
            user: User data with profile information
            contexts: List of interview contexts with questions

        Returns:
            YAML-formatted string with user profile and interview examples
        """
        # Build the data structure
        data = {
            "user_profile": {
                "career_ambitions": user.profile_career_ambitions or "",
                "values": user.profile_values or "",
                "skills_and_strengths": user.profile_skills_and_strengths or "",
                "industries_and_roles": user.profile_industries_and_roles or "",
            },
            "interview_examples": [],
        }

        # Build interview examples from contexts
        for context in contexts:
            # Filter to only human-generated questions (GeneratedBy = 0)
            human_questions = [q for q in context.questions if q.generated_by == 0]

            # Skip contexts with no human-generated questions
            if not human_questions:
                continue

            example = {}

            # Add company info if available
            if context.company:
                example["company"] = {
                    "name": context.company.name,
                    "description": context.company.description or "",
                }
            elif context.job_posting and context.job_posting.company:
                # Fallback to company from job posting
                example["company"] = {
                    "name": context.job_posting.company.name,
                    "description": context.job_posting.company.description or "",
                }

            # Add job posting info if available
            if context.job_posting:
                example["job_posting"] = {
                    "title": context.job_posting.title,
                    "description": context.job_posting.description,
                }

            # Add questions and answers
            example["questions"] = [
                {
                    "question": q.question,
                    "answer": q.answer,
                }
                for q in human_questions
            ]

            data["interview_examples"].append(example)

        # Convert to YAML with multiline strings for readability
        return yaml.dump(
            data,
            default_flow_style=False,
            allow_unicode=True,
            sort_keys=False,
            width=float("inf"),  # Prevent line wrapping
        )
