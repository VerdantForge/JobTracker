"""Integration tests for system prompt generation with application context."""

import pytest

from src.agent.prompts import build_system_prompt


def test_system_prompt_includes_job_context():
    """Test that the system prompt includes current job application context."""
    # Sample data
    career_ambitions = "Lead innovative software teams"
    values = "Integrity, collaboration, excellence"
    skills = "Python, architecture, leadership"
    industries = "SaaS, B2B technology"
    examples_yaml = """
user_profile:
  career_ambitions: Lead innovative software teams
  values: Integrity, collaboration, excellence
  skills_and_strengths: Python, architecture, leadership
  industries_and_roles: SaaS, B2B technology
interview_examples: []
"""

    # Job context data
    job_title = "Senior Software Engineer"
    job_description = "Build scalable backend systems"
    job_requirements = "5+ years Python, system design experience"
    company_name = "Acme Corp"
    company_description = "Leading B2B SaaS provider"
    company_website = "https://acme.com"

    # Build system prompt
    prompt = build_system_prompt(
        career_ambitions=career_ambitions,
        values=values,
        skills_and_strengths=skills,
        industries_and_roles=industries,
        question_examples_yaml=examples_yaml,
        job_title=job_title,
        job_description=job_description,
        job_requirements=job_requirements,
        company_name=company_name,
        company_description=company_description,
        company_website=company_website,
    )

    # Verify all components are present
    assert "Current Job Application Context" in prompt
    assert company_name in prompt
    assert company_website in prompt
    assert company_description in prompt
    assert job_title in prompt
    assert job_description in prompt
    assert job_requirements in prompt

    # Verify user profile is still present
    assert career_ambitions in prompt
    assert values in prompt
    assert skills in prompt
    assert industries in prompt

    # Verify examples section is present
    assert examples_yaml in prompt

    print("✅ System prompt correctly includes all context:")
    print(f"   - Company: {company_name}")
    print(f"   - Position: {job_title}")
    print(f"   - User profile included")
    print(f"   - Examples included")


def test_system_prompt_handles_missing_optional_fields():
    """Test that system prompt gracefully handles missing optional fields."""
    career_ambitions = "Grow professionally"
    values = "Honesty"
    skills = "Python"
    industries = "Tech"
    examples_yaml = "interview_examples: []"

    job_title = "Developer"
    job_description = "Build things"
    job_requirements = ""  # Empty requirements
    company_name = "Tech Co"
    company_description = ""  # Empty description
    company_website = ""  # Empty website

    # Should not raise an error
    prompt = build_system_prompt(
        career_ambitions=career_ambitions,
        values=values,
        skills_and_strengths=skills,
        industries_and_roles=industries,
        question_examples_yaml=examples_yaml,
        job_title=job_title,
        job_description=job_description,
        job_requirements=job_requirements,
        company_name=company_name,
        company_description=company_description,
        company_website=company_website,
    )

    # Verify required fields are present
    assert company_name in prompt
    assert job_title in prompt
    assert job_description in prompt

    # Verify prompt doesn't include empty sections awkwardly
    assert "Website: \n" not in prompt  # Should not have empty website line
    assert (
        "Requirements:\n\n" not in prompt
    )  # Should not have empty requirements section

    print("✅ System prompt gracefully handles missing optional fields")


def test_system_prompt_structure():
    """Test that system prompt has the expected structure and ordering."""
    prompt = build_system_prompt(
        career_ambitions="Test",
        values="Test",
        skills_and_strengths="Test",
        industries_and_roles="Test",
        question_examples_yaml="examples: []",
        job_title="Position",
        job_description="Description",
        job_requirements="Requirements",
        company_name="Company",
        company_description="About",
        company_website="https://example.com",
    )

    # Find positions of key sections
    job_context_pos = prompt.find("Current Job Application Context")
    profile_pos = prompt.find("My Profile:")
    examples_pos = prompt.find("Tools: You have access to")

    # Verify sections exist
    assert job_context_pos != -1, "Job context section missing"
    assert profile_pos != -1, "Profile section missing"
    assert examples_pos != -1, "Examples section missing"

    # Verify ordering: Job Context → Profile → Examples
    assert job_context_pos < profile_pos, "Job context should come before profile"
    assert profile_pos < examples_pos, "Profile should come before examples"

    print("✅ System prompt has correct structure and ordering")
