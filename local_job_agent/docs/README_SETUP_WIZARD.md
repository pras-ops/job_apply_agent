# Setup Wizard - Interactive Configuration

## Overview

The Setup Wizard is an interactive tool that helps you configure the job application agent by:
1. Reading your resume
2. Using LLM to ask relevant questions based on your resume
3. Collecting location and job preferences
4. Gathering form-filling information
5. Saving everything to configuration files

## How to Run

### Option 1: Run Setup Wizard Before Main Application

```bash
# Run the setup wizard
python setup_wizard.py

# Then run the main application
python main.py
```

### Option 2: Integrate into Main Application

The setup wizard can be called from `main.py` to run automatically on first launch or when config is missing.

## What It Does

### Step 1: Resume Input
- Asks for your resume file path
- Supports: .txt, .pdf, .docx formats
- Parses resume to extract information

### Step 2: LLM-Based Questions
- Uses AI to analyze your resume
- Generates 3-5 relevant questions
- Questions focus on preferences not in resume

### Step 3: Location & Job Preferences
- Asks for preferred job locations
- Asks for job titles you're looking for

### Step 4: Form-Filling Information
- Work authorization status
- Visa sponsorship requirements
- Years of experience
- Relocation willingness
- Expected salary
- Notice period
- Availability/start date

### Step 5: Save Configuration
- Updates `config.json` with:
  - Personal information (name, email, phone from resume)
  - Job titles
  - Preferred locations
- Creates/Updates `config/questions.yaml` with:
  - Question-answer mappings for form filling
  - Pattern-based answers
  - Default answers

## Example Session

```
🚀 JOB APPLICATION AGENT - SETUP WIZARD
======================================================================

This wizard will help you configure the job application agent.
It will ask questions based on your resume and preferences.

Please provide the path to your resume file:
  (Supported formats: .txt, .pdf, .docx)

Resume file path: ./resume.pdf

📄 Parsing your resume...
✓ Resume parsed successfully!
  - Name: John Doe
  - Skills: Python, JavaScript, React...

🤖 Asking questions based on your resume...

======================================================================
📋 PLEASE ANSWER THE FOLLOWING QUESTIONS
======================================================================

Preferred company size? (Startup/Medium/Large/Any): Large
Remote work preference? (Yes/No/Hybrid): Yes

======================================================================
📍 LOCATION AND JOB PREFERENCES
======================================================================

Preferred job location(s) (comma-separated, e.g., 'Bangalore, Remote'): Bangalore, Remote
Job titles you're looking for (comma-separated): Software Engineer, Full Stack Developer

======================================================================
📝 FORM FILLING INFORMATION
======================================================================

These answers will be used to automatically fill job application forms.

Do you have work authorization in your target country? (Yes/No): Yes
Do you require visa sponsorship? (Yes/No): No
How many years of professional experience do you have? (number): 5
Are you willing to relocate? (Yes/No/If Required): If Required
What is your expected salary range?: Based on market rate
What is your notice period?: 2 weeks
When can you start?: 2 weeks

======================================================================
💾 SAVING CONFIGURATION
======================================================================

✓ Updated config.json
✓ Created/Updated config/questions.yaml

✅ Setup completed successfully!

Configuration files created:
  - config.json (updated)
  - config/questions.yaml (created)

You can now run the job application agent!
```

## Files Created/Updated

### config.json
```json
{
  "personal_info": {
    "name": "John Doe",
    "email": "john.doe@example.com",
    "phone": "+1234567890"
  },
  "job_titles": [
    "Software Engineer",
    "Full Stack Developer"
  ],
  "locations": [
    "Bangalore",
    "Remote"
  ]
}
```

### config/questions.yaml
```yaml
questions:
  "Do you have work authorization to work in the United States?": "Yes"
  "Do you require visa sponsorship?": "No"
  "Are you willing to relocate?": "If Required"
  "What is your expected salary?": "Based on market rate"
  "What is your notice period?": "2 weeks"
  "When can you start?": "2 weeks"
  "How many years of experience do you have?": "5"
  "Years of experience": "5"

patterns:
  - pattern: ".*authorization.*work.*"
    answer: "Yes"
    case_sensitive: false
  - pattern: ".*visa.*sponsorship.*"
    answer: "No"
    case_sensitive: false

defaults:
  text: "Please see my resume for details"
  select: ""
  checkbox: false
  number: ""

ai_fallback:
  enabled: true
  model: "llama3.2:3b"
  max_length: 100
```

## Requirements

- Ollama running on http://localhost:11434
- Resume file in supported format
- Python dependencies installed

## Integration with Main Application

You can integrate the setup wizard into `main.py`:

```python
from setup_wizard import SetupWizard
from agent.ollama_client import OllamaClient

# Check if config exists
if not os.path.exists("./config/questions.yaml"):
    print("Running setup wizard for first-time setup...")
    ollama_client = OllamaClient()
    wizard = SetupWizard(ollama_client)
    wizard.run()
```

## Tips

1. **Have your resume ready** - The wizard will ask for the file path
2. **Answer honestly** - These answers will be used in job applications
3. **You can skip questions** - Press Enter and type 'y' to skip
4. **Edit files later** - You can manually edit config.json and questions.yaml after setup

## Troubleshooting

### Ollama Connection Error
- Make sure Ollama is running: `ollama serve`
- Check if it's on the default port: http://localhost:11434
- The wizard will still work but LLM questions will be skipped

### Resume Parsing Error
- Make sure your resume file exists
- Try different formats (.txt is most reliable)
- The wizard will continue with manual questions if parsing fails

### File Permission Error
- Make sure you have write permissions in the project directory
- Check if config/ directory exists or can be created

