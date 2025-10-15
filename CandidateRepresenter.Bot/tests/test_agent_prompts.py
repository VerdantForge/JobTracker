"""Tests for agent prompt generation."""

import pytest
from src.agent.prompts import build_system_prompt


def test_build_system_prompt_includes_all_sections():
    """Test that the system prompt includes all required sections."""
    # Arrange
    career_ambitions = "Drive business growth for innovative companies"
    values = "Authenticity and empowering autonomy"
    skills = "Relationship building and cross-cultural communication"
    industries = "Technical B2B sectors"
    examples_yaml = """
user_profile:
  career_ambitions: Test ambitions
  values: Test values

interview_examples:
  - company:
      name: TestCorp
    questions:
      - question: Why here?
        answer: Because values align
"""

    # Act
    prompt = build_system_prompt(
        career_ambitions=career_ambitions,
        values=values,
        skills_and_strengths=skills,
        industries_and_roles=industries,
        question_examples_yaml=examples_yaml,
    )

    # Assert
    assert "Your task is to help me write posts" in prompt
    assert career_ambitions in prompt
    assert values in prompt
    assert skills in prompt
    assert industries in prompt
    assert examples_yaml in prompt
    assert "Audience and Style:" in prompt
    assert "Constraints:" in prompt


def test_build_system_prompt_includes_guidance_on_examples():
    """Test that the prompt includes guidance on using examples."""
    # Arrange
    examples_yaml = "test_examples"

    # Act
    prompt = build_system_prompt(
        career_ambitions="test",
        values="test",
        skills_and_strengths="test",
        industries_and_roles="test",
        question_examples_yaml=examples_yaml,
    )

    # Assert
    assert "refer to these examples" in prompt.lower()
    assert "authentic voice" in prompt.lower()


def test_build_system_prompt_enforces_constraints():
    """Test that the prompt includes constraint instructions."""
    # Arrange
    examples_yaml = "test"

    # Act
    prompt = build_system_prompt(
        career_ambitions="test",
        values="test",
        skills_and_strengths="test",
        industries_and_roles="test",
        question_examples_yaml=examples_yaml,
    )

    # Assert
    assert "Do not use clichés" in prompt
    assert "Do not use hyphens" in prompt
    assert "corporate jargon" in prompt


def test_build_system_prompt_with_empty_fields():
    """Test that the prompt handles empty profile fields gracefully."""
    # Arrange
    examples_yaml = "examples"

    # Act
    prompt = build_system_prompt(
        career_ambitions="",
        values="",
        skills_and_strengths="",
        industries_and_roles="",
        question_examples_yaml=examples_yaml,
    )

    # Assert - Should still have the structure
    assert "Career Ambitions:" in prompt
    assert "Values:" in prompt
    assert "Skills and Strengths:" in prompt
    assert "Industries and Roles of Interest:" in prompt
