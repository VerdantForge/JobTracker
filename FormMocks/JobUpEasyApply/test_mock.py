"""
Simple test script to verify the mock server is working correctly.
Run this after starting the server with: python app.py
"""

import requests
import json
from pathlib import Path

BASE_URL = "http://127.0.0.1:5000"

def test_health():
    """Test the health check endpoint."""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'
    print("✓ Health check passed")

def test_form_page():
    """Test that the form page loads."""
    print("\nTesting form page...")
    response = requests.get(BASE_URL)
    assert response.status_code == 200
    assert "Job Application" in response.text
    assert "personal-data-title" in response.text
    assert "cv-section-header" in response.text
    assert "other-section-header" in response.text
    print("✓ Form page loads correctly")

def test_form_submission():
    """Test submitting a complete form."""
    print("\nTesting form submission...")
    
    # Create a test PDF file
    test_file_path = Path(__file__).parent / "test_cv.pdf"
    test_file_path.write_bytes(b"%PDF-1.4\nTest CV content")
    
    try:
        # Prepare form data
        data = {
            'firstname': 'John',
            'lastname': 'Doe',
            'email': 'john.doe@example.com',
            'phone': '+41 79 123 45 67',
            'motivationalLetter': 'I am very interested in this position because...',
            'requirement_0': 'true',
            'requirement_1': 'true',
            'requirement_2': 'true',
            'requirement_3': 'false',
            'requirement_4': 'true'
        }
        
        # Prepare file
        files = {
            'cv': ('test_cv.pdf', test_file_path.read_bytes(), 'application/pdf')
        }
        
        # Submit form
        response = requests.post(f"{BASE_URL}/api/submit", data=data, files=files)
        assert response.status_code == 200
        result = response.json()
        assert result['success'] == True
        assert 'submission_id' in result
        
        submission_id = result['submission_id']
        print(f"✓ Form submitted successfully with ID: {submission_id}")
        
        # Test retrieval
        print(f"\nTesting submission retrieval...")
        response = requests.get(f"{BASE_URL}/api/submissions/{submission_id}")
        assert response.status_code == 200
        result = response.json()
        assert result['success'] == True
        assert result['data']['submission_id'] == submission_id
        assert result['data']['personal_data']['firstname'] == 'John'
        assert result['data']['personal_data']['lastname'] == 'Doe'
        print("✓ Submission retrieved successfully")
        
    finally:
        # Clean up test file
        if test_file_path.exists():
            test_file_path.unlink()

def test_validation():
    """Test form validation."""
    print("\nTesting form validation...")
    
    # Submit incomplete form (missing required fields)
    data = {
        'firstname': 'John',
        # Missing lastname, email, phone, motivational letter
    }
    
    response = requests.post(f"{BASE_URL}/api/submit", data=data)
    assert response.status_code == 400
    result = response.json()
    assert result['success'] == False
    assert 'errors' in result
    print(f"✓ Validation working correctly: {len(result['errors'])} errors detected")

if __name__ == "__main__":
    try:
        print("=" * 60)
        print("JobUp EasyApply Mock Server Tests")
        print("=" * 60)
        print(f"\nMake sure the server is running at {BASE_URL}")
        print("Start it with: python app.py\n")
        
        test_health()
        test_form_page()
        test_form_submission()
        test_validation()
        
        print("\n" + "=" * 60)
        print("All tests passed! ✓")
        print("=" * 60)
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to server")
        print(f"Make sure the server is running at {BASE_URL}")
        print("Start it with: python app.py")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
