"""Tests for agent prompt generation."""

import pytest
from src.agent.prompts import build_system_prompt


def test_build_system_prompt_includes_all_sections():
    """Test that the system prompt includes all required sections."""
    # Arrange
    user_profile_yaml = """values: Authenticity and empowering autonomy
skills_and_strengths: Relationship building and cross-cultural communication
industries_and_roles: Technical B2B sectors
career_ambitions: Drive business growth for innovative companies"""

    examples_yaml = """
interview_examples:
  - company:
      name: TestCorp
    questions:
      - question: Why here?
        answer: Because values align
"""

    # Act
    prompt = build_system_prompt(
        user_profile_yaml=user_profile_yaml,
        question_examples_yaml=examples_yaml,
        job_title="Senior Software Engineer",
        job_description="Build amazing products",
        job_requirements="5+ years experience",
        company_name="TechCorp",
        company_description="Leading technology company",
        company_website="https://techcorp.com",
    )

    # Assert
    assert "Your task is to help me write posts" in prompt
    assert "Drive business growth for innovative companies" in prompt
    assert "Authenticity and empowering autonomy" in prompt
    assert "Relationship building and cross-cultural communication" in prompt
    assert "Technical B2B sectors" in prompt
    assert examples_yaml in prompt
    assert "Audience and Style:" in prompt
    assert "Constraints:" in prompt


def test_build_system_prompt_includes_guidance_on_examples():
    """Test that the prompt includes guidance on using examples."""
    # Arrange
    user_profile_yaml = """values: test
skills_and_strengths: test
industries_and_roles: test
career_ambitions: test"""

    examples_yaml = "test_examples"

    # Act
    prompt = build_system_prompt(
        user_profile_yaml=user_profile_yaml,
        question_examples_yaml=examples_yaml,
        job_title="Test Job",
        job_description="Test description",
        job_requirements="Test requirements",
        company_name="Test Company",
        company_description="Test company desc",
        company_website="https://test.com",
    )

    # Assert
    assert "refer to these examples" in prompt.lower()
    assert "authentic voice" in prompt.lower()


def test_build_system_prompt_enforces_constraints():
    """Test that the prompt includes constraint instructions."""
    # Arrange
    user_profile_yaml = """values: test
skills_and_strengths: test
industries_and_roles: test
career_ambitions: test"""

    examples_yaml = "test"

    # Act
    prompt = build_system_prompt(
        user_profile_yaml=user_profile_yaml,
        question_examples_yaml=examples_yaml,
        job_title="Test Job",
        job_description="Test description",
        job_requirements="Test requirements",
        company_name="Test Company",
        company_description="Test company desc",
        company_website="https://test.com",
    )

    # Assert
    assert "Do not use clichés" in prompt
    assert "Do not use hyphens" in prompt
    assert "corporate jargon" in prompt


def test_build_system_prompt_with_empty_fields():
    """Test that the prompt handles empty profile fields gracefully."""
    # Arrange
    user_profile_yaml = ""  # Empty profile
    examples_yaml = "examples"

    # Act
    prompt = build_system_prompt(
        user_profile_yaml=user_profile_yaml,
        question_examples_yaml=examples_yaml,
        job_title="Test Job",
        job_description="Test description",
        job_requirements="",
        company_name="Test Company",
        company_description="",
        company_website="",
    )

    # Assert - Should still have the structure and not crash
    assert "My Profile:" in prompt
    assert "Test Job" in prompt
    assert "Test Company" in prompt
