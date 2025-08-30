# 🚀 AI-Powered Resume-Based Job Search Agent

An intelligent, automated job search and application system that analyzes your resume, finds relevant jobs from the last week, and automatically applies on your behalf with comprehensive reporting.

## ✨ **Revolutionary Features**

### 🔍 **Smart Resume Analysis**
- **Multi-format Support**: PDF, DOCX, TXT resume parsing
- **Intelligent Extraction**: Skills, experience, education, projects, certifications
- **Profile Building**: Automatic creation of comprehensive candidate profile
- **Skill Mapping**: Intelligent matching of skills to job requirements

### 🎯 **Intelligent Job Matching**
- **Resume-Based Search**: Jobs automatically matched to your profile
- **Recent Jobs Only**: Focuses on jobs posted in the last 7 days
- **Multi-Platform Search**: GitHub Jobs, Indeed, Stack Overflow, and more
- **Smart Filtering**: Experience level, salary range, location preferences
- **Relevance Scoring**: AI-powered job ranking based on profile match

### 🤖 **Auto-Application System**
- **Automatic Form Filling**: Completes job applications using your resume data
- **Smart Field Mapping**: Recognizes various application form layouts
- **Cover Letter Generation**: Personalized cover letters for each application
- **Rate Limiting**: Respects job board policies and avoids detection
- **Error Handling**: Graceful handling of application failures

### 📊 **Comprehensive Reporting**
- **Daily Reports**: Complete summary of applications and results
- **Application Tracking**: Real-time status of all applications
- **Analytics Dashboard**: Success rates, company statistics, trends
- **Export Options**: Download reports in JSON/CSV formats
- **Performance Metrics**: Detailed insights into your job search

### 🌐 **Modern Web Interface**
- **Beautiful UI**: Modern, responsive design with drag-and-drop
- **Real-time Updates**: Live application status and progress
- **Mobile Friendly**: Works seamlessly on all devices
- **Interactive Dashboard**: Easy-to-use interface for all features

## 🛠️ **Installation & Setup**

### **Prerequisites**
- Python 3.8 or higher
- Chrome browser (for auto-application)
- Internet connection for job searching

### **Quick Start**

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ai-job-search-agent
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Install spaCy language model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

4. **Run the web application**
   ```bash
   python web_app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## 🚀 **How It Works**

### **1. Resume Upload & Analysis**
```
Resume Upload → Text Extraction → Information Parsing → Profile Creation
     ↓
- Extract skills, experience, education
- Calculate years of experience
- Identify target roles
- Parse contact information
```

### **2. Intelligent Job Search**
```
Profile Analysis → Keyword Generation → Multi-Source Search → Relevance Scoring
     ↓
- Search GitHub Jobs, Indeed, Stack Overflow
- Filter by experience level and preferences
- Score jobs based on profile match
- Return top relevant opportunities
```

### **3. Auto-Application Process**
```
Job Selection → Form Analysis → Data Population → Submission → Tracking
     ↓
- Analyze application form structure
- Fill fields with resume data
- Generate personalized cover letter
- Submit application automatically
- Track success/failure status
```

### **4. Daily Reporting**
```
Application Tracking → Data Aggregation → Report Generation → Delivery
     ↓
- Monitor all application attempts
- Calculate success rates
- Generate comprehensive reports
- Provide actionable insights
```

## 📱 **Web Interface Guide**

### **Resume Upload Tab**
- **Drag & Drop**: Simply drag your resume file onto the upload area
- **File Support**: PDF, DOCX, and TXT formats
- **Profile Display**: View parsed information and extracted skills
- **Validation**: Automatic verification of resume content

### **Job Search Tab**
- **Smart Search**: One-click job search based on your profile
- **Job Cards**: Beautiful display of relevant job opportunities
- **Selection**: Check jobs you want to apply to
- **Bulk Apply**: Apply to multiple selected jobs simultaneously

### **Applications Tab**
- **Real-time Status**: Live updates on application progress
- **Statistics**: Success rates and application counts
- **History**: Complete record of all applications
- **Error Tracking**: Detailed information on failed applications

### **Analytics Tab**
- **Daily Reports**: Comprehensive daily summaries
- **Performance Metrics**: Success rates and trends
- **Download Options**: Export reports in multiple formats
- **System Status**: Monitor agent performance and settings

## ⚙️ **Configuration Options**

### **User Preferences**
```json
{
  "max_daily_applications": 15,
  "search_frequency": "daily",
  "auto_apply": true,
  "salary_range": {"min": 80000, "max": 150000},
  "remote_preference": "hybrid",
  "target_industries": ["technology", "fintech", "healthcare"]
}
```

### **Job Search Settings**
```json
{
  "max_results_per_search": 50,
  "date_range_days": 7,
  "min_match_score": 7.0,
  "search_sources": ["github_jobs", "indeed", "stack_overflow"]
}
```

### **Auto-Application Settings**
```json
{
  "rate_limiting": true,
  "delay_between_applications": 45,
  "max_concurrent_applications": 3,
  "retry_failed_applications": true
}
```

## 🔧 **Advanced Usage**

### **Command Line Interface**
```bash
# Parse resume and create profile
python resume_based_job_agent.py --resume path/to/resume.pdf

# Search for jobs
python resume_based_job_agent.py --search --max-results 100

# Auto-apply to jobs
python resume_based_job_agent.py --auto-apply --max-applications 20

# Generate daily report
python resume_based_job_agent.py --daily-report
```

### **Python API**
```python
from resume_based_job_agent import ResumeBasedJobAgent

# Initialize agent
agent = ResumeBasedJobAgent()

# Parse resume
profile = agent.parse_resume("resume.pdf")

# Search for jobs
jobs = agent.search_relevant_jobs(max_results=50)

# Auto-apply to top jobs
results = agent.auto_apply_to_relevant_jobs(jobs[:10])

# Generate daily report
report = agent.generate_daily_report()
```

### **Scheduled Automation**
```python
# Schedule daily job search and application
agent.schedule_daily_job_search_and_apply()

# Run scheduled tasks
agent.run_scheduled_tasks()
```

## 📊 **Data & Analytics**

### **Resume Profile Data**
- **Personal Information**: Name, email, phone, location
- **Professional Summary**: Experience, skills, education
- **Skills Analysis**: Technical and soft skills extraction
- **Experience Mapping**: Work history and role progression
- **Target Role Suggestions**: AI-powered career recommendations

### **Job Application Data**
- **Application Status**: Success, failure, pending
- **Company Information**: Company name, position, location
- **Application Details**: Date applied, URL, error messages
- **Form Data Used**: Information submitted in applications
- **Success Metrics**: Application success rates and trends

### **Performance Analytics**
- **Daily Statistics**: Applications per day, success rates
- **Company Performance**: Success rates by company
- **Position Analysis**: Application success by job type
- **Trend Analysis**: Performance over time
- **Geographic Insights**: Success rates by location

## 🚨 **Important Considerations**

### **Legal & Ethical**
- **Terms of Service**: Respect job board policies
- **Rate Limiting**: Built-in delays to avoid overwhelming servers
- **Personal Use**: Intended for individual job seekers
- **Data Privacy**: Your resume data stays on your system

### **Technical Limitations**
- **Form Recognition**: May not work with all application forms
- **Captcha Handling**: Cannot solve CAPTCHA challenges
- **Dynamic Forms**: Some JavaScript-heavy forms may not work
- **Authentication**: Cannot handle login-required applications

### **Best Practices**
- **Resume Quality**: Ensure your resume is well-formatted
- **Skill Accuracy**: Keep skills section up-to-date
- **Application Limits**: Don't exceed reasonable daily limits
- **Monitoring**: Regularly check application status

## 🐛 **Troubleshooting**

### **Common Issues**

1. **Resume Parsing Errors**
   - Ensure file format is supported (PDF, DOCX, TXT)
   - Check file isn't corrupted or password-protected
   - Verify resume has clear structure and formatting

2. **Job Search Failures**
   - Check internet connection
   - Verify job sources are accessible
   - Ensure resume profile is loaded

3. **Auto-Application Issues**
   - Verify Chrome browser is installed
   - Check application URLs are accessible
   - Review error messages for specific issues

4. **Web Interface Problems**
   - Clear browser cache and cookies
   - Check browser console for errors
   - Verify Flask server is running

### **Debug Mode**
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Enable detailed logging
agent = ResumeBasedJobAgent()
```

## 🔮 **Future Enhancements**

### **Planned Features**
- **Email Notifications**: Get alerts for application status
- **LinkedIn Integration**: Direct application through LinkedIn
- **Resume Optimization**: AI-powered resume improvement suggestions
- **Interview Preparation**: Automated interview question generation
- **Salary Negotiation**: Market rate analysis and negotiation tips

### **Advanced AI Capabilities**
- **Natural Language Processing**: Better job description understanding
- **Machine Learning**: Improved job matching algorithms
- **Predictive Analytics**: Application success prediction
- **Smart Scheduling**: Optimal application timing

## 🤝 **Contributing**

We welcome contributions! Areas for improvement:

- **New Job Sources**: Add support for more job boards
- **Form Recognition**: Improve application form detection
- **UI Enhancements**: Better user experience and design
- **Testing**: Comprehensive test coverage
- **Documentation**: Improved guides and examples

## 📄 **License**

This project is for educational and personal use. Please respect the terms of service of any job boards you access.

## 🙏 **Acknowledgments**

- **GitHub Jobs API** for providing job data
- **Beautiful Soup** for web scraping capabilities
- **Selenium** for web automation
- **Flask** for web application framework
- **spaCy** for natural language processing

## 📞 **Support & Community**

### **Getting Help**
1. Check the troubleshooting section above
2. Review configuration files
3. Test with a simple resume first
4. Check system requirements

### **Community Resources**
- **GitHub Issues**: Report bugs and request features
- **Documentation**: Comprehensive guides and examples
- **Examples**: Sample resumes and configurations
- **Tutorials**: Step-by-step setup guides

---

## 🎯 **Quick Start Checklist**

- [ ] Install Python 3.8+
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Install spaCy model: `python -m spacy download en_core_web_sm`
- [ ] Prepare your resume (PDF, DOCX, or TXT)
- [ ] Run the web app: `python web_app.py`
- [ ] Open browser to `http://localhost:5000`
- [ ] Upload your resume
- [ ] Start job searching and auto-applying!

---

**🚀 Ready to revolutionize your job search? Upload your resume and let AI do the work!**

*Remember: The best job is the one that matches your skills, interests, and career goals. This tool helps you find those opportunities efficiently and effectively.*