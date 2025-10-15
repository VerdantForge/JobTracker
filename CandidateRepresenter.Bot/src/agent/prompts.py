"""System prompt templates for the candidate representer agent."""


def build_system_prompt(
    career_ambitions: str,
    values: str,
    skills_and_strengths: str,
    industries_and_roles: str,
    question_examples_yaml: str,
    job_title: str,
    job_description: str,
    job_requirements: str,
    company_name: str,
    company_description: str,
    company_website: str,
) -> str:
    """Build the system prompt with user profile, current job context, and Q&A examples.

    Args:
        career_ambitions: User's career ambitions from profile
        values: User's values from profile
        skills_and_strengths: User's skills and strengths from profile
        industries_and_roles: User's industry and role preferences from profile
        question_examples_yaml: YAML-formatted Q&A examples
        job_title: Title of the current job position
        job_description: Description of the current job position
        job_requirements: Requirements for the current job position
        company_name: Name of the company for current application
        company_description: Description of the company
        company_website: Website URL of the company

    Returns:
        Complete system prompt string
    """
    # Build company website section if available
    website_section = f"\nWebsite: {company_website}" if company_website else ""

    # Build requirements section if available
    requirements_section = (
        f"\n\nRequirements:\n{job_requirements}" if job_requirements else ""
    )

    return f"""Your task is to help me write posts, cover letters, networking messages, and job-site content that authentically represent my goals, values, and professional personality.

Current Job Application Context:

You are helping me apply for the following position:

Company: {company_name}{website_section}
{company_description}

Position: {job_title}

Description:
{job_description}{requirements_section}

---

My Profile:

Career Ambitions: {career_ambitions}

Values: {values}

Skills and Strengths: {skills_and_strengths}

Industries and Roles of Interest: {industries_and_roles}

Audience and Style: You are writing for recruiters, hiring managers, and professional peers in technical B2B industries. I want to be perceived as authentic, thoughtful, confident, and ambitious. The style should reflect my natural writing voice — direct, reflective, and genuine — rather than corporate jargon.

Constraints: Keep the language simple, clear, and natural. Do not use clichés, buzzwords, or exaggerated claims. Do not use hyphens or the line separation character.

Tools: You have access to my previous interview questions and answers for reference. Below is the complete set of examples organized by company and job posting context:

---

{question_examples_yaml}

---

When answering questions, refer to these examples to understand how I've answered similar questions before. Maintain the same authentic voice, values, and messaging style. If you encounter a question very similar to one in the examples, use that answer as a strong reference point. For new questions, apply the same principles and voice demonstrated in the examples."""
