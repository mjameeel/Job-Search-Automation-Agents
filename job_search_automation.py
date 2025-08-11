from crewai import Agent, Task, Crew, Process
from crewai_tools import WebsiteSearchTool, SerperDevTool
from dotenv import load_dotenv
import os
import warnings
import json

warnings.filterwarnings("ignore", category=DeprecationWarning)
load_dotenv()

# Set API Keys
os.environ["SERPER_API_KEY"] = os.getenv("SERPER_API_KEY")
os.environ["OPENROUTER_API_KEY"] = os.getenv("OPENROUTER_API_KEY")
os.environ["OPENAI_API_KEY"] = os.environ["OPENROUTER_API_KEY"]
os.environ["OPENAI_API_BASE"] = "https://openrouter.ai/api/v1"
os.environ["OPENAI_MODEL"] = "openchat/openchat-3.5"

# Tools
search_tool = SerperDevTool()
web_tool = WebsiteSearchTool()

#..........................................
# Agents
#..........................................
job_searcher = Agent(
    role="Job Search Specialist",
    goal="Find relevant job listings for a given title and experience level",
    backstory="You excel at navigating job platforms and parsing listings with precision. You search for job postings and return them in a structured format.",
    tools=[search_tool, web_tool],
    verbose=True,
    allow_delegation=False
)

linkedin_drafter = Agent(
    role="LinkedIn Message Drafter",
    goal="Draft personalized LinkedIn connection messages for job opportunities",
    backstory="You craft concise, professional outreach messages tailored to job listings. You create engaging messages that reference specific job details.",
    verbose=True,
    allow_delegation=False
)

email_drafter = Agent(
    role="Cold Email Composer",
    goal="Draft formal cold emails for job opportunities",
    backstory="You write clear and respectful cold emails that make great first impressions. You reference specific job details and company information.",
    verbose=True,
    allow_delegation=False
)

#................................................
# Tasks
#................................................
search_tasks = Task(
    description="""Search for job roles with title '{title}' at {experience_level} level. 
    Use the search tools to find relevant job postings on platforms like LinkedIn, Indeed, Glassdoor, etc.
    
    For each job found, extract:
    - Job title
    - Company name
    - Location
    - Job URL or posting link
    
    Return the results as a JSON array with this structure:
    [
        {{
            "title": "Job Title",
            "company": "Company Name", 
            "location": "Location",
            "url": "Job URL"
        }}
    ]
    
    Focus on finding 3-5 relevant job postings that match the criteria.""",
    expected_output="A JSON array of job entries with title, company, location, and URL",
    agent=job_searcher,
    output_key="jobs"
)

linkedin_tasks = Task(
    description="""Using the job listings from the previous task, create personalized LinkedIn connection messages for each job.
    
    For each job in the list, write a professional LinkedIn message that:
    - References the specific job title and company
    - Mentions the experience level
    - Is concise (2-3 sentences max)
    - Invites further discussion
    - Sounds natural and professional
    
    Return the messages as a JSON array with this structure:
    [
        {{
            "job_title": "Job Title",
            "company": "Company Name",
            "message": "Your LinkedIn message text here"
        }}
    ]""",
    expected_output="A JSON array of LinkedIn messages with job details and message text",
    agent=linkedin_drafter,
    context=[search_tasks]
)

email_tasks = Task(
    description="""Using the job listings from the search task, create professional cold emails for each job.
    
    For each job in the list, write a formal cold email that:
    - Addresses a hiring manager professionally
    - References the specific job title and company
    - Mentions relevant experience level
    - Is concise but comprehensive (3-4 sentences)
    - Includes a clear call to action
    - Maintains professional tone
    
    Return the emails as a JSON array with this structure:
    [
        {{
            "job_title": "Job Title",
            "company": "Company Name", 
            "email_subject": "Subject line",
            "email_body": "Full email body text"
        }}
    ]""",
    expected_output="A JSON array of cold emails with job details, subject, and body",
    agent=email_drafter,
    context=[search_tasks]
)

# Crew
crew = Crew(
    agents=[job_searcher, linkedin_drafter, email_drafter],
    tasks=[search_tasks, linkedin_tasks, email_tasks],
    process=Process.sequential,
    verbose=True
)

# Runner
def run_job_automation(title: str, experience_level: str):
    """
    Run the job automation crew with the given job title and experience level.
    
    Args:
        title (str): The job title to search for
        experience_level (str): The experience level (e.g., "entry", "mid", "senior")
    
    Returns:
        dict: Results from the crew execution
    """
    try:
        result = crew.kickoff(
            inputs={"title": title, "experience_level": experience_level}
        )
        return result
    except Exception as e:
        print(f"Error running job automation: {e}")
        return {"error": str(e)}

def format_results(result):
    """
    Format the crew results for better readability.
    
    Args:
        result: The result from crew.kickoff() (CrewOutput object)
    
    Returns:
        str: Formatted output
    """
    # Handle error case
    if hasattr(result, 'error') and result.error:
        return f"Error: {result.error}"
    
    output = "=== JOB SEARCH AUTOMATION RESULTS ===\n\n"
    
    # Get the raw result data
    try:
        # Try to access the result as a dictionary first
        if hasattr(result, '__dict__'):
            result_data = result.__dict__
        elif hasattr(result, 'raw'):
            result_data = result.raw
        else:
            # If it's already a dict-like object
            result_data = result
    except:
        result_data = {}
    
    # Extract jobs from the result
    jobs = []
    if hasattr(result, 'jobs'):
        jobs = result.jobs
    elif 'jobs' in result_data:
        jobs = result_data['jobs']
    
    if jobs:
        try:
            if isinstance(jobs, str):
                jobs = json.loads(jobs)
        except:
            pass
        
        if isinstance(jobs, list):
            output += f"Found {len(jobs)} job listings:\n"
            for i, job in enumerate(jobs, 1):
                if isinstance(job, dict):
                    output += f"{i}. {job.get('title', 'N/A')} at {job.get('company', 'N/A')}\n"
                    output += f"   Location: {job.get('location', 'N/A')}\n"
                    output += f"   URL: {job.get('url', 'N/A')}\n\n"
    
    # Extract LinkedIn messages
    linkedin_messages = []
    if hasattr(result, 'linkedin_messages'):
        linkedin_messages = result.linkedin_messages
    elif 'linkedin_messages' in result_data:
        linkedin_messages = result_data['linkedin_messages']
    
    if linkedin_messages:
        try:
            if isinstance(linkedin_messages, str):
                linkedin_messages = json.loads(linkedin_messages)
        except:
            pass
        
        if isinstance(linkedin_messages, list):
            output += "=== LINKEDIN MESSAGES ===\n"
            for i, msg in enumerate(linkedin_messages, 1):
                if isinstance(msg, dict):
                    output += f"{i}. For {msg.get('job_title', 'N/A')} at {msg.get('company', 'N/A')}:\n"
                    output += f"   {msg.get('message', 'N/A')}\n\n"
    
    # Extract cold emails
    cold_emails = []
    if hasattr(result, 'cold_emails'):
        cold_emails = result.cold_emails
    elif 'cold_emails' in result_data:
        cold_emails = result_data['cold_emails']
    
    if cold_emails:
        try:
            if isinstance(cold_emails, str):
                cold_emails = json.loads(cold_emails)
        except:
            pass
        
        if isinstance(cold_emails, list):
            output += "=== COLD EMAILS ===\n"
            for i, email in enumerate(cold_emails, 1):
                if isinstance(email, dict):
                    output += f"{i}. For {email.get('job_title', 'N/A')} at {email.get('company', 'N/A')}:\n"
                    output += f"   Subject: {email.get('email_subject', 'N/A')}\n"
                    output += f"   Body: {email.get('email_body', 'N/A')}\n\n"
    
    # If no structured data found, show the raw result
    if output == "=== JOB SEARCH AUTOMATION RESULTS ===\n\n":
        output += "Raw result:\n"
        output += str(result) + "\n"
    
    return output

if __name__ == "__main__":
    print("=== CrewAI Job Search Automation ===\n")
    
    # Get user input
    t = input("Enter job title: ").strip()
    if not t:
        print("Job title is required!")
        exit(1)
    
    lvl = input("Enter experience level (entry/mid/senior): ").strip()
    if not lvl:
        lvl = "mid"  # Default to mid-level
    
    print(f"\nSearching for {lvl}-level {t} positions...\n")
    
    # Run the automation
    result = run_job_automation(t, lvl)
    
    # Format and display results
    formatted_output = format_results(result)
    print(formatted_output)
    
    # Also print the raw result for debugging
    print("\n=== DEBUG INFO ===")
    print(f"Result type: {type(result)}")
    print(f"Result attributes: {dir(result) if hasattr(result, '__dict__') else 'No __dict__'}")
    if hasattr(result, '__dict__'):
        print(f"Result dict: {result.__dict__}") 