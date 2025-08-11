# CrewAI Job Search Automation

This project automates job searching and outreach using CrewAI agents. It searches for job listings and generates personalized LinkedIn messages and cold emails.

## Features

- **Job Search Agent**: Searches for relevant job postings using Serper API
- **LinkedIn Message Drafter**: Creates personalized LinkedIn connection messages
- **Cold Email Composer**: Drafts professional cold emails for job opportunities
- **Sequential Processing**: Ensures proper data flow between agents

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Up API Keys

Create a `.env` file in the project root with your API keys:

```env
SERPER_API_KEY=your_serper_api_key_here
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

**Get API Keys:**
- **Serper API**: Sign up at https://serper.dev/ for web search capabilities
- **OpenRouter API**: Sign up at https://openrouter.ai/ for LLM access

### 3. Run the Application

```bash
python job_search_automation.py
```

## Usage

1. Enter a job title when prompted (e.g., "Software Engineer", "Data Scientist")
2. Enter experience level (entry/mid/senior)
3. The system will:
   - Search for relevant job postings
   - Generate LinkedIn connection messages
   - Create cold emails for each job

## Debugging Issues

### Common Problems:

1. **API Key Errors**: Ensure your `.env` file is in the project root and contains valid API keys
2. **Import Errors**: Make sure all dependencies are installed with `pip install -r requirements.txt`
3. **Search Tool Issues**: Verify your Serper API key is valid and has sufficient credits
4. **LLM Errors**: Check your OpenRouter API key and ensure the model is available

### Key Fixes Applied:

1. **Task Context**: Fixed the context flow between tasks using `context=[search_tasks]`
2. **Input Formatting**: Improved task descriptions with clear JSON output expectations
3. **Error Handling**: Added try-catch blocks and better error reporting
4. **Agent Configuration**: Added `allow_delegation=False` to prevent delegation issues
5. **Result Formatting**: Added a `format_results()` function for better output display

## Output Format

The system returns structured data including:
- Job listings with title, company, location, and URL
- LinkedIn messages for each job
- Cold emails with subject and body for each job

## Troubleshooting

If you encounter issues:

1. Check your API keys are valid and have sufficient credits
2. Ensure all dependencies are installed correctly
3. Verify your internet connection for web searches
4. Check the console output for specific error messages

## Dependencies

- `crewai`: Main framework for agent orchestration
- `crewai-tools`: Tools for web search and website scraping
- `python-dotenv`: Environment variable management
- `requests`: HTTP requests for API calls
- `beautifulsoup4`: HTML parsing for web scraping
- `lxml`: XML/HTML parser 