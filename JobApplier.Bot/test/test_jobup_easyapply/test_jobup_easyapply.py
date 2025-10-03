from pathlib import Path
import pytest
from unittest.mock import Mock, patch
from difflib import SequenceMatcher

# Import the main function from the bot
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from main import apply_to_job


def mock_candidate_question_answer_tool(question: str) -> str:
    """Mock function to answer candidate questions automatically."""
    question_normalized = question.strip().lower()

    # Map of complete questions to answers (normalized for comparison)
    question_answers = {
        "connaissez-vous la culture et le tissu économique de la suisse romande ?": "Oui",
        "habitez-vous dans la région, à moins d'une heure de lausanne ?": "Oui",
        "avez-vous une expérience commerciale b2b dans des solutions technologiques pour les entreprises ?": "Oui",
        "avez-vous déjà géré un portefeuille de plus de 50 clients professionnels ?": "Non",
        "avez-vous des bonnes connaissances d'anglais (b2) ?": "Oui",
    }

    # First try exact match
    if question_normalized in question_answers:
        return question_answers[question_normalized]

    # If no exact match, try fuzzy matching using similarity threshold
    best_match = None
    best_similarity = 0.0
    min_similarity_threshold = 0.8  # 80% similarity required

    for known_question, answer in question_answers.items():
        similarity = SequenceMatcher(None, question_normalized, known_question).ratio()
        if similarity > best_similarity and similarity >= min_similarity_threshold:
            best_similarity = similarity
            best_match = answer

    if best_match:
        return best_match

    # Default fallback for unknown questions
    return "N/A"


def test_apply_to_jobup_easyapply(jobup_server, clean_server_state):
    """Test the complete job application flow using the actual bot logic."""
    job_application_id = "test-application-id"
    job_application_type = "JobUp EasyApply"
    start_url = f"{jobup_server}/application/create/{job_application_id}/"
    applicant_details = {
        "firstname": "John",
        "lastname": "Doe",
        "email": "john.doe@example.com",
        "phone": "+41 79 123 45 67",
    }
    cv_path = Path(__file__).parent / "data" / "example_cv.pdf"
    motivation_letter_path = (
        Path(__file__).parent / "data" / "example_motivation_letter.pdf"
    )

    # Verify test files exist
    assert cv_path.exists(), f"CV file not found: {cv_path}"
    assert (
        motivation_letter_path.exists()
    ), f"Motivation letter file not found: {motivation_letter_path}"

    # Mock the Agent to avoid actually running browser automation in tests

    # Call the actual function
    result = apply_to_job(
        start_url=start_url,
        job_application_id=job_application_id,
        job_application_type=job_application_type,
        applicant_details=applicant_details,
        cv_path=cv_path,
        motivation_letter_path=motivation_letter_path,
        candidate_question_answer_tool=mock_candidate_question_answer_tool,
    )


def test_candidate_question_answer_tool():
    """Test the candidate question answering logic with all expected questions."""

    # Test all the expected questions with exact matches
    test_cases = [
        (
            "Connaissez-vous la culture et le tissu économique de la Suisse Romande ?",
            "Oui",
        ),
        ("Habitez-vous dans la région, à moins d'une heure de Lausanne ?", "Oui"),
        (
            "Avez-vous une expérience commerciale B2B dans des solutions technologiques pour les entreprises ?",
            "Oui",
        ),
        (
            "Avez-vous déjà géré un portefeuille de plus de 50 clients professionnels ?",
            "Non",
        ),
        ("Avez-vous des bonnes connaissances d'Anglais (B2) ?", "Oui"),
        ("Some unrelated question", "N/A"),
    ]

    for question, expected_answer in test_cases:
        actual_answer = mock_candidate_question_answer_tool(question)
        assert (
            actual_answer == expected_answer
        ), f"Question: {question}, Expected: {expected_answer}, Got: {actual_answer}"

    # Test fuzzy matching with slight variations
    fuzzy_test_cases = [
        (
            "Connaissez vous la culture et le tissu économique de la Suisse Romande?",
            "Oui",
        ),  # Missing hyphen, no space before ?
        (
            "Habitez-vous dans la région, à moins d'une heure de lausanne?",
            "Oui",
        ),  # Lowercase lausanne, no space before ?
        (
            "Avez-vous une experience commerciale B2B dans des solutions technologiques pour les entreprises?",
            "Oui",
        ),  # Missing accent on expérience
    ]

    for question, expected_answer in fuzzy_test_cases:
        actual_answer = mock_candidate_question_answer_tool(question)
        assert (
            actual_answer == expected_answer
        ), f"Fuzzy question: {question}, Expected: {expected_answer}, Got: {actual_answer}"
