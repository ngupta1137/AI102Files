#!/usr/bin/env python3
"""
Auto Application System - Automatically applies to jobs based on resume profile
"""

import json
import time
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass, asdict
import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import requests
from webdriver_manager.chrome import ChromeDriverManager
from resume_parser import ResumeProfile

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ApplicationForm:
    """Data class for job application form fields"""
    job_id: str
    company: str
    position: str
    application_url: str
    form_fields: Dict[str, Any]
    required_fields: List[str]
    optional_fields: List[str]
    status: str = "pending"  # pending, completed, failed
    applied_date: Optional[str] = None
    error_message: Optional[str] = None

@dataclass
class ApplicationResult:
    """Data class for application result"""
    job_id: str
    company: str
    position: str
    status: str  # success, failed, pending
    applied_date: str
    application_url: str
    error_message: Optional[str] = None
    form_data_used: Optional[Dict[str, Any]] = None

class AutoApplicator:
    """Automated job application system"""
    
    def __init__(self, resume_profile: ResumeProfile, user_preferences: Dict[str, Any]):
        self.resume_profile = resume_profile
        self.user_preferences = user_preferences
        self.application_history = []
        self.daily_reports = []
        self.missing_info = {}
        self.driver = None
        self.setup_driver()
        
        # Common form field mappings
        self.field_mappings = {
            'name': ['name', 'full_name', 'first_name', 'last_name', 'applicant_name'],
            'email': ['email', 'email_address', 'e-mail', 'contact_email'],
            'phone': ['phone', 'phone_number', 'mobile', 'cell', 'contact_phone'],
            'location': ['location', 'city', 'state', 'address', 'residence'],
            'experience': ['experience', 'years_experience', 'work_experience', 'total_experience'],
            'skills': ['skills', 'technical_skills', 'programming_languages', 'technologies'],
            'education': ['education', 'degree', 'university', 'college', 'institution'],
            'linkedin': ['linkedin', 'linkedin_profile', 'social_media'],
            'github': ['github', 'github_profile', 'portfolio_url'],
            'portfolio': ['portfolio', 'website', 'blog', 'personal_site'],
            'salary': ['salary', 'salary_expectation', 'desired_salary', 'compensation'],
            'availability': ['availability', 'start_date', 'notice_period', 'when_can_start'],
            'cover_letter': ['cover_letter', 'why_join', 'motivation', 'personal_statement']
        }
    
    def setup_driver(self):
        """Setup Chrome WebDriver for automation"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")  # Run in background
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
            
            # Install and setup ChromeDriver
            driver_path = ChromeDriverManager().install()
            self.driver = webdriver.Chrome(service=webdriver.chrome.service.Service(driver_path), options=chrome_options)
            
            logger.info("Chrome WebDriver setup successfully")
        except Exception as e:
            logger.error(f"Error setting up WebDriver: {e}")
            self.driver = None
    
    def close_driver(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def prepare_application_data(self, job_posting: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare application data based on resume profile and job requirements"""
        application_data = {}
        
        # Basic information
        application_data['name'] = self.resume_profile.name
        application_data['email'] = self.resume_profile.email
        application_data['phone'] = self.resume_profile.phone or self.user_preferences.get('phone', '')
        application_data['location'] = self.resume_profile.location or self.user_preferences.get('location', '')
        
        # Experience and skills
        application_data['experience'] = f"{self.resume_profile.years_experience} years"
        application_data['skills'] = ', '.join(self.resume_profile.skills[:10])  # Top 10 skills
        
        # Education
        if self.resume_profile.education:
            latest_edu = self.resume_profile.education[0]
            application_data['education'] = f"{latest_edu.get('degree', '')} from {latest_edu.get('institution', '')}"
        
        # Social profiles
        application_data['linkedin'] = self.resume_profile.linkedin or self.user_preferences.get('linkedin', '')
        application_data['github'] = self.resume_profile.github or self.user_preferences.get('github', '')
        application_data['portfolio'] = self.resume_profile.portfolio or self.user_preferences.get('portfolio', '')
        
        # Salary and preferences
        application_data['salary'] = self.resume_profile.salary_expectation or self.user_preferences.get('salary_expectation', '')
        application_data['availability'] = self.user_preferences.get('availability', 'Immediate')
        application_data['remote_preference'] = self.resume_profile.remote_preference or 'Flexible'
        
        # Generate cover letter
        application_data['cover_letter'] = self._generate_cover_letter(job_posting)
        
        return application_data
    
    def _generate_cover_letter(self, job_posting: Dict[str, Any]) -> str:
        """Generate a personalized cover letter for the job"""
        company = job_posting.get('company', 'the company')
        position = job_posting.get('title', 'this position')
        required_skills = job_posting.get('skills_required', [])
        
        # Match skills from resume to job requirements
        matching_skills = [skill for skill in self.resume_profile.skills if skill.lower() in [req.lower() for req in required_skills]]
        
        cover_letter = f"""
Dear Hiring Manager,

I am writing to express my strong interest in the {position} position at {company}. With {self.resume_profile.years_experience} years of experience in software development, I believe I would be an excellent fit for this role.

My technical expertise includes {', '.join(matching_skills[:5])}, which directly align with the requirements for this position. Throughout my career, I have demonstrated the ability to deliver high-quality software solutions and collaborate effectively with cross-functional teams.

I am particularly drawn to {company} because of its reputation for innovation and the opportunity to work on challenging projects. I am confident that my skills and experience would make me a valuable addition to your team.

I am available for an interview at your convenience and look forward to discussing how I can contribute to {company}'s success.

Thank you for considering my application.

Best regards,
{self.resume_profile.name}
        """.strip()
        
        return cover_letter
    
    def auto_apply_to_job(self, job_posting: Dict[str, Any]) -> ApplicationResult:
        """Automatically apply to a job posting"""
        job_id = job_posting.get('job_id', 'unknown')
        company = job_posting.get('company', 'Unknown Company')
        position = job_posting.get('title', 'Unknown Position')
        application_url = job_posting.get('application_url', '')
        
        logger.info(f"Starting auto-application for {position} at {company}")
        
        if not application_url:
            return ApplicationResult(
                job_id=job_id,
                company=company,
                position=position,
                status="failed",
                applied_date=datetime.now().isoformat(),
                application_url=application_url,
                error_message="No application URL provided"
            )
        
        try:
            # Prepare application data
            application_data = self.prepare_application_data(job_posting)
            
            # Check for missing required information
            missing_fields = self._check_missing_information(application_data)
            if missing_fields:
                self._prompt_for_missing_info(missing_fields)
                # Update application data with user input
                application_data.update(self.missing_info)
            
            # Attempt to apply
            if self._submit_application(application_url, application_data):
                result = ApplicationResult(
                    job_id=job_id,
                    company=company,
                    position=position,
                    status="success",
                    applied_date=datetime.now().isoformat(),
                    application_url=application_url,
                    form_data_used=application_data
                )
                
                # Save to history
                self.application_history.append(result)
                logger.info(f"Successfully applied to {position} at {company}")
                
                return result
            else:
                result = ApplicationResult(
                    job_id=job_id,
                    company=company,
                    position=position,
                    status="failed",
                    applied_date=datetime.now().isoformat(),
                    application_url=application_url,
                    error_message="Failed to submit application form"
                )
                
                self.application_history.append(result)
                return result
                
        except Exception as e:
            logger.error(f"Error applying to {position} at {company}: {e}")
            
            result = ApplicationResult(
                job_id=job_id,
                company=company,
                position=position,
                status="failed",
                applied_date=datetime.now().isoformat(),
                application_url=application_url,
                error_message=str(e)
            )
            
            self.application_history.append(result)
            return result
    
    def _check_missing_information(self, application_data: Dict[str, Any]) -> List[str]:
        """Check for missing required information"""
        missing_fields = []
        required_fields = ['name', 'email', 'phone', 'location', 'experience', 'skills']
        
        for field in required_fields:
            if not application_data.get(field):
                missing_fields.append(field)
        
        return missing_fields
    
    def _prompt_for_missing_info(self, missing_fields: List[str]):
        """Prompt user for missing information"""
        print(f"\n⚠️  Missing required information: {', '.join(missing_fields)}")
        print("Please provide the following information:")
        
        for field in missing_fields:
            if field not in self.missing_info:
                value = input(f"{field.title()}: ").strip()
                if value:
                    self.missing_info[field] = value
                    # Remember for future use
                    self._save_user_preference(field, value)
    
    def _save_user_preference(self, field: str, value: str):
        """Save user preference for future use"""
        if 'user_preferences' not in self.user_preferences:
            self.user_preferences['user_preferences'] = {}
        
        self.user_preferences['user_preferences'][field] = value
        
        # Save to file
        try:
            with open('user_preferences.json', 'w') as f:
                json.dump(self.user_preferences, f, indent=2)
        except Exception as e:
            logger.warning(f"Could not save user preference: {e}")
    
    def _submit_application(self, application_url: str, application_data: Dict[str, Any]) -> bool:
        """Submit application form using Selenium"""
        if not self.driver:
            logger.error("WebDriver not available")
            return False
        
        try:
            # Navigate to application page
            self.driver.get(application_url)
            time.sleep(random.uniform(2, 4))  # Random delay
            
            # Try to find and fill form fields
            success = self._fill_application_form(application_data)
            
            if success:
                # Submit the form
                return self._submit_form()
            
            return False
            
        except Exception as e:
            logger.error(f"Error submitting application: {e}")
            return False
    
    def _fill_application_form(self, application_data: Dict[str, Any]) -> bool:
        """Fill out the application form fields"""
        try:
            filled_fields = 0
            
            for field_name, field_value in application_data.items():
                if not field_value:
                    continue
                
                # Try to find the field using various selectors
                field_found = self._find_and_fill_field(field_name, field_value)
                if field_found:
                    filled_fields += 1
                    time.sleep(random.uniform(0.5, 1.5))  # Random delay between fields
            
            logger.info(f"Filled {filled_fields} out of {len(application_data)} fields")
            return filled_fields > 0
            
        except Exception as e:
            logger.error(f"Error filling form: {e}")
            return False
    
    def _find_and_fill_field(self, field_name: str, field_value: str) -> bool:
        """Find and fill a specific form field"""
        # Try different field selectors
        selectors = [
            f"input[name*='{field_name}']",
            f"input[id*='{field_name}']",
            f"textarea[name*='{field_name}']",
            f"textarea[id*='{field_name}']",
            f"select[name*='{field_name}']",
            f"select[id*='{field_name}']"
        ]
        
        # Add common variations
        for mapping in self.field_mappings.get(field_name, []):
            selectors.extend([
                f"input[name*='{mapping}']",
                f"input[id*='{mapping}']",
                f"textarea[name*='{mapping}']",
                f"textarea[id*='{mapping}']"
            ])
        
        for selector in selectors:
            try:
                element = WebDriverWait(self.driver, 3).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                
                # Clear and fill the field
                element.clear()
                element.send_keys(field_value)
                return True
                
            except (TimeoutException, NoSuchElementException):
                continue
        
        return False
    
    def _submit_form(self) -> bool:
        """Submit the application form"""
        try:
            # Look for submit button
            submit_selectors = [
                "input[type='submit']",
                "button[type='submit']",
                "button:contains('Submit')",
                "button:contains('Apply')",
                "button:contains('Send')",
                ".submit-btn",
                ".apply-btn",
                "#submit",
                "#apply"
            ]
            
            for selector in submit_selectors:
                try:
                    submit_button = WebDriverWait(self.driver, 3).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    submit_button.click()
                    
                    # Wait for submission confirmation
                    time.sleep(random.uniform(3, 5))
                    return True
                    
                except (TimeoutException, NoSuchElementException):
                    continue
            
            return False
            
        except Exception as e:
            logger.error(f"Error submitting form: {e}")
            return False
    
    def apply_to_multiple_jobs(self, job_postings: List[Dict[str, Any]], max_applications: int = 10) -> List[ApplicationResult]:
        """Apply to multiple jobs with rate limiting"""
        results = []
        applied_count = 0
        
        for job in job_postings:
            if applied_count >= max_applications:
                break
            
            # Check if already applied
            if any(app.job_id == job.get('job_id') for app in self.application_history):
                logger.info(f"Already applied to {job.get('title')} at {job.get('company')}")
                continue
            
            # Apply to job
            result = self.auto_apply_to_job(job)
            results.append(result)
            
            if result.status == "success":
                applied_count += 1
            
            # Rate limiting
            time.sleep(random.uniform(30, 60))  # Wait 30-60 seconds between applications
        
        return results
    
    def generate_daily_report(self) -> Dict[str, Any]:
        """Generate daily application report"""
        today = datetime.now().date()
        today_applications = [
            app for app in self.application_history
            if datetime.fromisoformat(app.applied_date).date() == today
        ]
        
        report = {
            'date': today.isoformat(),
            'total_applications': len(today_applications),
            'successful_applications': len([app for app in today_applications if app.status == 'success']),
            'failed_applications': len([app for app in today_applications if app.status == 'failed']),
            'applications': [asdict(app) for app in today_applications],
            'summary': {
                'companies_applied_to': list(set(app.company for app in today_applications)),
                'positions_applied_to': list(set(app.position for app in today_applications)),
                'total_success_rate': len([app for app in self.application_history if app.status == 'success']) / max(len(self.application_history), 1) * 100
            }
        }
        
        self.daily_reports.append(report)
        return report
    
    def save_application_history(self, file_path: str = "application_history.json"):
        """Save application history to file"""
        try:
            with open(file_path, 'w') as f:
                json.dump({
                    'application_history': [asdict(app) for app in self.application_history],
                    'daily_reports': self.daily_reports,
                    'last_updated': datetime.now().isoformat()
                }, f, indent=2, default=str)
            
            logger.info(f"Application history saved to {file_path}")
        except Exception as e:
            logger.error(f"Error saving application history: {e}")
    
    def load_application_history(self, file_path: str = "application_history.json"):
        """Load application history from file"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Load application history
            self.application_history = []
            for app_data in data.get('application_history', []):
                self.application_history.append(ApplicationResult(**app_data))
            
            # Load daily reports
            self.daily_reports = data.get('daily_reports', [])
            
            logger.info(f"Application history loaded from {file_path}")
        except Exception as e:
            logger.warning(f"Could not load application history: {e}")
    
    def get_application_statistics(self) -> Dict[str, Any]:
        """Get comprehensive application statistics"""
        if not self.application_history:
            return {}
        
        total_applications = len(self.application_history)
        successful_applications = len([app for app in self.application_history if app.status == 'success'])
        failed_applications = len([app for app in self.application_history if app.status == 'failed'])
        
        # Company statistics
        company_stats = {}
        for app in self.application_history:
            company = app.company
            if company not in company_stats:
                company_stats[company] = {'total': 0, 'success': 0, 'failed': 0}
            
            company_stats[company]['total'] += 1
            if app.status == 'success':
                company_stats[company]['success'] += 1
            else:
                company_stats[company]['failed'] += 1
        
        # Position statistics
        position_stats = {}
        for app in self.application_history:
            position = app.position
            if position not in position_stats:
                position_stats[position] = {'total': 0, 'success': 0, 'failed': 0}
            
            position_stats[position]['total'] += 1
            if app.status == 'success':
                position_stats[position]['success'] += 1
            else:
                position_stats[position]['failed'] += 1
        
        return {
            'total_applications': total_applications,
            'successful_applications': successful_applications,
            'failed_applications': failed_applications,
            'success_rate': (successful_applications / total_applications) * 100 if total_applications > 0 else 0,
            'company_statistics': company_stats,
            'position_statistics': position_stats,
            'recent_applications': [asdict(app) for app in self.application_history[-10:]],  # Last 10
            'daily_trend': self._calculate_daily_trend()
        }
    
    def _calculate_daily_trend(self) -> List[Dict[str, Any]]:
        """Calculate daily application trends"""
        if not self.application_history:
            return []
        
        # Group applications by date
        date_groups = {}
        for app in self.application_history:
            date = datetime.fromisoformat(app.applied_date).date().isoformat()
            if date not in date_groups:
                date_groups[date] = {'total': 0, 'success': 0, 'failed': 0}
            
            date_groups[date]['total'] += 1
            if app.status == 'success':
                date_groups[date]['success'] += 1
            else:
                date_groups[date]['failed'] += 1
        
        # Convert to list and sort by date
        trend_data = []
        for date, stats in sorted(date_groups.items()):
            trend_data.append({
                'date': date,
                **stats
            })
        
        return trend_data

def main():
    """Demo function for auto-applicator"""
    print("Auto-Applicator Demo")
    print("=" * 50)
    
    # This would typically be used with actual resume and job data
    print("Auto-applicator initialized successfully!")
    print("Use with resume profile and job postings to automate applications.")

if __name__ == "__main__":
    main()