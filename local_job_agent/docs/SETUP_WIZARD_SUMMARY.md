# Setup Wizard - Complete Implementation

## ✅ Feature Implemented

Created an interactive setup wizard that:
1. **Asks for resume** - User provides resume file path
2. **Parses resume** - Uses existing ResumeParser to extract information
3. **LLM-based questions** - Uses AI to ask relevant questions based on resume
4. **Collects preferences** - Location, job titles, form-filling information
5. **Saves configuration** - Updates config.json and creates questions.yaml

## 📁 Files Created

### 1. `setup_wizard.py`
Complete interactive setup wizard implementation with:
- Resume parsing integration
- LLM-based question generation
- Interactive question answering
- Configuration file generation
- Error handling and validation

### 2. `README_SETUP_WIZARD.md`
Complete documentation for the setup wizard including:
- How to run
- What it does
- Example sessions
- Troubleshooting

### 3. `QUICK_START_GUIDE.md`
Quick start guide for first-time users

## 🔧 Integration

### Updated `main.py`
- Added `check_setup()` function
- Automatically prompts to run setup wizard if config is missing
- Integrated at the start of `main()` function

## 🚀 How It Works

### Flow:
```
1. User runs: python main.py
2. System checks if config/questions.yaml exists
3. If not, prompts: "Run setup wizard? (y/n)"
4. If yes, runs setup_wizard.py
5. Wizard asks for resume → parses it
6. LLM generates questions based on resume
7. User answers questions interactively
8. Wizard saves to config.json and questions.yaml
9. Main application continues with saved config
```

## 📋 What Gets Saved

### config.json Updates:
```json
{
  "personal_info": {
    "name": "John Doe",  // From resume
    "email": "john@example.com",  // From resume
    "phone": "+1234567890"  // From resume
  },
  "job_titles": ["Software Engineer", "Full Stack Developer"],
  "locations": ["Bangalore", "Remote"]
}
```

### config/questions.yaml Created:
```yaml
questions:
  "Do you have work authorization?": "Yes"
  "Do you require visa sponsorship?": "No"
  "How many years of experience?": "5"
  ...

patterns:
  - pattern: ".*authorization.*work.*"
    answer: "Yes"
    case_sensitive: false
  ...
```

## 🎯 Key Features

1. **Resume-Based Questions**
   - LLM analyzes resume
   - Generates relevant questions
   - Focuses on preferences not in resume

2. **Comprehensive Form-Filling Setup**
   - Work authorization
   - Visa sponsorship
   - Experience level
   - Relocation willingness
   - Salary expectations
   - Notice period
   - Availability

3. **Smart Question Generation**
   - Uses LLM to ask only relevant questions
   - Based on resume content
   - Avoids redundant questions

4. **Error Handling**
   - Graceful fallbacks if resume parsing fails
   - Continues with manual questions
   - Validates all inputs

5. **Automatic Integration**
   - Runs automatically on first launch
   - Can be run manually: `python setup_wizard.py`
   - Saves to proper configuration files

## 📝 Usage

### First Time:
```bash
python main.py
# Setup wizard will run automatically
```

### Manual Setup:
```bash
python setup_wizard.py
# Then run main application
python main.py
```

### Re-run Setup:
```bash
python setup_wizard.py
# Updates existing configuration files
```

## ✅ Benefits

1. **User-Friendly** - Interactive, step-by-step process
2. **Intelligent** - LLM asks relevant questions
3. **Comprehensive** - Covers all needed information
4. **Automatic** - Runs on first launch
5. **Flexible** - Can skip questions, edit files later

## 🔄 Next Steps

The setup wizard is complete and ready to use! Users can:
1. Run `python main.py` and it will prompt for setup
2. Answer questions interactively
3. Configuration will be saved automatically
4. Agent will use saved configuration for job applications

