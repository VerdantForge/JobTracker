# Quick Start Guide

## Run the Mock Server

### 1. Install dependencies
```bash
cd JobApplier.Bot/test/mocks/jobup_easyapply
pip install -r requirements.txt
```

### 2. Start the server
```bash
python app.py
```

The server will be available at: **http://127.0.0.1:5000**

### 3. Open in browser
```bash
# Windows
start http://127.0.0.1:5000

# Or just open in your browser manually
```

## Test the Mock

### Option 1: Manual Testing
1. Open http://127.0.0.1:5000 in your browser
2. Fill out the form manually
3. Test the collapsible sections
4. Upload files
5. Submit the form

### Option 2: Automated Testing
```bash
# In a new terminal (with server running)
python test_mock.py
```

## Key Features for Bot Testing

✅ **Collapsible CV Section** - Tests bot's ability to expand/click sections  
✅ **Collapsible Other Documents Section** - Tests navigation of multiple collapsible areas  
✅ **File Upload** - Tests file selection and upload  
✅ **Segmented Controls** - Tests clicking Yes/No buttons  
✅ **Form Validation** - Tests error handling  
✅ **Submission Tracking** - Verify bot completed the form successfully  

## Verify Bot Submissions

After your bot runs, check submissions:

```bash
# List all submissions
ls submissions/

# View a specific submission
cat submissions/<submission-id>.json

# Check uploaded files
ls uploads/
```

## Next Steps

See **USAGE.md** for detailed documentation including:
- API endpoints
- Form validation rules  
- Troubleshooting
- Development notes
