# 🚀 Advanced Job Search Agent

An intelligent, multi-platform job search agent that helps you find relevant job opportunities across multiple sources with advanced filtering, ranking, and analysis capabilities.

## ✨ Features

- **🔍 Multi-Platform Search**: Search across GitHub Jobs, Indeed, Stack Overflow, and more
- **🧠 Intelligent Filtering**: Advanced filtering based on experience level, job type, salary, and preferences
- **📊 Smart Ranking**: Relevance scoring based on keywords, skills, and job requirements
- **💾 Job Management**: Save interesting jobs and track your search history
- **📁 Export Options**: Export results in JSON or CSV format
- **⚙️ Customizable Preferences**: Set your skills, salary range, and location preferences
- **📈 Analytics**: Get detailed statistics about your job search results
- **🖥️ Interactive CLI**: User-friendly command-line interface
- **🌐 Web Scraping**: Enhanced data extraction from job postings

## 🛠️ Installation

### Prerequisites

- Python 3.7 or higher
- pip package manager

### Setup

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the interactive script**:
   ```bash
   python interactive_job_search.py
   ```

## 🚀 Quick Start

### Option 1: Interactive Mode (Recommended for beginners)

```bash
python interactive_job_search.py
```

This will launch an interactive menu where you can:
- Search for jobs with guided prompts
- Update your preferences
- View search history
- Manage saved jobs
- Export results

### Option 2: Command Line Interface

```bash
# Basic search
python advanced_job_agent.py --keywords python developer --location remote

# Advanced search with filters
python advanced_job_agent.py \
  --keywords python software engineer \
  --location "san francisco" \
  --experience mid \
  --type full-time \
  --max-results 30 \
  --sources github_jobs indeed \
  --export-format csv \
  --show-stats
```

### Option 3: Python Script

```python
from advanced_job_agent import AdvancedJobSearchAgent

# Initialize the agent
agent = AdvancedJobSearchAgent()

# Search for jobs
jobs = agent.search_jobs(
    keywords=["python", "developer"],
    location="remote",
    experience_level="mid",
    max_results=20
)

# Display results
agent.display_jobs(jobs)

# Save interesting jobs
agent.save_job(jobs[0])

# Export results
agent.export_jobs(jobs, "my_jobs.json")
```

## 📋 Configuration

The agent uses a configuration file (`job_search_config.json`) to store your preferences. You can modify this file directly or use the interactive interface.

### Key Configuration Options

```json
{
  "user_preferences": {
    "keywords": ["python", "software engineer", "developer"],
    "locations": ["remote", "san francisco", "new york"],
    "experience_level": "mid",
    "job_type": "full-time",
    "salary_range": {"min": 80000, "max": 150000},
    "skills": ["python", "javascript", "react", "aws"],
    "industries": ["technology", "fintech", "healthcare"]
  },
  "search_sources": {
    "github_jobs": true,
    "indeed": true,
    "stack_overflow": true
  }
}
```

## 🔍 Search Sources

### Currently Supported

- **GitHub Jobs**: Real-time job postings from GitHub's job board
- **Indeed**: Job listings from Indeed (simulated for demo)
- **Stack Overflow**: Developer jobs from Stack Overflow
- **Generic Sources**: Framework for adding other job boards

### Adding New Sources

To add a new job source, extend the `AdvancedJobSearchAgent` class:

```python
def search_new_source(self, keywords, location, max_results):
    """Search a new job source"""
    # Implement your search logic here
    # Return a list of JobPosting objects
    pass
```

## 📊 Job Data Structure

Each job posting contains comprehensive information:

```python
@dataclass
class JobPosting:
    title: str                    # Job title
    company: str                  # Company name
    location: str                 # Job location
    description: str              # Full job description
    salary: Optional[str]         # Salary information
    requirements: List[str]       # Job requirements
    benefits: List[str]           # Company benefits
    posted_date: str              # When the job was posted
    application_url: str          # Application link
    source: str                   # Source platform
    job_id: str                   # Unique identifier
    skills_required: List[str]    # Required skills
    experience_level: str         # Junior/Mid/Senior
    job_type: str                 # Full-time/Part-time/Contract
    remote_work: bool             # Remote work option
    company_size: str             # Startup/Mid-size/Enterprise
    industry: str                 # Industry category
    contact_email: str            # Contact email
    phone: str                    # Contact phone
    score: float                  # Relevance score
```

## 🧠 How It Works

### 1. Search Process
- **Multi-source aggregation**: Searches multiple job platforms simultaneously
- **Rate limiting**: Respects platform limits to avoid being blocked
- **Error handling**: Gracefully handles API failures and network issues

### 2. Filtering System
- **Experience matching**: Filters jobs based on your experience level
- **Keyword relevance**: Matches job descriptions against your search terms
- **Salary filtering**: Filters by your preferred salary range
- **Remote work**: Considers your remote work preferences

### 3. Ranking Algorithm
The relevance score is calculated using multiple factors:
- **Title match** (highest weight): 15 points
- **Skills match**: 8 points
- **Description match**: 3 points
- **Recent posting**: 1-5 points
- **Remote work**: 3 points
- **Company preferences**: 2 points
- **Industry match**: 2 points

### 4. Data Extraction
- **Requirements parsing**: Uses regex patterns to extract job requirements
- **Benefits detection**: Identifies common benefits in job descriptions
- **Salary extraction**: Parses salary information from text
- **Contact information**: Extracts emails and phone numbers

## 📁 File Structure

```
job_search_agent/
├── job_search_agent.py          # Basic job search agent
├── advanced_job_agent.py        # Advanced agent with web scraping
├── interactive_job_search.py    # Interactive CLI interface
├── job_search_config.json       # Configuration file
├── requirements.txt             # Python dependencies
└── README.md                   # This file
```

## 🎯 Use Cases

### For Job Seekers
- **Active job hunting**: Find new opportunities matching your criteria
- **Market research**: Understand salary ranges and skill requirements
- **Company research**: Discover companies in your target industries
- **Skill gap analysis**: Identify skills in high demand

### For Recruiters
- **Market analysis**: Understand job market trends
- **Competitive research**: Monitor competitor job postings
- **Talent sourcing**: Identify potential candidates

### For Researchers
- **Job market analysis**: Study employment trends
- **Skill demand analysis**: Track in-demand skills
- **Geographic analysis**: Study job distribution by location

## ⚠️ Important Notes

### Rate Limiting
- The agent includes built-in delays between requests
- Respects platform terms of service
- Use responsibly to avoid being blocked

### Data Accuracy
- Job data is extracted from public sources
- Information may be incomplete or outdated
- Always verify details on the original job posting

### Legal Considerations
- Respect robots.txt and terms of service
- Don't overload job board servers
- Use for personal job search purposes only

## 🚀 Advanced Usage

### Custom Search Filters

```python
# Create custom filters
def custom_filter(job):
    return (
        "python" in job.description.lower() and
        job.salary and "100000" in job.salary and
        job.remote_work
    )

# Apply custom filter
filtered_jobs = [job for job in all_jobs if custom_filter(job)]
```

### Batch Processing

```python
# Search multiple locations
locations = ["remote", "san francisco", "new york", "austin"]
all_jobs = []

for location in locations:
    jobs = agent.search_jobs(
        keywords=["python", "developer"],
        location=location,
        max_results=20
    )
    all_jobs.extend(jobs)

# Remove duplicates
unique_jobs = {job.job_id: job for job in all_jobs}.values()
```

### Scheduled Searches

```python
import schedule
import time

def daily_job_search():
    agent = AdvancedJobSearchAgent()
    jobs = agent.search_jobs(
        keywords=["python", "developer"],
        location="remote",
        max_results=10
    )
    agent.export_jobs(jobs, f"daily_jobs_{time.strftime('%Y%m%d')}.json")

# Run daily at 9 AM
schedule.every().day.at("09:00").do(daily_job_search)

while True:
    schedule.run_pending()
    time.sleep(60)
```

## 🐛 Troubleshooting

### Common Issues

1. **Import errors**: Make sure all dependencies are installed
2. **API rate limits**: Reduce search frequency or use fewer sources
3. **Network errors**: Check your internet connection
4. **Configuration errors**: Verify your config file format

### Debug Mode

Enable debug output by modifying the agent:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🤝 Contributing

Contributions are welcome! Here are some areas for improvement:

- **New job sources**: Add support for more job boards
- **Enhanced filtering**: Improve the filtering algorithms
- **Better parsing**: Enhance data extraction from job descriptions
- **UI improvements**: Create a web interface or GUI
- **Machine learning**: Add ML-based job recommendations

## 📄 License

This project is for educational and personal use. Please respect the terms of service of any job boards you access.

## 🙏 Acknowledgments

- GitHub Jobs API for providing job data
- Beautiful Soup for web scraping capabilities
- The open-source community for various Python libraries

## 📞 Support

If you encounter issues or have questions:

1. Check the troubleshooting section above
2. Review the configuration file
3. Test with a simple search first
4. Check your internet connection and firewall settings

---

**Happy job hunting! 🚀**

*Remember: The best job is the one that matches your skills, interests, and career goals. Use this tool to find opportunities that align with your professional journey.*

