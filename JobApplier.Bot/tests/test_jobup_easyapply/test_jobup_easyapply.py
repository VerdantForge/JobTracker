from pathlib import Path
import pytest
import requests
import logging
from difflib import SequenceMatcher
from browser_use import ActionResult, Tools

# Configure logging for tests
# Allow environment variable to override log level (useful for debugging)
import os

log_level = os.getenv("TEST_LOG_LEVEL", "DEBUG").upper()
logging.basicConfig(
    level=getattr(logging, log_level),
    format="%(asctime)s [%(levelname)8s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True,  # Override any existing configuration
)
logger = logging.getLogger(__name__)

# Set debug level for key modules when debugging
if log_level == "DEBUG":
    logging.getLogger("browser_use").setLevel(logging.DEBUG)
    # logging.getLogger("selenium").setLevel(logging.INFO)  # Selenium can be very verbose
    # logging.getLogger("urllib3").setLevel(logging.INFO)   # HTTP requests can be verbose
    # logging.getLogger("requests").setLevel(logging.DEBUG)
    logger.debug("[CONFIG] Debug logging enabled for all test modules")
else:
    # Keep browser_use at debug level even in INFO mode since you specifically want it
    logging.getLogger("browser_use").setLevel(logging.DEBUG)
    logger.info(f"[CONFIG] Logging configured at {log_level} level")

# Import the main function from the bot
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from main import apply_to_job


def mock_candidate_question_answer_tool(
    job_application_id: str, question: str
) -> ActionResult:
    """Mock function to answer candidate questions automatically."""
    logger.info(
        f"[MOCK_TOOL] Processing question for job application '{job_application_id}': '{question}'"
    )
    question_normalized = question.strip().lower()
    logger.debug(f"[MOCK_TOOL] Normalized question: '{question_normalized}'")

    # Bilingual map of complete questions to answers (normalized for comparison)
    question_answers = {
        # English versions
        "Please provide your motivation letter": "I'm very motivated to apply for this position.",
        "do you know the culture and economic fabric of french-speaking switzerland?": "Yes",
        "do you live in the region, less than an hour from lausanne?": "Yes",
        "do you have b2b commercial experience in technological solutions for businesses?": "Yes",
        "have you already managed a portfolio of more than 50 professional clients?": "No",
        "do you have good knowledge of english (b2)?": "Yes",
        # French versions
        "Veuillez fournir votre lettre de motivation": "Je suis très motivé à postuler pour ce poste.",
        "connaissez-vous la culture et le tissu économique de la suisse romande ?": "Oui",
        "habitez-vous dans la région, à moins d'une heure de lausanne ?": "Oui",
        "avez-vous une expérience commerciale b2b dans des solutions technologiques pour les entreprises ?": "Oui",
        "avez-vous déjà géré un portefeuille de plus de 50 clients professionnels ?": "Non",
        "avez-vous des bonnes connaissances d'anglais (b2) ?": "Oui",
    }

    # First try exact match
    logger.debug(f"[MOCK_TOOL] Attempting exact match for question")
    if "motivation" in question_normalized:
        logger.info(f"[MOCK_TOOL] Matched motivation letter question")
        answer = (
            "Dear Hiring Team,\n\n"
            "I am very motivated to apply for this position at your company. "
            "With my background and passion for the field, I am confident that I can contribute positively to your team. "
            "I am eager to bring my skills and enthusiasm to help achieve your goals and grow professionally within your organization.\n\n"
            "Thank you for considering my application.\n"
            "Best regards,\n"
            "John Doe"
        )
    elif " name " in question_normalized or " nom " in question_normalized:
        logger.info(f"[MOCK_TOOL] Matched name question")
        answer = "John Doe"
    elif question_normalized in question_answers:
        logger.info(f"[MOCK_TOOL] Found exact match in question_answers dictionary")
        answer = question_answers[question_normalized]
    else:
        # If no exact match, try fuzzy matching using similarity threshold
        logger.debug(f"[MOCK_TOOL] No exact match found, attempting fuzzy matching")
        best_match = None
        best_question = None
        best_similarity = 0.0
        min_similarity_threshold = 0.19  # 19% similarity required

        for known_question, answer_candidate in question_answers.items():
            similarity = SequenceMatcher(
                None, question_normalized, known_question
            ).ratio()
            logger.debug(
                f"[MOCK_TOOL] Similarity with '{known_question}': {similarity:.3f}"
            )
            if similarity > best_similarity:
                best_similarity = similarity
                best_match = answer_candidate
                best_question = known_question

        if best_similarity >= min_similarity_threshold:
            logger.info(
                f"[MOCK_TOOL] Found fuzzy match (similarity: {best_similarity:.3f}) with question: '{best_question}'"
            )
            answer = best_match
        else:
            logger.warning(
                f"[MOCK_TOOL] No suitable match found (best similarity: {best_similarity:.3f} < {min_similarity_threshold}). Using fallback answer."
            )
            answer = "N/A"

    # Return ActionResult with extracted_content and long_term_memory
    logger.info(f"[MOCK_TOOL] Returning answer: '{answer}' for question: '{question}'")
    return ActionResult(
        extracted_content=answer,
        long_term_memory=f"Consulted for question: {question} \nwith answer '{answer}' \nin job application {job_application_id}",
    )


@pytest.mark.skip(reason="Skipping heavy test for regular runs")
def test_apply_to_jobup_easyapply(jobup_server, clean_server_state):
    """Test the complete job application flow using the actual bot logic."""
    logger.info("[TEST] Starting test_apply_to_jobup_easyapply")

    job_application_id = "test-application-id"
    job_application_type = "JobUp EasyApply"
    start_url = f"{jobup_server}/application/create/{job_application_id}/"
    logger.info(
        f"[TEST] Test configuration - Job ID: {job_application_id}, Server: {jobup_server}"
    )

    applicant_details = {
        "firstname": "John",
        "lastname": "Doe",
        "email": "john.doe@example.com",
        "phone": "+41 79 123 45 67",
    }
    logger.info(
        f"[TEST] Applicant details: {applicant_details['firstname']} {applicant_details['lastname']} ({applicant_details['email']})"
    )

    cv_path = Path(__file__).parent / "data" / "example_cv.pdf"
    motivation_letter_path = (
        Path(__file__).parent / "data" / "example_motivation_letter.pdf"
    )
    logger.info(
        f"[TEST] File paths - CV: {cv_path}, Motivation letter: {motivation_letter_path}"
    )

    # Verify test files exist
    logger.info(f"[TEST] Verifying test files exist")
    assert cv_path.exists(), f"CV file not found: {cv_path}"
    logger.info(f"[TEST] ✓ CV file found: {cv_path}")
    assert (
        motivation_letter_path.exists()
    ), f"Motivation letter file not found: {motivation_letter_path}"
    logger.info(f"[TEST] ✓ Motivation letter file found: {motivation_letter_path}")

    # build tools
    logger.info(f"[TEST] Setting up browser automation tools")
    tools = Tools()
    tools.action("candidate_question_answer_tool")(mock_candidate_question_answer_tool)
    logger.info(f"[TEST] ✓ Mock candidate question answering tool registered")

    # Call the actual function with real browser automation
    logger.info(f"[TEST] Starting browser automation for job application")
    logger.info(f"[TEST] Target URL: {start_url}")

    result = apply_to_job(
        start_url=start_url,
        job_application_id=job_application_id,
        job_application_type=job_application_type,
        applicant_details=applicant_details,
        cv_path=cv_path,
        motivation_letter_path=motivation_letter_path,
        tools=tools,
    )

    logger.info(f"[TEST] Browser automation completed. Result: {result}")
    assert result.is_successful()
    logger.info(f"[TEST] ✓ Browser automation was successful")

    # Now we need to find the submission ID from the completed submissions
    # Since we don't have direct access to the submission ID from the automation,
    # we'll check all submissions and find the most recent one with our test data
    logger.info(f"[TEST] Starting submission verification process")
    import os
    from pathlib import Path as FilePath
    import json

    # Look for submission files in the mock server's submissions directory
    mock_server_dir = (
        FilePath(__file__).parent.parent.parent.parent / "FormMocks" / "JobUpEasyApply"
    )
    submissions_dir = mock_server_dir / "submissions"
    logger.info(f"[TEST] Looking for submissions in: {submissions_dir}")

    if submissions_dir.exists():
        logger.info(f"[TEST] ✓ Submissions directory exists")
        submission_files = list(submissions_dir.glob("*.json"))
        logger.info(
            f"[TEST] Found {len(submission_files)} submission files: {[f.name for f in submission_files]}"
        )
        if submission_files:
            # Sort by modification time to get the most recent
            latest_submission_file = max(
                submission_files, key=lambda f: f.stat().st_mtime
            )
            submission_id = latest_submission_file.stem
            logger.info(
                f"[TEST] Using most recent submission file: {latest_submission_file.name}"
            )

            print(f"Found submission ID: {submission_id}")
            logger.info(f"[TEST] ✓ Found submission ID: {submission_id}")

            # Verify the submitted data through the jobup_server endpoint
            api_url = f"{jobup_server}/api/submissions/{submission_id}"
            logger.info(f"[TEST] Fetching submission data from API: {api_url}")
            get_response = requests.get(api_url)
            logger.info(f"[TEST] API response status: {get_response.status_code}")
            assert get_response.status_code == 200

            submission = get_response.json()
            logger.debug(f"[TEST] Full submission data: {submission}")
            assert submission["success"] is True
            logger.info(f"[TEST] ✓ Submission marked as successful in API response")

            # Verify personal details were submitted correctly
            logger.info(f"[TEST] Verifying personal details submission")
            personal_data = submission["data"]["personal_data"]
            logger.debug(f"[TEST] Submitted personal data: {personal_data}")

            assert personal_data["firstname"] == applicant_details["firstname"]
            logger.info(f"[TEST] ✓ First name matches: {personal_data['firstname']}")
            assert personal_data["lastname"] == applicant_details["lastname"]
            logger.info(f"[TEST] ✓ Last name matches: {personal_data['lastname']}")
            assert personal_data["email"] == applicant_details["email"]
            logger.info(f"[TEST] ✓ Email matches: {personal_data['email']}")
            assert personal_data["phone"] == applicant_details["phone"]
            logger.info(f"[TEST] ✓ Phone matches: {personal_data['phone']}")
            assert (
                personal_data["motivational_letter"] != ""
            )  # Should have some content
            logger.info(
                f"[TEST] ✓ Motivational letter present (length: {len(personal_data['motivational_letter'])} chars)"
            )

            # Verify survey questions were answered correctly according to our mock_candidate_question_answer_tool
            logger.info(f"[TEST] Verifying survey questions answers")
            survey_questions = submission["data"]["survey_questions"]
            logger.debug(f"[TEST] Survey questions data: {survey_questions}")

            # Expected answers based on our mock_candidate_question_answer_tool:
            # Question 1: "Do you know the culture..." -> "Yes" -> should be "true"
            # Question 2: "Do you live in the region..." -> "Yes" -> should be "true"
            # Question 3: "Do you have B2B commercial experience..." -> "Yes" -> should be "true"
            # Question 4: "Have you already managed a portfolio..." -> "No" -> should be "false"
            # Question 5: "Do you have good knowledge of English..." -> "Yes" -> should be "true"
            expected_answers = {
                "question_1": "true",  # Culture question -> Oui
                "question_2": "true",  # Location question -> Oui
                "question_3": "true",  # Commercial experience -> Oui
                "question_4": "false",  # Portfolio management -> Non
                "question_5": "true",  # English knowledge -> Oui
            }
            logger.info(f"[TEST] Expected answers: {expected_answers}")

            # Verify each question was answered correctly
            logger.info(f"[TEST] Checking individual question answers")
            for question_key, expected_value in expected_answers.items():
                actual_value = survey_questions.get(question_key)
                logger.debug(
                    f"[TEST] {question_key}: expected '{expected_value}', got '{actual_value}'"
                )
                assert (
                    actual_value == expected_value
                ), f"Question {question_key}: expected '{expected_value}' but got '{actual_value}'"
                logger.info(
                    f"[TEST] ✓ {question_key} answered correctly: {actual_value}"
                )

            # Count answered questions
            answered_questions = [
                q for q in survey_questions.values() if q in ["true", "false"]
            ]
            logger.info(f"[TEST] Total answered questions: {len(answered_questions)}/5")
            assert (
                len(answered_questions) == 5
            ), f"Expected 5 answered questions, got {len(answered_questions)}"
            logger.info(f"[TEST] ✓ All 5 questions answered correctly")

            # Verify files were uploaded successfully
            logger.info(f"[TEST] Verifying document uploads")
            documents = submission["data"]["documents"]
            logger.debug(f"[TEST] Documents data: {documents}")
            assert len(documents["cv"]) >= 1, "CV file should be uploaded"
            logger.info(f"[TEST] ✓ CV documents found: {len(documents['cv'])}")

            # Verify CV file details
            cv_doc = documents["cv"][0]
            logger.debug(f"[TEST] CV document details: {cv_doc}")
            assert cv_doc["size"] > 0
            logger.info(f"[TEST] ✓ CV file size: {cv_doc['size']} bytes")
            assert cv_doc["content_type"] == "application/pdf"
            logger.info(f"[TEST] ✓ CV content type: {cv_doc['content_type']}")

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
            logger.info(
                f"[TEST] ✅ test_apply_to_jobup_easyapply completed successfully"
            )
        else:
            logger.error(f"[TEST] No submission files found in {submissions_dir}")
            logger.error(
                f"[TEST] Available files in directory: {list(submissions_dir.glob('*')) if submissions_dir.exists() else 'Directory does not exist'}"
            )
            pytest.fail(
                "No submission files found - automation may not have completed successfully"
            )
    else:
        logger.error(f"[TEST] Submissions directory not found: {submissions_dir}")
        logger.error(
            f"[TEST] Parent directory contents: {list(submissions_dir.parent.glob('*')) if submissions_dir.parent.exists() else 'Parent directory does not exist'}"
        )
        pytest.fail(f"Submissions directory not found: {submissions_dir}")


@pytest.mark.skip(reason="Skipping heavy test for regular runs")
def test_candidate_question_answer_tool():
    """Test the candidate question answering logic with all expected questions."""
    logger.info("[TEST] Starting test_candidate_question_answer_tool")
    test_job_application_id = "test-app-123"
    logger.info(f"[TEST] Using test job application ID: {test_job_application_id}")

    # Test all the expected questions with exact matches (both languages)
    test_cases = [
        # English versions
        (
            "Do you know the culture and economic fabric of French-speaking Switzerland?",
            "Yes",
        ),
        ("Do you live in the region, less than an hour from Lausanne?", "Yes"),
        (
            "Do you have B2B commercial experience in technological solutions for businesses?",
            "Yes",
        ),
        (
            "Have you already managed a portfolio of more than 50 professional clients?",
            "No",
        ),
        ("Do you have good knowledge of English (B2)?", "Yes"),
        # French versions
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
        # Unrelated question
        ("Some unrelated question", "N/A"),
    ]

    logger.info(f"[TEST] Testing {len(test_cases)} exact match test cases")
    for i, (question, expected_answer) in enumerate(test_cases, 1):
        logger.debug(
            f"[TEST] Exact match test {i}/{len(test_cases)}: '{question}' -> '{expected_answer}'"
        )
        result = mock_candidate_question_answer_tool(test_job_application_id, question)
        assert isinstance(
            result, ActionResult
        ), f"Expected ActionResult, got {type(result)}"
        assert (
            result.extracted_content == expected_answer
        ), f"Question: {question}, Expected: {expected_answer}, Got: {result.extracted_content}"
        assert (
            test_job_application_id in result.long_term_memory
        ), "job_application_id should be in long_term_memory"
        logger.info(f"[TEST] ✓ Exact match test {i} passed")

    # Test fuzzy matching with slight variations (both languages)
    fuzzy_test_cases = [
        # English variations
        (
            "Do you know the culture and economic fabric of french speaking switzerland?",
            "Yes",
        ),  # Missing hyphen, lowercase
        (
            "Do you live in the region, less than an hour from lausanne?",
            "Yes",
        ),  # Lowercase lausanne
        (
            "Do you have B2B commercial experience in technological solutions for businesses?",
            "Yes",
        ),  # Exact match for testing
        # French variations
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

    logger.info(f"[TEST] Testing {len(fuzzy_test_cases)} fuzzy match test cases")
    for i, (question, expected_answer) in enumerate(fuzzy_test_cases, 1):
        logger.debug(
            f"[TEST] Fuzzy match test {i}/{len(fuzzy_test_cases)}: '{question}' -> '{expected_answer}'"
        )
        result = mock_candidate_question_answer_tool(test_job_application_id, question)
        assert isinstance(
            result, ActionResult
        ), f"Expected ActionResult, got {type(result)}"
        assert (
            result.extracted_content == expected_answer
        ), f"Fuzzy question: {question}, Expected: {expected_answer}, Got: {result.extracted_content}"
        logger.info(f"[TEST] ✓ Fuzzy match test {i} passed")

    logger.info(f"[TEST] ✅ test_candidate_question_answer_tool completed successfully")
