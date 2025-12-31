# Quick Start Guide - Setup Wizard

## First Time Setup

When you run the job application agent for the first time, you'll be guided through an interactive setup process.

### Step 1: Run the Application

```bash
python main.py
```

If this is your first run, the setup wizard will automatically start.

### Step 2: Setup Wizard Process

The wizard will:

1. **Ask for your resume**
   - Provide the path to your resume file (.txt, .pdf, or .docx)
   - The wizard will parse it to extract your information

2. **Ask LLM-generated questions**
   - Based on your resume, the AI will ask 3-5 relevant questions
   - These help fill in preferences not covered in your resume

3. **Collect location and job preferences**
   - Preferred job locations (e.g., "Bangalore, Remote")
   - Job titles you're looking for (e.g., "Software Engineer, Full Stack Developer")

4. **Gather form-filling information**
   - Work authorization status
   - Visa sponsorship requirements
   - Years of experience
   - Relocation willingness
   - Expected salary
   - Notice period
   - Availability/start date

5. **Save configuration**
   - Updates `config.json` with your preferences
   - Creates `config/questions.yaml` with form-filling answers

### Step 3: Run the Agent

After setup is complete, the agent will start automatically, or you can run:

```bash
python main.py
```

## Manual Setup

If you prefer to run the setup wizard separately:

```bash
python setup_wizard.py
```

Then run the main application:

```bash
python main.py
```

## What Gets Saved

### config.json
- Personal information (name, email, phone from resume)
- Job titles
- Preferred locations
- Resume path

### config/questions.yaml
- Question-answer mappings for automatic form filling
- Pattern-based answers (regex matching)
- Default answers for unknown questions
- AI fallback settings

## Example Setup Session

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

...

======================================================================
📍 LOCATION AND JOB PREFERENCES
======================================================================

Preferred job location(s) (comma-separated): Bangalore, Remote

Job titles you're looking for (comma-separated): Software Engineer, Full Stack Developer

======================================================================
📝 FORM FILLING INFORMATION
======================================================================

Do you have work authorization? (Yes/No): Yes
Do you require visa sponsorship? (Yes/No): No
How many years of experience? (number): 5
...

======================================================================
💾 SAVING CONFIGURATION
======================================================================

✓ Updated config.json
✓ Created/Updated config/questions.yaml

✅ Setup completed successfully!
```

## After Setup

Once setup is complete:
1. Your preferences are saved in `config.json`
2. Form-filling answers are in `config/questions.yaml`
3. You can run `python main.py` to start the agent
4. The agent will use your saved preferences automatically

## Updating Configuration

You can edit the configuration files manually:

- `config.json` - Main configuration
- `config/questions.yaml` - Form-filling answers

Or run the setup wizard again:

```bash
python setup_wizard.py
```

## Tips

1. **Be accurate** - Answers will be used in real job applications
2. **You can skip questions** - Press Enter and type 'y' to skip
3. **Edit later** - Configuration files can be edited manually
4. **Resume format** - .txt files work best, .pdf and .docx are also supported

## Troubleshooting

### Ollama Not Running
If Ollama is not running, the wizard will still work but LLM-based questions will be skipped. Make sure Ollama is running:

```bash
ollama serve
```

### Resume Parsing Error
If resume parsing fails, the wizard will continue with manual questions. Make sure your resume file exists and is in a supported format.

### File Permission Error
Make sure you have write permissions in the project directory. The wizard needs to create/update configuration files.

