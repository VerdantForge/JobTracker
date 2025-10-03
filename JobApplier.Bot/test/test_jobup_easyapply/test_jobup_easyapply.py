from pathlib import Path
import pytest
import requests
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

    # Call the actual function with real browser automation
    result = apply_to_job(
        start_url=start_url,
        job_application_id=job_application_id,
        job_application_type=job_application_type,
        applicant_details=applicant_details,
        cv_path=cv_path,
        motivation_letter_path=motivation_letter_path,
        candidate_question_answer_tool=mock_candidate_question_answer_tool,
    )

    assert result.is_successful()

    # Now we need to find the submission ID from the completed submissions
    # Since we don't have direct access to the submission ID from the automation,
    # we'll check all submissions and find the most recent one with our test data
    import os
    from pathlib import Path as FilePath
    import json

    # Look for submission files in the mock server's submissions directory
    mock_server_dir = (
        FilePath(__file__).parent.parent.parent.parent / "FormMocks" / "JobUpEasyApply"
    )
    submissions_dir = mock_server_dir / "submissions"

    if submissions_dir.exists():
        submission_files = list(submissions_dir.glob("*.json"))
        if submission_files:
            # Sort by modification time to get the most recent
            latest_submission_file = max(
                submission_files, key=lambda f: f.stat().st_mtime
            )
            submission_id = latest_submission_file.stem

            print(f"Found submission ID: {submission_id}")

            # Verify the submitted data through the jobup_server endpoint
            get_response = requests.get(
                f"{jobup_server}/api/submissions/{submission_id}"
            )
            assert get_response.status_code == 200

            submission = get_response.json()
            assert submission["success"] is True

            # Verify personal details were submitted correctly
            personal_data = submission["data"]["personal_data"]
            assert personal_data["firstname"] == applicant_details["firstname"]
            assert personal_data["lastname"] == applicant_details["lastname"]
            assert personal_data["email"] == applicant_details["email"]
            assert personal_data["phone"] == applicant_details["phone"]
            assert (
                personal_data["motivational_letter"] != ""
            )  # Should have some content

            # Verify survey questions were answered correctly according to mock_candidate_question_answer_tool
            survey_questions = submission["data"]["survey_questions"]

            # Expected answers based on our mock_candidate_question_answer_tool:
            # Question 1: "Connaissez-vous la culture..." -> "Oui" -> should be "true"
            # Question 2: "Habitez-vous dans la région..." -> "Oui" -> should be "true"
            # Question 3: "Avez-vous une expérience commerciale..." -> "Oui" -> should be "true"
            # Question 4: "Avez-vous déjà géré un portefeuille..." -> "Non" -> should be "false"
            # Question 5: "Avez-vous des bonnes connaissances d'Anglais..." -> "Oui" -> should be "true"
            expected_answers = {
                "question_1": "true",  # Culture question -> Oui
                "question_2": "true",  # Location question -> Oui
                "question_3": "true",  # Commercial experience -> Oui
                "question_4": "false",  # Portfolio management -> Non
                "question_5": "true",  # English knowledge -> Oui
            }

            # Verify each question was answered correctly
            for question_key, expected_value in expected_answers.items():
                actual_value = survey_questions.get(question_key)
                assert (
                    actual_value == expected_value
                ), f"Question {question_key}: expected '{expected_value}' but got '{actual_value}'"

            # Count answered questions
            answered_questions = [
                q for q in survey_questions.values() if q in ["true", "false"]
            ]
            assert (
                len(answered_questions) == 5
            ), f"Expected 5 answered questions, got {len(answered_questions)}"

            # Verify files were uploaded successfully
            documents = submission["data"]["documents"]
            assert len(documents["cv"]) >= 1, "CV file should be uploaded"

            # Verify CV file details
            cv_doc = documents["cv"][0]
            assert cv_doc["size"] > 0
            assert cv_doc["content_type"] == "application/pdf"

            print(f"✅ Successfully verified submission {submission_id}")
            print(
                f"✅ Personal details: {personal_data['firstname']} {personal_data['lastname']} ({personal_data['email']})"
            )
            print(
                f"✅ Survey questions answered correctly: {len(answered_questions)}/5"
            )
            print(
                f"   - Culture knowledge: {survey_questions.get('question_1', 'N/A')} (expected: true)"
            )
            print(
                f"   - Location proximity: {survey_questions.get('question_2', 'N/A')} (expected: true)"
            )
            print(
                f"   - Commercial experience: {survey_questions.get('question_3', 'N/A')} (expected: true)"
            )
            print(
                f"   - Portfolio management: {survey_questions.get('question_4', 'N/A')} (expected: false)"
            )
            print(
                f"   - English knowledge: {survey_questions.get('question_5', 'N/A')} (expected: true)"
            )
            print(
                f"✅ Documents uploaded: {len(documents['cv'])} CV + {len(documents.get('other', []))} other"
            )
            print(
                f"✅ Browser automation completed successfully and submitted real data!"
            )
        else:
            pytest.fail(
                "No submission files found - automation may not have completed successfully"
            )
    else:
        pytest.fail(f"Submissions directory not found: {submissions_dir}")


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
