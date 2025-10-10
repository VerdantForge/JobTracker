"""
JobUp EasyApply Form Mock Server
A minimal Flask application that mimics the JobUp EasyApply form for testing purposes.
"""

import os
import json
import uuid
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB max file size
app.config['UPLOAD_FOLDER'] = Path(__file__).parent / 'uploads'
app.config['SUBMISSIONS_FOLDER'] = Path(__file__).parent / 'submissions'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'doc', 'docx', 'pdf', 'jpeg', 'jpg', 'png'}

# Create upload and submission directories if they don't exist
app.config['UPLOAD_FOLDER'].mkdir(exist_ok=True)
app.config['SUBMISSIONS_FOLDER'].mkdir(exist_ok=True)


def allowed_file(filename):
    """Check if file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_uploaded_file(file, submission_id):
    """Save uploaded file and return metadata."""
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        # Create unique filename to prevent collisions
        unique_filename = f"{submission_id}_{filename}"
        filepath = app.config['UPLOAD_FOLDER'] / unique_filename
        file.save(filepath)
        
        return {
            'original_filename': filename,
            'stored_filename': unique_filename,
            'size': filepath.stat().st_size,
            'content_type': file.content_type
        }
    return None


@app.route('/')
@app.route('/application/create/<job_id>/')
def application_form(job_id=None):
    """Render the application form."""
    # Use a default job ID if none provided
    if job_id is None:
        job_id = 'e1b224b7-faca-4b89-8b33-2aef7cebd026'
    
    return render_template('application_form.html', job_id=job_id)


@app.route('/api/submit', methods=['POST'])
def submit_application():
    """Handle form submission."""
    # Generate unique submission ID
    submission_id = str(uuid.uuid4())
    
    # Extract form data
    form_data = {
        'submission_id': submission_id,
        'submitted_at': datetime.now().isoformat(),
        'personal_data': {
            'firstname': request.form.get('firstname', '').strip(),
            'lastname': request.form.get('lastname', '').strip(),
            'email': request.form.get('email', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'motivational_letter': request.form.get('motivationalLetter', '').strip()
        },
        'survey_questions': {
            'question_1': request.form.get('requirement_0', ''),
            'question_2': request.form.get('requirement_1', ''),
            'question_3': request.form.get('requirement_2', ''),
            'question_4': request.form.get('requirement_3', ''),
            'question_5': request.form.get('requirement_4', '')
        },
        'documents': {
            'cv': [],
            'other': []
        }
    }
    
    # Validate required fields
    errors = []
    if not form_data['personal_data']['firstname']:
        errors.append('First name is required')
    if not form_data['personal_data']['lastname']:
        errors.append('Last name is required')
    if not form_data['personal_data']['email']:
        errors.append('Email is required')
    if not form_data['personal_data']['phone']:
        errors.append('Phone is required')
    if not form_data['personal_data']['motivational_letter']:
        errors.append('Motivation letter is required')
    
    # Validate survey questions
    for i in range(5):
        if not request.form.get(f'requirement_{i}'):
            errors.append(f'Survey question {i+1} is required')
    
    # Handle CV upload (required)
    cv_files = request.files.getlist('cv')
    
    # Check if we have any valid CV files
    valid_cv_files = [f for f in cv_files if f.filename and f.filename.strip()]
    
    if not valid_cv_files:
        errors.append('CV is required')
    else:
        for file in valid_cv_files:
            file_metadata = save_uploaded_file(file, submission_id)
            if file_metadata:
                form_data['documents']['cv'].append(file_metadata)
            else:
                errors.append(f'Invalid file type for CV: {file.filename}')
    
    # Handle other documents (optional)
    other_files = request.files.getlist('other_documents')
    for file in other_files:
        if file.filename:
            file_metadata = save_uploaded_file(file, submission_id)
            if file_metadata:
                form_data['documents']['other'].append(file_metadata)
            else:
                errors.append(f'Invalid file type: {file.filename}')
    
    # Check file count limits
    if len(form_data['documents']['other']) > 5:
        errors.append('Maximum 5 other documents allowed')
    
    # Return errors if validation failed
    if errors:
        return jsonify({
            'success': False,
            'errors': errors
        }), 400
    
    # Save submission data
    submission_file = app.config['SUBMISSIONS_FOLDER'] / f'{submission_id}.json'
    with open(submission_file, 'w', encoding='utf-8') as f:
        json.dump(form_data, f, indent=2, ensure_ascii=False)
    
    return jsonify({
        'success': True,
        'submission_id': submission_id,
        'message': 'Application submitted successfully'
    })


@app.route('/api/submissions/<submission_id>', methods=['GET'])
def get_submission(submission_id):
    """Retrieve a submission by ID."""
    submission_file = app.config['SUBMISSIONS_FOLDER'] / f'{submission_id}.json'
    
    if not submission_file.exists():
        return jsonify({
            'success': False,
            'error': 'Submission not found'
        }), 404
    
    with open(submission_file, 'r', encoding='utf-8') as f:
        submission_data = json.load(f)
    
    return jsonify({
        'success': True,
        'data': submission_data
    })


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'service': 'JobUp EasyApply Mock'
    })


if __name__ == '__main__':
    # Run the development server
    # Port can be configured via FLASK_RUN_PORT environment variable
    port = int(os.environ.get('FLASK_RUN_PORT', 5000))
    app.run(host='127.0.0.1', port=port, debug=True)
