# JobUp EasyApply Form Mock - Usage Guide

This is a minimal Flask web application that mimics the JobUp EasyApply form for testing the JobApplier bot.

## Features

### Form Sections
1. **Personal Data**: First name, last name, email, phone, motivation letter
2. **Survey Questions**: 5 yes/no questions with segmented controls
3. **Documents**: Two collapsible file upload sections
   - **CV Section** (Required): Single file upload, collapsible
   - **Other Documents** (Optional): Multiple file upload (max 5), collapsible

### Key Testing Features
- Both document sections start collapsed - perfect for testing bot navigation
- File upload validation (format and size checks)
- Form validation (required fields)
- Real file storage for verification
- Submission tracking with unique IDs
- API endpoints for retrieving submission data

## Installation

### Option 1: Using pip (Recommended)
```bash
cd JobApplier.Bot/test/mocks/jobup_easyapply
pip install -r requirements.txt
```

### Option 2: Using uv (if you have it)
```bash
cd JobApplier.Bot/test/mocks/jobup_easyapply
uv pip install -r requirements.txt
```

## Running the Server

### Start the server
```bash
cd JobApplier.Bot/test/mocks/jobup_easyapply
python app.py
```

The server will start at `http://127.0.0.1:5000`

### Access the form
Open your browser to:
- Main form: `http://127.0.0.1:5000/`
- With job ID: `http://127.0.0.1:5000/application/create/{job_id}/`

## API Endpoints

### 1. Form Page
- **URL**: `GET /` or `GET /application/create/<job_id>/`
- **Description**: Renders the application form HTML
- **Response**: HTML page with the form

### 2. Submit Application
- **URL**: `POST /api/submit`
- **Description**: Submits the application with all data and files
- **Request**: multipart/form-data with:
  - Personal data fields
  - Survey question responses
  - CV file(s)
  - Other document files (optional)
- **Response**: JSON with submission ID
```json
{
  "success": true,
  "submission_id": "uuid-here",
  "message": "Application submitted successfully"
}
```

### 3. Get Submission
- **URL**: `GET /api/submissions/<submission_id>`
- **Description**: Retrieves a previously submitted application
- **Response**: JSON with full submission data
```json
{
  "success": true,
  "data": {
    "submission_id": "uuid-here",
    "submitted_at": "ISO-timestamp",
    "personal_data": {...},
    "survey_questions": {...},
    "documents": {...}
  }
}
```

### 4. Health Check
- **URL**: `GET /api/health`
- **Description**: Check if the server is running
- **Response**: 
```json
{
  "status": "healthy",
  "service": "JobUp EasyApply Mock"
}
```

## File Structure

```
jobup_easyapply/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── USAGE.md              # This file
├── templates/
│   └── application_form.html  # Form HTML template
├── static/
│   ├── styles.css        # Form styling
│   └── upload-icon.svg   # Upload icon asset
├── uploads/              # Uploaded files (created at runtime)
└── submissions/          # Submission JSON files (created at runtime)
```

## Testing with the Bot

### Bot Navigation Challenges
The form is designed to test the bot's ability to:
1. **Expand collapsed sections**: Both CV and other documents sections start collapsed
2. **Handle file uploads**: Click dropzone, select files
3. **Fill form fields**: Text inputs, textarea, segmented controls
4. **Submit the form**: Click the submit button

### Sample Bot Test Flow
1. Navigate to `http://127.0.0.1:5000/`
2. Fill personal data fields
3. Answer all 5 survey questions (click Yes/No buttons)
4. **Click to expand CV section**
5. Click dropzone to upload CV file
6. **Click to expand Other Documents section** (optional)
7. Upload additional files (optional)
8. Click "Review and apply" button
9. Verify success message with submission ID

### Verifying Submissions
After a bot run, you can verify the submission:

```bash
# List all submissions
ls JobApplier.Bot/test/mocks/jobup_easyapply/submissions/

# View submission data
cat JobApplier.Bot/test/mocks/jobup_easyapply/submissions/<submission-id>.json

# View uploaded files
ls JobApplier.Bot/test/mocks/jobup_easyapply/uploads/
```

Or use the API:
```bash
curl http://127.0.0.1:5000/api/submissions/<submission-id>
```

## Form Validation Rules

### Required Fields
- First name
- Last name
- Email
- Phone
- Motivation letter (max 2500 characters)
- All 5 survey questions
- CV file (at least 1, exactly 1)

### Optional Fields
- Other documents (0-5 files)

### File Constraints
- **Allowed formats**: doc, docx, pdf, jpeg, jpg, png
- **Maximum total size**: 20 MB
- **CV**: Exactly 1 file required
- **Other documents**: Maximum 5 files

## Stopping the Server

Press `Ctrl+C` in the terminal where the server is running.

## Troubleshooting

### Port already in use
If port 5000 is already in use, edit `app.py` and change the port:
```python
app.run(host='127.0.0.1', port=5001, debug=True)  # Changed to 5001
```

### Templates not found
Make sure you're running the server from the `jobup_easyapply` directory:
```bash
cd JobApplier.Bot/test/mocks/jobup_easyapply
python app.py
```

### File upload fails
- Check file format is allowed
- Check total file size doesn't exceed 20 MB
- Ensure `uploads/` directory exists (created automatically)

## Development Notes

### Adding More Survey Questions
Edit `templates/application_form.html` and add more question groups. Update `app.py` to validate the additional questions.

### Customizing Validation
Edit the `submit_application()` function in `app.py` to modify validation rules.

### Styling Changes
Edit `static/styles.css` to customize the form appearance.
