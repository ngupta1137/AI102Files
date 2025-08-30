#!/usr/bin/env python3
"""
Resume-Based Job Search Agent - Integrates resume parsing, job searching, and auto-application
"""

import json
import time
import schedule
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import logging
from pathlib import Path
import os

from resume_parser import ResumeParser, ResumeProfile
from auto_applicator import AutoApplicator, ApplicationResult
from advanced_job_agent import AdvancedJobSearchAgent, JobPosting

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ResumeBasedJobAgent:
    """Main agent that integrates resume parsing, job searching, and auto-application"""
    
    def __init__(self, config_file: str = "resume_job_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.resume_parser = ResumeParser()
        self.job_agent = AdvancedJobSearchAgent()
        self.auto_applicator = None
        self.resume_profile = None
        self.user_preferences = self.config.get("user_preferences", {})
        self.daily_job_search_history = []
        
        # Load existing data if available
        self.load_existing_data()
    
    def load_config(self) -> Dict[str, Any]:
        """Load configuration from file or create default"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                pass
        
        # Default configuration
        default_config = {
            "user_preferences": {
                "max_daily_applications": 15,
                "search_frequency": "daily",  # daily, twice_daily, hourly
                "auto_apply": True,
                "require_user_confirmation": False,
                "salary_range": {"min": 80000, "max": 150000},
                "remote_preference": "hybrid",
                "relocation_willingness": True,
                "target_industries": ["technology", "fintech", "healthcare"],
                "exclude_companies": [],
                "preferred_companies": []
            },
            "job_search_settings": {
                "max_results_per_search": 50,
                "date_range_days": 7,  # Only jobs posted in last 7 days
                "min_match_score": 7.0,
                "search_sources": ["github_jobs", "indeed", "stack_overflow"],
                "keywords_boost": 1.5,
                "skills_boost": 2.0,
                "experience_boost": 1.5
            },
            "auto_application_settings": {
                "rate_limiting": True,
                "delay_between_applications": 45,  # seconds
                "max_concurrent_applications": 3,
                "retry_failed_applications": True,
                "max_retries": 2
            },
            "notification_settings": {
                "email_notifications": False,
                "daily_report": True,
                "application_summary": True,
                "error_alerts": True
            }
        }
        
        self.save_config(default_config)
        return default_config
    
    def save_config(self, config: Dict[str, Any]):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def load_existing_data(self):
        """Load existing resume profile and application history"""
        # Load resume profile if exists
        if os.path.exists("parsed_resume_profile.json"):
            try:
                self.resume_profile = self.resume_parser.load_profile("parsed_resume_profile.json")
                logger.info("Loaded existing resume profile")
            except Exception as e:
                logger.warning(f"Could not load existing resume profile: {e}")
        
        # Initialize auto-applicator if resume profile exists
        if self.resume_profile:
            self.auto_applicator = AutoApplicator(self.resume_profile, self.user_preferences)
            # Load existing application history
            self.auto_applicator.load_application_history()
    
    def parse_resume(self, resume_file_path: str) -> ResumeProfile:
        """Parse resume and create profile"""
        try:
            logger.info(f"Parsing resume: {resume_file_path}")
            
            # Parse the resume
            profile = self.resume_parser.parse_resume(resume_file_path)
            
            # Save the parsed profile
            self.resume_parser.save_profile(profile, "parsed_resume_profile.json")
            
            # Update the agent with the profile
            self.resume_profile = profile
            
            # Initialize auto-applicator
            self.auto_applicator = AutoApplicator(profile, self.user_preferences)
            
            # Load existing application history if available
            self.auto_applicator.load_application_history()
            
            logger.info("Resume parsed and profile created successfully")
            return profile
            
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            raise
    
    def search_relevant_jobs(self, max_results: int = None) -> List[JobPosting]:
        """Search for jobs relevant to the resume profile"""
        if not self.resume_profile:
            raise ValueError("No resume profile loaded. Please parse a resume first.")
        
        if max_results is None:
            max_results = self.config["job_search_settings"]["max_results_per_search"]
        
        logger.info("Searching for relevant jobs based on resume profile...")
        
        # Generate search keywords from resume
        search_keywords = self._generate_search_keywords()
        
        # Determine search location
        search_location = self._determine_search_location()
        
        # Determine experience level
        experience_level = self._determine_experience_level()
        
        # Search for jobs
        jobs = self.job_agent.search_jobs(
            keywords=search_keywords,
            location=search_location,
            experience_level=experience_level,
            max_results=max_results,
            sources=self.config["job_search_settings"]["search_sources"]
        )
        
        # Filter jobs based on resume profile
        filtered_jobs = self._filter_jobs_by_resume(jobs)
        
        # Rank jobs by relevance to resume
        ranked_jobs = self._rank_jobs_by_resume_relevance(filtered_jobs)
        
        # Store search history
        self._store_search_history(ranked_jobs)
        
        return ranked_jobs
    
    def _generate_search_keywords(self) -> List[str]:
        """Generate search keywords from resume profile"""
        keywords = []
        
        # Add skills as keywords
        keywords.extend(self.resume_profile.skills[:10])
        
        # Add target roles
        keywords.extend(self.resume_profile.target_roles[:5])
        
        # Add current role variations
        if self.resume_profile.current_role:
            current_role_words = self.resume_profile.current_role.lower().split()
            keywords.extend([word for word in current_role_words if len(word) > 3])
        
        # Add industry-specific keywords
        if self.resume_profile.experience:
            for exp in self.resume_profile.experience[:3]:
                if 'company' in exp:
                    # Extract industry from company description
                    company_desc = exp.get('description', '').lower()
                    if any(industry in company_desc for industry in ['tech', 'software', 'fintech', 'healthcare']):
                        keywords.extend(['software', 'technology', 'development'])
        
        # Remove duplicates and limit
        unique_keywords = list(set(keywords))
        return unique_keywords[:15]  # Limit to 15 keywords
    
    def _determine_search_location(self) -> str:
        """Determine search location based on resume and preferences"""
        # Priority: user preference > resume location > default
        if self.user_preferences.get("location"):
            return self.user_preferences["location"]
        elif self.resume_profile.location:
            return self.resume_profile.location
        else:
            return "remote"  # Default to remote jobs
    
    def _determine_experience_level(self) -> str:
        """Determine experience level based on resume"""
        years_exp = self.resume_profile.years_experience
        
        if years_exp < 2:
            return "junior"
        elif years_exp < 5:
            return "mid"
        else:
            return "senior"
    
    def _filter_jobs_by_resume(self, jobs: List[JobPosting]) -> List[JobPosting]:
        """Filter jobs based on resume profile and preferences"""
        filtered_jobs = []
        min_score = self.config["job_search_settings"]["min_match_score"]
        
        for job in jobs:
            # Calculate match score
            match_score = self._calculate_resume_job_match_score(job)
            
            if match_score >= min_score:
                job.score = match_score
                filtered_jobs.append(job)
        
        logger.info(f"Filtered {len(filtered_jobs)} jobs from {len(jobs)} total jobs")
        return filtered_jobs
    
    def _calculate_resume_job_match_score(self, job: JobPosting) -> float:
        """Calculate how well a job matches the resume profile"""
        score = 0.0
        
        # Skills match (highest weight)
        resume_skills = set(skill.lower() for skill in self.resume_profile.skills)
        job_skills = set(skill.lower() for skill in job.skills_required) if job.skills_required else set()
        
        if job_skills:
            skill_overlap = len(resume_skills.intersection(job_skills))
            skill_match_ratio = skill_overlap / len(job_skills)
            score += skill_match_ratio * 10.0 * self.config["job_search_settings"]["skills_boost"]
        
        # Experience level match
        if job.experience_level:
            experience_match = self._calculate_experience_match(job.experience_level)
            score += experience_match * 5.0 * self.config["job_search_settings"]["experience_boost"]
        
        # Location preference match
        location_match = self._calculate_location_match(job.location)
        score += location_match * 3.0
        
        # Salary range match
        salary_match = self._calculate_salary_match(job.salary)
        score += salary_match * 2.0
        
        # Industry preference match
        industry_match = self._calculate_industry_match(job.industry)
        score += industry_match * 2.0
        
        # Remote work preference
        if job.remote_work and self.user_preferences.get("remote_preference") in ["remote", "hybrid"]:
            score += 2.0
        
        return score
    
    def _calculate_experience_match(self, job_level: str) -> float:
        """Calculate experience level match"""
        resume_level = self._determine_experience_level()
        
        level_mapping = {"junior": 1, "mid": 2, "senior": 3}
        resume_num = level_mapping.get(resume_level, 2)
        job_num = level_mapping.get(job_level, 2)
        
        # Perfect match gets 1.0, adjacent levels get 0.5, others get 0.0
        if resume_num == job_num:
            return 1.0
        elif abs(resume_num - job_num) == 1:
            return 0.5
        else:
            return 0.0
    
    def _calculate_location_match(self, job_location: str) -> float:
        """Calculate location preference match"""
        if not job_location:
            return 0.0
        
        job_location_lower = job_location.lower()
        resume_location = self.resume_profile.location or ""
        user_pref_location = self.user_preferences.get("location", "")
        
        # Exact match gets 1.0
        if (resume_location and resume_location.lower() in job_location_lower) or \
           (user_pref_location and user_pref_location.lower() in job_location_lower):
            return 1.0
        
        # Remote work preference
        if "remote" in job_location_lower and self.user_preferences.get("remote_preference") in ["remote", "hybrid"]:
            return 0.8
        
        # Same city/state gets 0.6
        if resume_location and any(word in job_location_lower for word in resume_location.lower().split()):
            return 0.6
        
        return 0.0
    
    def _calculate_salary_match(self, job_salary: str) -> float:
        """Calculate salary range match"""
        if not job_salary:
            return 0.0
        
        # Extract salary from job posting
        import re
        salary_match = re.search(r'\$?(\d{1,3}(?:,\d{3})*(?:k|K)?)', job_salary)
        if not salary_match:
            return 0.0
        
        salary_str = salary_match.group(1)
        if 'k' in salary_str.lower():
            job_salary_num = int(salary_str.lower().replace('k', '')) * 1000
        else:
            job_salary_num = int(salary_str.replace(',', ''))
        
        # Check if within user's preferred range
        user_min = self.user_preferences.get("salary_range", {}).get("min", 0)
        user_max = self.user_preferences.get("salary_range", {}).get("max", 999999)
        
        if user_min <= job_salary_num <= user_max:
            return 1.0
        elif job_salary_num >= user_min * 0.8:  # Within 20% of minimum
            return 0.5
        else:
            return 0.0
    
    def _calculate_industry_match(self, job_industry: str) -> float:
        """Calculate industry preference match"""
        if not job_industry:
            return 0.0
        
        target_industries = self.user_preferences.get("target_industries", [])
        if not target_industries:
            return 0.5  # Neutral if no preferences
        
        job_industry_lower = job_industry.lower()
        
        for target_industry in target_industries:
            if target_industry.lower() in job_industry_lower:
                return 1.0
        
        return 0.0
    
    def _rank_jobs_by_resume_relevance(self, jobs: List[JobPosting]) -> List[JobPosting]:
        """Rank jobs by relevance to resume profile"""
        # Jobs are already scored from filtering
        return sorted(jobs, key=lambda x: x.score, reverse=True)
    
    def _store_search_history(self, jobs: List[JobPosting]):
        """Store job search history"""
        search_record = {
            "timestamp": datetime.now().isoformat(),
            "total_jobs_found": len(jobs),
            "resume_profile_used": {
                "name": self.resume_profile.name,
                "years_experience": self.resume_profile.years_experience,
                "skills_count": len(self.resume_profile.skills),
                "target_roles": self.resume_profile.target_roles
            },
            "search_criteria": {
                "location": self._determine_search_location(),
                "experience_level": self._determine_experience_level(),
                "sources": self.config["job_search_settings"]["search_sources"]
            }
        }
        
        self.daily_job_search_history.append(search_record)
    
    def auto_apply_to_relevant_jobs(self, jobs: List[JobPosting], max_applications: int = None) -> List[ApplicationResult]:
        """Automatically apply to relevant jobs"""
        if not self.auto_applicator:
            raise ValueError("No auto-applicator available. Please parse a resume first.")
        
        if max_applications is None:
            max_applications = self.user_preferences.get("max_daily_applications", 15)
        
        logger.info(f"Starting auto-application to {min(len(jobs), max_applications)} jobs...")
        
        # Convert JobPosting objects to dictionaries for auto-applicator
        job_dicts = []
        for job in jobs[:max_applications]:
            job_dict = {
                'job_id': job.job_id,
                'title': job.title,
                'company': job.company,
                'location': job.location,
                'description': job.description,
                'salary': job.salary,
                'requirements': job.requirements,
                'skills_required': job.skills_required,
                'experience_level': job.experience_level,
                'job_type': job.job_type,
                'remote_work': job.remote_work,
                'application_url': job.application_url,
                'source': job.source
            }
            job_dicts.append(job_dict)
        
        # Apply to jobs
        results = self.auto_applicator.apply_to_multiple_jobs(
            job_dicts, 
            max_applications=max_applications
        )
        
        # Save application history
        self.auto_applicator.save_application_history()
        
        logger.info(f"Auto-application completed. {len([r for r in results if r.status == 'success'])} successful applications.")
        return results
    
    def generate_daily_report(self) -> Dict[str, Any]:
        """Generate comprehensive daily report"""
        if not self.auto_applicator:
            return {"error": "No auto-applicator available"}
        
        # Get daily application report
        daily_report = self.auto_applicator.generate_daily_report()
        
        # Get application statistics
        app_stats = self.auto_applicator.get_application_statistics()
        
        # Get job search summary
        job_search_summary = {
            "total_searches_today": len([s for s in self.daily_job_search_history 
                                       if datetime.fromisoformat(s["timestamp"]).date() == datetime.now().date()]),
            "total_jobs_found_today": sum(s["total_jobs_found"] for s in self.daily_job_search_history 
                                        if datetime.fromisoformat(s["timestamp"]).date() == datetime.now().date())
        }
        
        # Combine all information
        comprehensive_report = {
            "date": datetime.now().isoformat(),
            "resume_profile": {
                "name": self.resume_profile.name if self.resume_profile else "Not loaded",
                "years_experience": self.resume_profile.years_experience if self.resume_profile else 0,
                "skills_count": len(self.resume_profile.skills) if self.resume_profile else 0,
                "target_roles": self.resume_profile.target_roles if self.resume_profile else []
            },
            "daily_applications": daily_report,
            "application_statistics": app_stats,
            "job_search_summary": job_search_summary,
            "system_status": {
                "auto_apply_enabled": self.user_preferences.get("auto_apply", False),
                "max_daily_applications": self.user_preferences.get("max_daily_applications", 15),
                "search_frequency": self.config.get("user_preferences", {}).get("search_frequency", "daily")
            }
        }
        
        return comprehensive_report
    
    def schedule_daily_job_search_and_apply(self):
        """Schedule daily job search and auto-application"""
        def daily_task():
            try:
                logger.info("Starting scheduled daily job search and application...")
                
                # Search for relevant jobs
                jobs = self.search_relevant_jobs()
                
                if jobs:
                    logger.info(f"Found {len(jobs)} relevant jobs")
                    
                    # Auto-apply if enabled
                    if self.user_preferences.get("auto_apply", False):
                        self.auto_apply_to_relevant_jobs(jobs)
                    
                    # Generate and save daily report
                    daily_report = self.generate_daily_report()
                    self._save_daily_report(daily_report)
                    
                    logger.info("Daily task completed successfully")
                else:
                    logger.info("No relevant jobs found today")
                    
            except Exception as e:
                logger.error(f"Error in daily task: {e}")
        
        # Schedule based on user preference
        frequency = self.config.get("user_preferences", {}).get("search_frequency", "daily")
        
        if frequency == "daily":
            schedule.every().day.at("09:00").do(daily_task)
        elif frequency == "twice_daily":
            schedule.every().day.at("09:00").do(daily_task)
            schedule.every().day.at("17:00").do(daily_task)
        elif frequency == "hourly":
            schedule.every().hour.do(daily_task)
        
        logger.info(f"Scheduled job search with frequency: {frequency}")
    
    def _save_daily_report(self, report: Dict[str, Any]):
        """Save daily report to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d")
            filename = f"daily_report_{timestamp}.json"
            
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            logger.info(f"Daily report saved to {filename}")
        except Exception as e:
            logger.error(f"Error saving daily report: {e}")
    
    def run_scheduled_tasks(self):
        """Run scheduled tasks continuously"""
        logger.info("Starting scheduled task runner...")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def update_user_preferences(self, new_preferences: Dict[str, Any]):
        """Update user preferences"""
        self.user_preferences.update(new_preferences)
        self.config["user_preferences"] = self.user_preferences
        self.save_config(self.config)
        
        # Update auto-applicator if available
        if self.auto_applicator:
            self.auto_applicator.user_preferences = self.user_preferences
        
        logger.info("User preferences updated successfully")
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get current system status"""
        return {
            "resume_profile_loaded": self.resume_profile is not None,
            "auto_applicator_available": self.auto_applicator is not None,
            "total_applications": len(self.auto_applicator.application_history) if self.auto_applicator else 0,
            "last_search": self.daily_job_search_history[-1]["timestamp"] if self.daily_job_search_history else None,
            "user_preferences": self.user_preferences,
            "config": self.config
        }

def main():
    """Demo function for resume-based job agent"""
    print("Resume-Based Job Agent Demo")
    print("=" * 50)
    
    agent = ResumeBasedJobAgent()
    
    print("Resume-based job agent initialized successfully!")
    print("Features:")
    print("- Resume parsing and profile creation")
    print("- Intelligent job matching based on resume")
    print("- Auto-application to relevant jobs")
    print("- Daily reporting and scheduling")
    print("- Comprehensive analytics and statistics")
    
    print("\nTo get started:")
    print("1. Parse your resume: agent.parse_resume('path/to/resume.pdf')")
    print("2. Search for jobs: agent.search_relevant_jobs()")
    print("3. Auto-apply: agent.auto_apply_to_relevant_jobs(jobs)")
    print("4. Schedule daily tasks: agent.schedule_daily_job_search_and_apply()")

if __name__ == "__main__":
    main()