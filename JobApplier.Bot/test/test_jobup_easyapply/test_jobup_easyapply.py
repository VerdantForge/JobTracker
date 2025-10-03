"""
Example tests demonstrating the JobUp EasyApply server fixture usage.

These tests show how to use the jobup_server fixture to test automation
code against the mock server.
"""

import pytest
import requests
from pathlib import Path


def test_server_health(jobup_server):
    """Test that the server health check endpoint works."""
    response = requests.get(f"{jobup_server}/api/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'JobUp EasyApply Mock'


def test_form_page_loads(jobup_server):
    """Test that the application form page loads correctly."""
    response = requests.get(jobup_server)
    
    assert response.status_code == 200
    assert "Job Application" in response.text
    assert "personal-data-title" in response.text
    assert "cv-section-header" in response.text


def test_form_page_with_job_id(jobup_server):
    """Test that the form can be loaded with a specific job ID."""
    job_id = "test-job-123"
    response = requests.get(f"{jobup_server}/application/create/{job_id}/")
    
    assert response.status_code == 200
    assert job_id in response.text


def test_submit_complete_application(jobup_server, clean_server_state, sample_application_data, sample_cv_path):
    """Test submitting a complete application with all required fields."""
    # Prepare file upload
    with open(sample_cv_path, 'rb') as cv_file:
        files = {'cv': ('test_cv.pdf', cv_file, 'application/pdf')}
        
        # Submit the application
        response = requests.post(
            f"{jobup_server}/api/submit",
            data=sample_application_data,
            files=files
        )
    
    assert response.status_code == 200
    result = response.json()
    assert result['success'] is True
    assert 'submission_id' in result
    assert result['message'] == 'Application submitted successfully'
    
    # Verify we can retrieve the submission
    submission_id = result['submission_id']
    get_response = requests.get(f"{jobup_server}/api/submissions/{submission_id}")
    
    assert get_response.status_code == 200
    submission = get_response.json()
    assert submission['success'] is True
    assert submission['data']['personal_data']['firstname'] == 'John'
    assert submission['data']['personal_data']['lastname'] == 'Doe'
    assert submission['data']['personal_data']['email'] == 'john.doe@example.com'


def test_validation_missing_required_fields(jobup_server, clean_server_state):
    """Test that validation errors are returned for missing required fields."""
    # Submit incomplete data (missing most required fields)
    incomplete_data = {
        'firstname': 'John',
        # Missing lastname, email, phone, motivational letter, and all requirements
    }
    
    response = requests.post(f"{jobup_server}/api/submit", data=incomplete_data)
    
    assert response.status_code == 400
    result = response.json()
    assert result['success'] is False
    assert 'errors' in result
    assert len(result['errors']) > 0
    
    # Check for specific expected errors
    errors_text = ' '.join(result['errors'])
    assert 'Last name is required' in errors_text
    assert 'Email is required' in errors_text
    assert 'Phone is required' in errors_text
    assert 'Motivation letter is required' in errors_text
    assert 'CV is required' in errors_text


def test_validation_missing_cv(jobup_server, clean_server_state, sample_application_data):
    """Test that CV upload is required."""
    # Submit without CV file
    response = requests.post(
        f"{jobup_server}/api/submit",
        data=sample_application_data
    )
    
    assert response.status_code == 400
    result = response.json()
    assert result['success'] is False
    assert any('CV is required' in error for error in result['errors'])


def test_submit_with_additional_documents(jobup_server, clean_server_state, sample_application_data, sample_cv_path):
    """Test submitting application with CV and additional documents."""
    # Create a temporary additional document
    temp_doc = Path(__file__).parent / "data" / "temp_cover_letter.pdf"
    temp_doc.write_bytes(b"%PDF-1.4\nCover letter content")
    
    try:
        with open(sample_cv_path, 'rb') as cv_file, open(temp_doc, 'rb') as cover_file:
            files = [
                ('cv', ('cv.pdf', cv_file, 'application/pdf')),
                ('other_documents', ('cover_letter.pdf', cover_file, 'application/pdf'))
            ]
            
            response = requests.post(
                f"{jobup_server}/api/submit",
                data=sample_application_data,
                files=files
            )
        
        assert response.status_code == 200
        result = response.json()
        assert result['success'] is True
        
        # Verify the submission includes both documents
        submission_id = result['submission_id']
        get_response = requests.get(f"{jobup_server}/api/submissions/{submission_id}")
        submission = get_response.json()
        
        assert len(submission['data']['documents']['cv']) == 1
        assert len(submission['data']['documents']['other']) == 1
        
    finally:
        # Cleanup temp file
        if temp_doc.exists():
            temp_doc.unlink()


def test_submission_not_found(jobup_server):
    """Test retrieving a non-existent submission returns 404."""
    fake_id = "00000000-0000-0000-0000-000000000000"
    response = requests.get(f"{jobup_server}/api/submissions/{fake_id}")
    
    assert response.status_code == 404
    result = response.json()
    assert result['success'] is False
    assert 'Submission not found' in result['error']


def test_clean_server_state_isolation(jobup_server, clean_server_state, sample_application_data, sample_cv_path):
    """Test that clean_server_state fixture ensures test isolation."""
    # First submission
    with open(sample_cv_path, 'rb') as cv_file:
        files = {'cv': ('cv1.pdf', cv_file, 'application/pdf')}
        response1 = requests.post(
            f"{jobup_server}/api/submit",
            data=sample_application_data,
            files=files
        )
    
    submission_id_1 = response1.json()['submission_id']
    
    # The clean_server_state fixture should have cleaned up before this test
    # and will clean up after this test, ensuring isolation
    assert response1.status_code == 200


def test_multiple_applications_same_session(jobup_server, clean_server_state, sample_cv_path):
    """Test submitting multiple applications in the same test."""
    applications = []
    
    for i in range(3):
        data = {
            'firstname': f'Applicant{i}',
            'lastname': f'Test{i}',
            'email': f'applicant{i}@test.com',
            'phone': '+41 79 123 4567',
            'motivationalLetter': f'Application {i}',
            'requirement_0': 'true',
            'requirement_1': 'true',
            'requirement_2': 'true',
            'requirement_3': 'false',
            'requirement_4': 'true'
        }
        
        with open(sample_cv_path, 'rb') as cv_file:
            files = {'cv': (f'cv_{i}.pdf', cv_file, 'application/pdf')}
            response = requests.post(
                f"{jobup_server}/api/submit",
                data=data,
                files=files
            )
        
        assert response.status_code == 200
        result = response.json()
        applications.append(result['submission_id'])
    
    # Verify all applications are retrievable
    for idx, submission_id in enumerate(applications):
        response = requests.get(f"{jobup_server}/api/submissions/{submission_id}")
        assert response.status_code == 200
        data = response.json()
        assert data['data']['personal_data']['firstname'] == f'Applicant{idx}'


@pytest.mark.parametrize("field_name,field_value", [
    ('firstname', ''),
    ('lastname', ''),
    ('email', ''),
    ('phone', ''),
    ('motivationalLetter', ''),
])
def test_individual_field_validation(jobup_server, clean_server_state, sample_application_data, field_name, field_value):
    """Test validation for each required field individually."""
    # Create a copy and invalidate one field
    data = sample_application_data.copy()
    data[field_name] = field_value
    
    response = requests.post(f"{jobup_server}/api/submit", data=data)
    
    assert response.status_code == 400
    result = response.json()
    assert result['success'] is False
    assert len(result['errors']) > 0


def test_server_url_format(jobup_server):
    """Test that the server URL has the expected format."""
    assert jobup_server.startswith("http://127.0.0.1:")
    # Extract port and verify it's a number
    port = jobup_server.split(":")[-1]
    assert port.isdigit()
    assert int(port) > 0
