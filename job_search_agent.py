#!/usr/bin/env python3
"""
Job Search Agent - An intelligent agent for finding relevant job opportunities
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import re
from dataclasses import dataclass
import os
from pathlib import Path

@dataclass
class JobPosting:
    """Data class for job posting information"""
    title: str
    company: str
    location: str
    description: str
    salary: Optional[str]
    requirements: List[str]
    benefits: List[str]
    posted_date: str
    application_url: str
    source: str
    job_id: str
    skills_required: List[str]
    experience_level: Optional[str]
    job_type: Optional[str]  # full-time, part-time, contract, etc.
    remote_work: Optional[bool]

class JobSearchAgent:
    """Intelligent job search agent with multiple search strategies"""
    
    def __init__(self, config_file: str = "job_search_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.search_history = []
        self.saved_jobs = []
        self.user_preferences = self.config.get("user_preferences", {})
        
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
                "keywords": ["python", "software engineer", "developer"],
                "locations": ["remote", "san francisco", "new york"],
                "experience_level": "mid",
                "job_type": "full-time",
                "salary_range": {"min": 80000, "max": 150000},
                "skills": ["python", "javascript", "react", "aws"],
                "industries": ["technology", "fintech", "healthcare"]
            },
            "search_sources": {
                "indeed": True,
                "linkedin": True,
                "glassdoor": True,
                "github_jobs": True
            },
            "search_filters": {
                "max_results": 50,
                "date_range": "30",  # days
                "include_remote": True,
                "exclude_keywords": ["senior", "lead", "manager"]
            }
        }
        
        # Save default config
        self.save_config(default_config)
        return default_config
    
    def save_config(self, config: Dict[str, Any]):
        """Save configuration to file"""
        with open(self.config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    def search_jobs(self, 
                   keywords: Optional[List[str]] = None,
                   location: Optional[str] = None,
                   experience_level: Optional[str] = None,
                   job_type: Optional[str] = None,
                   max_results: int = 50) -> List[JobPosting]:
        """
        Search for jobs across multiple platforms
        """
        if keywords is None:
            keywords = self.user_preferences["keywords"]
        if location is None:
            location = self.user_preferences["locations"][0]
        if experience_level is None:
            experience_level = self.user_preferences["experience_level"]
        if job_type is None:
            job_type = self.user_preferences["job_type"]
        
        print(f"🔍 Searching for jobs with keywords: {', '.join(keywords)}")
        print(f"📍 Location: {location}")
        print(f"👤 Experience level: {experience_level}")
        print(f"💼 Job type: {job_type}")
        
        all_jobs = []
        
        # Search across different platforms
        if self.config["search_sources"]["indeed"]:
            try:
                indeed_jobs = self.search_indeed(keywords, location, max_results//4)
                all_jobs.extend(indeed_jobs)
                print(f"✅ Found {len(indeed_jobs)} jobs on Indeed")
            except Exception as e:
                print(f"❌ Error searching Indeed: {e}")
        
        if self.config["search_sources"]["github_jobs"]:
            try:
                github_jobs = self.search_github_jobs(keywords, location, max_results//4)
                all_jobs.extend(github_jobs)
                print(f"✅ Found {len(github_jobs)} jobs on GitHub Jobs")
            except Exception as e:
                print(f"❌ Error searching GitHub Jobs: {e}")
        
        # Filter and rank jobs
        filtered_jobs = self.filter_jobs(all_jobs, keywords, experience_level, job_type)
        ranked_jobs = self.rank_jobs(filtered_jobs, keywords)
        
        # Store search history
        search_record = {
            "timestamp": datetime.now().isoformat(),
            "keywords": keywords,
            "location": location,
            "results_count": len(ranked_jobs),
            "filters_applied": {
                "experience_level": experience_level,
                "job_type": job_type
            }
        }
        self.search_history.append(search_record)
        
        return ranked_jobs[:max_results]
    
    def search_indeed(self, keywords: List[str], location: str, max_results: int) -> List[JobPosting]:
        """Search Indeed for jobs (simulated - would need actual API integration)"""
        # This is a simulation - in practice you'd need Indeed's API
        jobs = []
        for i in range(min(max_results, 10)):
            job = JobPosting(
                title=f"{keywords[0].title()} Developer",
                company=f"Tech Company {i+1}",
                location=location,
                description=f"Looking for a {keywords[0]} developer with experience in modern web technologies.",
                salary=f"${80000 + i*5000} - ${90000 + i*5000}",
                requirements=[f"Experience with {keywords[0]}", "Bachelor's degree", "3+ years experience"],
                benefits=["Health insurance", "401k", "Remote work"],
                posted_date=(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d"),
                application_url=f"https://indeed.com/job/{i}",
                source="Indeed",
                job_id=f"indeed_{i}",
                skills_required=keywords,
                experience_level="mid",
                job_type="full-time",
                remote_work=True
            )
            jobs.append(job)
        return jobs
    
    def search_github_jobs(self, keywords: List[str], location: str, max_results: int) -> List[JobPosting]:
        """Search GitHub Jobs API"""
        jobs = []
        try:
            # GitHub Jobs API endpoint
            url = "https://jobs.github.com/positions.json"
            params = {
                "search": " ".join(keywords),
                "location": location,
                "full_time": "true" if "full-time" in self.user_preferences["job_type"] else "false"
            }
            
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 200:
                data = response.json()
                for i, job_data in enumerate(data[:max_results]):
                    job = JobPosting(
                        title=job_data.get("title", "Unknown"),
                        company=job_data.get("company", "Unknown"),
                        location=job_data.get("location", "Unknown"),
                        description=job_data.get("description", ""),
                        salary=None,
                        requirements=self.extract_requirements(job_data.get("description", "")),
                        benefits=[],
                        posted_date=job_data.get("created_at", ""),
                        application_url=job_data.get("url", ""),
                        source="GitHub Jobs",
                        job_id=job_data.get("id", f"github_{i}"),
                        skills_required=keywords,
                        experience_level=self.determine_experience_level(job_data.get("description", "")),
                        job_type="full-time",
                        remote_work="remote" in job_data.get("location", "").lower()
                    )
                    jobs.append(job)
        except Exception as e:
            print(f"Error searching GitHub Jobs: {e}")
        
        return jobs
    
    def extract_requirements(self, description: str) -> List[str]:
        """Extract requirements from job description"""
        requirements = []
        # Simple regex patterns to find requirements
        patterns = [
            r"(\d+)\+?\s*years?\s*experience",
            r"bachelor'?s?\s*degree",
            r"master'?s?\s*degree",
            r"proficient\s+in\s+([^.,]+)",
            r"experience\s+with\s+([^.,]+)",
            r"knowledge\s+of\s+([^.,]+)"
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            requirements.extend(matches)
        
        return list(set(requirements))
    
    def determine_experience_level(self, description: str) -> str:
        """Determine experience level from job description"""
        description_lower = description.lower()
        
        if any(word in description_lower for word in ["senior", "lead", "principal", "5+ years", "10+ years"]):
            return "senior"
        elif any(word in description_lower for word in ["junior", "entry", "0-2 years", "1-3 years"]):
            return "junior"
        else:
            return "mid"
    
    def filter_jobs(self, jobs: List[JobPosting], keywords: List[str], 
                    experience_level: str, job_type: str) -> List[JobPosting]:
        """Filter jobs based on criteria"""
        filtered = []
        
        for job in jobs:
            # Check if job matches basic criteria
            if (self.matches_experience_level(job, experience_level) and
                self.matches_job_type(job, job_type) and
                self.matches_keywords(job, keywords)):
                filtered.append(job)
        
        return filtered
    
    def matches_experience_level(self, job: JobPosting, target_level: str) -> bool:
        """Check if job matches experience level"""
        if not job.experience_level:
            return True
        
        level_mapping = {"junior": 0, "mid": 1, "senior": 2}
        job_level = level_mapping.get(job.experience_level, 1)
        target_level_num = level_mapping.get(target_level, 1)
        
        # Allow jobs at same level or one level above
        return job_level >= target_level_num - 1
    
    def matches_job_type(self, job: JobPosting, target_type: str) -> bool:
        """Check if job matches job type"""
        if not job.job_type:
            return True
        return job.job_type.lower() == target_type.lower()
    
    def matches_keywords(self, job: JobPosting, keywords: List[str]) -> bool:
        """Check if job matches keywords"""
        job_text = f"{job.title} {job.description}".lower()
        return any(keyword.lower() in job_text for keyword in keywords)
    
    def rank_jobs(self, jobs: List[JobPosting], keywords: List[str]) -> List[JobPosting]:
        """Rank jobs by relevance score"""
        for job in jobs:
            job.score = self.calculate_relevance_score(job, keywords)
        
        return sorted(jobs, key=lambda x: x.score, reverse=True)
    
    def calculate_relevance_score(self, job: JobPosting, keywords: List[str]) -> float:
        """Calculate relevance score for a job"""
        score = 0.0
        
        # Title match (highest weight)
        title_lower = job.title.lower()
        for keyword in keywords:
            if keyword.lower() in title_lower:
                score += 10.0
        
        # Description match
        desc_lower = job.description.lower()
        for keyword in keywords:
            if keyword.lower() in desc_lower:
                score += 2.0
        
        # Skills match
        if job.skills_required:
            for skill in keywords:
                if skill.lower() in [s.lower() for s in job.skills_required]:
                    score += 5.0
        
        # Recent posting bonus
        try:
            posted_date = datetime.fromisoformat(job.posted_date.replace('Z', '+00:00'))
            days_old = (datetime.now() - posted_date).days
            if days_old <= 7:
                score += 3.0
            elif days_old <= 30:
                score += 1.0
        except:
            pass
        
        # Remote work bonus
        if job.remote_work:
            score += 2.0
        
        return score
    
    def save_job(self, job: JobPosting):
        """Save a job for later review"""
        if not any(saved_job.job_id == job.job_id for saved_job in self.saved_jobs):
            self.saved_jobs.append(job)
            print(f"💾 Saved job: {job.title} at {job.company}")
        else:
            print(f"⚠️  Job already saved: {job.title}")
    
    def get_saved_jobs(self) -> List[JobPosting]:
        """Get list of saved jobs"""
        return self.saved_jobs
    
    def export_jobs(self, jobs: List[JobPosting], filename: str = None):
        """Export jobs to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jobs_export_{timestamp}.json"
        
        export_data = []
        for job in jobs:
            export_data.append({
                "title": job.title,
                "company": job.company,
                "location": job.location,
                "description": job.description,
                "salary": job.salary,
                "requirements": job.requirements,
                "benefits": job.benefits,
                "posted_date": job.posted_date,
                "application_url": job.application_url,
                "source": job.source,
                "job_id": job.job_id,
                "skills_required": job.skills_required,
                "experience_level": job.experience_level,
                "job_type": job.job_type,
                "remote_work": job.remote_work
            })
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        print(f"📁 Exported {len(jobs)} jobs to {filename}")
    
    def update_preferences(self, new_preferences: Dict[str, Any]):
        """Update user preferences"""
        self.user_preferences.update(new_preferences)
        self.config["user_preferences"] = self.user_preferences
        self.save_config(self.config)
        print("✅ Preferences updated successfully!")
    
    def get_search_history(self) -> List[Dict[str, Any]]:
        """Get search history"""
        return self.search_history
    
    def display_jobs(self, jobs: List[JobPosting], max_display: int = 10):
        """Display jobs in a formatted way"""
        print(f"\n📋 Found {len(jobs)} jobs:")
        print("=" * 80)
        
        for i, job in enumerate(jobs[:max_display]):
            print(f"\n{i+1}. {job.title}")
            print(f"   🏢 {job.company}")
            print(f"   📍 {job.location}")
            if job.salary:
                print(f"   💰 {job.salary}")
            print(f"   📅 Posted: {job.posted_date}")
            print(f"   🔗 Apply: {job.application_url}")
            print(f"   📊 Source: {job.source}")
            if hasattr(job, 'score'):
                print(f"   ⭐ Relevance Score: {job.score:.1f}")
            print("-" * 40)

def main():
    """Main function to demonstrate the job search agent"""
    print("🚀 Starting Job Search Agent...")
    
    # Initialize the agent
    agent = JobSearchAgent()
    
    # Example search
    print("\n🔍 Performing sample job search...")
    jobs = agent.search_jobs(
        keywords=["python", "developer", "software engineer"],
        location="remote",
        experience_level="mid",
        max_results=20
    )
    
    # Display results
    agent.display_jobs(jobs, max_display=5)
    
    # Save some jobs
    if jobs:
        print(f"\n💾 Saving top job...")
        agent.save_job(jobs[0])
    
    # Export results
    agent.export_jobs(jobs)
    
    print("\n✨ Job search completed! Check the exported file for all results.")

if __name__ == "__main__":
    main()