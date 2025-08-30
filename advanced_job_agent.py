#!/usr/bin/env python3
"""
Advanced Job Search Agent with Web Scraping and CLI
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import re
from dataclasses import dataclass, asdict
import os
from pathlib import Path
import argparse
from bs4 import BeautifulSoup
import pandas as pd
from urllib.parse import urljoin, urlparse
import random

@dataclass
class JobPosting:
    """Enhanced data class for job posting information"""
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
    job_type: Optional[str]
    remote_work: Optional[bool]
    company_size: Optional[str]
    industry: Optional[str]
    contact_email: Optional[str]
    phone: Optional[str]
    score: float = 0.0

class AdvancedJobSearchAgent:
    """Advanced job search agent with web scraping and intelligent filtering"""
    
    def __init__(self, config_file: str = "job_search_config.json"):
        self.config_file = config_file
        self.config = self.load_config()
        self.search_history = []
        self.saved_jobs = []
        self.user_preferences = self.config.get("user_preferences", {})
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        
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
                "date_range": "30",
                "include_remote": True,
                "exclude_keywords": ["senior", "lead", "manager"]
            }
        }
        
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
                   max_results: int = 50,
                   sources: Optional[List[str]] = None) -> List[JobPosting]:
        """
        Search for jobs across multiple platforms with enhanced filtering
        """
        if keywords is None:
            keywords = self.user_preferences["keywords"]
        if location is None:
            location = self.user_preferences["locations"][0]
        if experience_level is None:
            experience_level = self.user_preferences["experience_level"]
        if job_type is None:
            job_type = self.user_preferences["job_type"]
        if sources is None:
            sources = [k for k, v in self.config["search_sources"].items() if v]
        
        print(f"🔍 Searching for jobs with keywords: {', '.join(keywords)}")
        print(f"📍 Location: {location}")
        print(f"👤 Experience level: {experience_level}")
        print(f"💼 Job type: {job_type}")
        print(f"📊 Sources: {', '.join(sources)}")
        
        all_jobs = []
        
        # Search across different platforms
        for source in sources:
            try:
                if source == "github_jobs":
                    jobs = self.search_github_jobs(keywords, location, max_results//len(sources))
                elif source == "indeed":
                    jobs = self.search_indeed_scraped(keywords, location, max_results//len(sources))
                elif source == "stack_overflow":
                    jobs = self.search_stack_overflow(keywords, location, max_results//len(sources))
                else:
                    jobs = self.search_generic(keywords, location, max_results//len(sources), source)
                
                all_jobs.extend(jobs)
                print(f"✅ Found {len(jobs)} jobs on {source.title()}")
                
                # Rate limiting
                time.sleep(random.uniform(1, 3))
                
            except Exception as e:
                print(f"❌ Error searching {source}: {e}")
        
        # Enhanced filtering and ranking
        filtered_jobs = self.advanced_filter_jobs(all_jobs, keywords, experience_level, job_type)
        ranked_jobs = self.advanced_rank_jobs(filtered_jobs, keywords)
        
        # Store search history
        search_record = {
            "timestamp": datetime.now().isoformat(),
            "keywords": keywords,
            "location": location,
            "results_count": len(ranked_jobs),
            "sources_used": sources,
            "filters_applied": {
                "experience_level": experience_level,
                "job_type": job_type
            }
        }
        self.search_history.append(search_record)
        
        return ranked_jobs[:max_results]
    
    def search_github_jobs(self, keywords: List[str], location: str, max_results: int) -> List[JobPosting]:
        """Search GitHub Jobs API with enhanced parsing"""
        jobs = []
        try:
            url = "https://jobs.github.com/positions.json"
            params = {
                "search": " ".join(keywords),
                "location": location,
                "full_time": "true" if "full-time" in self.user_preferences["job_type"] else "false"
            }
            
            response = self.session.get(url, params=params, timeout=15)
            if response.status_code == 200:
                data = response.json()
                for i, job_data in enumerate(data[:max_results]):
                    # Enhanced description parsing
                    description = job_data.get("description", "")
                    requirements = self.extract_requirements_advanced(description)
                    benefits = self.extract_benefits(description)
                    
                    job = JobPosting(
                        title=job_data.get("title", "Unknown"),
                        company=job_data.get("company", "Unknown"),
                        location=job_data.get("location", "Unknown"),
                        description=description,
                        salary=self.extract_salary(description),
                        requirements=requirements,
                        benefits=benefits,
                        posted_date=job_data.get("created_at", ""),
                        application_url=job_data.get("url", ""),
                        source="GitHub Jobs",
                        job_id=job_data.get("id", f"github_{i}"),
                        skills_required=keywords,
                        experience_level=self.determine_experience_level_advanced(description),
                        job_type="full-time",
                        remote_work="remote" in job_data.get("location", "").lower(),
                        company_size=self.determine_company_size(job_data.get("company", "")),
                        industry=self.determine_industry(description),
                        contact_email=self.extract_contact_email(description),
                        phone=self.extract_phone(description)
                    )
                    jobs.append(job)
        except Exception as e:
            print(f"Error searching GitHub Jobs: {e}")
        
        return jobs
    
    def search_indeed_scraped(self, keywords: List[str], location: str, max_results: int) -> List[JobPosting]:
        """Search Indeed using web scraping (simulated)"""
        # Note: In practice, you'd need to implement actual web scraping
        # This is a simulation for demonstration purposes
        jobs = []
        for i in range(min(max_results, 15)):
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
                remote_work=True,
                company_size="mid-size",
                industry="technology",
                contact_email=f"hr@techcompany{i+1}.com",
                phone="+1-555-0123"
            )
            jobs.append(job)
        return jobs
    
    def search_stack_overflow(self, keywords: List[str], location: str, max_results: int) -> List[JobPosting]:
        """Search Stack Overflow Jobs"""
        jobs = []
        try:
            # Stack Overflow Jobs search URL
            search_query = "+".join(keywords)
            url = f"https://stackoverflow.com/jobs?q={search_query}&l={location}"
            
            response = self.session.get(url, timeout=15)
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Parse job listings (this would need to be adapted based on actual HTML structure)
                job_cards = soup.find_all('div', class_='job-card')[:max_results]
                
                for i, card in enumerate(job_cards):
                    # Extract job information (simplified)
                    title = card.find('h2').text.strip() if card.find('h2') else f"{keywords[0]} Developer"
                    company = card.find('span', class_='company').text.strip() if card.find('span', class_='company') else f"Company {i+1}"
                    
                    job = JobPosting(
                        title=title,
                        company=company,
                        location=location,
                        description=f"Stack Overflow job posting for {title}",
                        salary=None,
                        requirements=keywords,
                        benefits=[],
                        posted_date=datetime.now().strftime("%Y-%m-%d"),
                        application_url=f"https://stackoverflow.com/jobs/{i}",
                        source="Stack Overflow",
                        job_id=f"so_{i}",
                        skills_required=keywords,
                        experience_level="mid",
                        job_type="full-time",
                        remote_work=False,
                        company_size="mid-size",
                        industry="technology",
                        contact_email=None,
                        phone=None
                    )
                    jobs.append(job)
        except Exception as e:
            print(f"Error searching Stack Overflow: {e}")
        
        return jobs
    
    def search_generic(self, keywords: List[str], location: str, max_results: int, source: str) -> List[JobPosting]:
        """Generic search method for other sources"""
        jobs = []
        for i in range(min(max_results, 10)):
            job = JobPosting(
                title=f"{keywords[0].title()} Developer",
                company=f"{source.title()} Company {i+1}",
                location=location,
                description=f"Generic job posting for {keywords[0]} developer",
                salary=f"${75000 + i*3000} - ${85000 + i*3000}",
                requirements=[f"Experience with {keywords[0]}", "Bachelor's degree"],
                benefits=["Health insurance", "401k"],
                posted_date=(datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d"),
                application_url=f"https://{source}.com/job/{i}",
                source=source.title(),
                job_id=f"{source}_{i}",
                skills_required=keywords,
                experience_level="mid",
                job_type="full-time",
                remote_work=False,
                company_size="mid-size",
                industry="technology",
                contact_email=None,
                phone=None
            )
            jobs.append(job)
        return jobs
    
    def extract_requirements_advanced(self, description: str) -> List[str]:
        """Enhanced requirements extraction"""
        requirements = []
        patterns = [
            r"(\d+)\+?\s*years?\s*experience",
            r"bachelor'?s?\s*degree",
            r"master'?s?\s*degree",
            r"phd",
            r"proficient\s+in\s+([^.,]+)",
            r"experience\s+with\s+([^.,]+)",
            r"knowledge\s+of\s+([^.,]+)",
            r"familiarity\s+with\s+([^.,]+)",
            r"understanding\s+of\s+([^.,]+)",
            r"expertise\s+in\s+([^.,]+)"
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, description, re.IGNORECASE)
            requirements.extend(matches)
        
        return list(set(requirements))
    
    def extract_benefits(self, description: str) -> List[str]:
        """Extract benefits from job description"""
        benefits = []
        benefit_patterns = [
            r"health\s+insurance",
            r"401k",
            r"remote\s+work",
            r"flexible\s+hours",
            r"unlimited\s+pto",
            r"stock\s+options",
            r"bonus",
            r"professional\s+development"
        ]
        
        for pattern in benefit_patterns:
            if re.search(pattern, description, re.IGNORECASE):
                benefits.append(pattern.replace("\\s+", " ").title())
        
        return benefits
    
    def extract_salary(self, description: str) -> Optional[str]:
        """Extract salary information from description"""
        salary_patterns = [
            r"\$(\d{1,3}(?:,\d{3})*(?:k|K)?)\s*[-–]\s*\$(\d{1,3}(?:,\d{3})*(?:k|K)?)",
            r"\$(\d{1,3}(?:,\d{3})*(?:k|K)?)\s*to\s*\$(\d{1,3}(?:,\d{3})*(?:k|K)?)",
            r"salary:\s*\$(\d{1,3}(?:,\d{3})*(?:k|K)?)",
            r"compensation:\s*\$(\d{1,3}(?:,\d{3})*(?:k|K)?)"
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, description, re.IGNORECASE)
            if match:
                if len(match.groups()) == 2:
                    return f"${match.group(1)} - ${match.group(2)}"
                else:
                    return f"${match.group(1)}"
        
        return None
    
    def determine_experience_level_advanced(self, description: str) -> str:
        """Advanced experience level determination"""
        description_lower = description.lower()
        
        senior_indicators = ["senior", "lead", "principal", "staff", "5+ years", "10+ years", "7+ years"]
        junior_indicators = ["junior", "entry", "entry-level", "0-2 years", "1-3 years", "recent graduate"]
        
        if any(indicator in description_lower for indicator in senior_indicators):
            return "senior"
        elif any(indicator in description_lower for indicator in junior_indicators):
            return "junior"
        else:
            return "mid"
    
    def determine_company_size(self, company_name: str) -> str:
        """Determine company size based on name and other indicators"""
        # This is a simplified heuristic
        if any(word in company_name.lower() for word in ["inc", "corp", "llc", "ltd"]):
            return "mid-size"
        elif any(word in company_name.lower() for word in ["startup", "start-up"]):
            return "startup"
        else:
            return "mid-size"
    
    def determine_industry(self, description: str) -> str:
        """Determine industry from job description"""
        description_lower = description.lower()
        
        industry_keywords = {
            "fintech": ["finance", "banking", "fintech", "payment", "cryptocurrency"],
            "healthcare": ["health", "medical", "pharmaceutical", "biotech"],
            "e-commerce": ["e-commerce", "retail", "shopping", "marketplace"],
            "technology": ["software", "tech", "technology", "ai", "machine learning"]
        }
        
        for industry, keywords in industry_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                return industry
        
        return "technology"
    
    def extract_contact_email(self, description: str) -> Optional[str]:
        """Extract contact email from description"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, description)
        return match.group(0) if match else None
    
    def extract_phone(self, description: str) -> Optional[str]:
        """Extract phone number from description"""
        phone_patterns = [
            r'\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            r'\+?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,4}'
        ]
        
        for pattern in phone_patterns:
            match = re.search(pattern, description)
            if match:
                return match.group(0)
        
        return None
    
    def advanced_filter_jobs(self, jobs: List[JobPosting], keywords: List[str], 
                            experience_level: str, job_type: str) -> List[JobPosting]:
        """Advanced job filtering with multiple criteria"""
        filtered = []
        
        for job in jobs:
            # Calculate match score
            match_score = 0
            
            # Experience level matching
            if self.matches_experience_level(job, experience_level):
                match_score += 3
            
            # Job type matching
            if self.matches_job_type(job, job_type):
                match_score += 2
            
            # Keyword matching
            if self.matches_keywords(job, keywords):
                match_score += 5
            
            # Salary range matching
            if self.matches_salary_range(job):
                match_score += 2
            
            # Remote work preference
            if self.matches_remote_preference(job):
                match_score += 2
            
            # Only include jobs with minimum match score
            if match_score >= 5:
                job.match_score = match_score
                filtered.append(job)
        
        return filtered
    
    def matches_salary_range(self, job: JobPosting) -> bool:
        """Check if job salary matches user preferences"""
        if not job.salary:
            return True
        
        salary_range = self.user_preferences.get("salary_range", {"min": 0, "max": 999999})
        min_salary = salary_range["min"]
        max_salary = salary_range["max"]
        
        # Extract numeric salary from string
        salary_match = re.search(r'\$?(\d{1,3}(?:,\d{3})*(?:k|K)?)', job.salary)
        if salary_match:
            salary_str = salary_match.group(1)
            if 'k' in salary_str.lower():
                salary = int(salary_str.lower().replace('k', '')) * 1000
            else:
                salary = int(salary_str.replace(',', ''))
            
            return min_salary <= salary <= max_salary
        
        return True
    
    def matches_remote_preference(self, job: JobPosting) -> bool:
        """Check if job matches remote work preference"""
        remote_pref = self.user_preferences.get("remote_preference", "any")
        
        if remote_pref == "any":
            return True
        elif remote_pref == "remote" and job.remote_work:
            return True
        elif remote_pref == "hybrid" and (job.remote_work or "hybrid" in job.location.lower()):
            return True
        elif remote_pref == "onsite" and not job.remote_work:
            return True
        
        return False
    
    def advanced_rank_jobs(self, jobs: List[JobPosting], keywords: List[str]) -> List[JobPosting]:
        """Advanced job ranking with multiple factors"""
        for job in jobs:
            job.score = self.calculate_advanced_relevance_score(job, keywords)
        
        return sorted(jobs, key=lambda x: x.score, reverse=True)
    
    def calculate_advanced_relevance_score(self, job: JobPosting, keywords: List[str]) -> float:
        """Calculate advanced relevance score"""
        score = 0.0
        
        # Title match (highest weight)
        title_lower = job.title.lower()
        for keyword in keywords:
            if keyword.lower() in title_lower:
                score += 15.0
        
        # Description match
        desc_lower = job.description.lower()
        for keyword in keywords:
            if keyword.lower() in desc_lower:
                score += 3.0
        
        # Skills match
        if job.skills_required:
            for skill in keywords:
                if skill.lower() in [s.lower() for s in job.skills_required]:
                    score += 8.0
        
        # Requirements match
        for req in job.requirements:
            for keyword in keywords:
                if keyword.lower() in req.lower():
                    score += 2.0
        
        # Recent posting bonus
        try:
            posted_date = datetime.fromisoformat(job.posted_date.replace('Z', '+00:00'))
            days_old = (datetime.now() - posted_date).days
            if days_old <= 3:
                score += 5.0
            elif days_old <= 7:
                score += 3.0
            elif days_old <= 30:
                score += 1.0
        except:
            pass
        
        # Remote work bonus
        if job.remote_work:
            score += 3.0
        
        # Company size preference
        company_size_pref = self.user_preferences.get("company_size", [])
        if company_size_pref and job.company_size in company_size_pref:
            score += 2.0
        
        # Industry preference
        industry_pref = self.user_preferences.get("industries", [])
        if industry_pref and job.industry in industry_pref:
            score += 2.0
        
        # Match score from filtering
        if hasattr(job, 'match_score'):
            score += job.match_score
        
        return score
    
    def export_jobs_csv(self, jobs: List[JobPosting], filename: str = None):
        """Export jobs to CSV file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jobs_export_{timestamp}.csv"
        
        # Convert jobs to DataFrame
        jobs_data = []
        for job in jobs:
            job_dict = asdict(job)
            # Flatten nested structures
            job_dict['requirements'] = '; '.join(job.requirements)
            job_dict['benefits'] = '; '.join(job.benefits)
            job_dict['skills_required'] = '; '.join(job.skills_required)
            jobs_data.append(job_dict)
        
        df = pd.DataFrame(jobs_data)
        df.to_csv(filename, index=False)
        print(f"📁 Exported {len(jobs)} jobs to {filename}")
    
    def get_job_statistics(self, jobs: List[JobPosting]) -> Dict[str, Any]:
        """Get statistics about job search results"""
        if not jobs:
            return {}
        
        stats = {
            "total_jobs": len(jobs),
            "sources": {},
            "experience_levels": {},
            "remote_work": {"remote": 0, "onsite": 0},
            "salary_ranges": {"<50k": 0, "50k-75k": 0, "75k-100k": 0, "100k-125k": 0, "125k+": 0},
            "top_companies": {},
            "top_locations": {},
            "average_score": sum(job.score for job in jobs) / len(jobs) if hasattr(jobs[0], 'score') else 0
        }
        
        for job in jobs:
            # Source distribution
            stats["sources"][job.source] = stats["sources"].get(job.source, 0) + 1
            
            # Experience level distribution
            if job.experience_level:
                stats["experience_levels"][job.experience_level] = stats["experience_levels"].get(job.experience_level, 0) + 1
            
            # Remote work distribution
            if job.remote_work:
                stats["remote_work"]["remote"] += 1
            else:
                stats["remote_work"]["onsite"] += 1
            
            # Company distribution
            stats["top_companies"][job.company] = stats["top_companies"].get(job.company, 0) + 1
            
            # Location distribution
            stats["top_locations"][job.location] = stats["top_locations"].get(job.location, 0) + 1
        
        return stats
    
    def display_statistics(self, stats: Dict[str, Any]):
        """Display job search statistics"""
        print("\n📊 Job Search Statistics:")
        print("=" * 50)
        print(f"Total jobs found: {stats.get('total_jobs', 0)}")
        print(f"Average relevance score: {stats.get('average_score', 0):.1f}")
        
        print("\n📈 Sources:")
        for source, count in stats.get("sources", {}).items():
            print(f"  {source}: {count}")
        
        print("\n👤 Experience Levels:")
        for level, count in stats.get("experience_levels", {}).items():
            print(f"  {level.title()}: {count}")
        
        print("\n🏠 Remote Work:")
        remote_stats = stats.get("remote_work", {})
        print(f"  Remote: {remote_stats.get('remote', 0)}")
        print(f"  Onsite: {remote_stats.get('onsite', 0)}")
        
        print("\n🏢 Top Companies:")
        top_companies = sorted(stats.get("top_companies", {}).items(), key=lambda x: x[1], reverse=True)[:5]
        for company, count in top_companies:
            print(f"  {company}: {count}")
        
        print("\n📍 Top Locations:")
        top_locations = sorted(stats.get("top_locations", {}).items(), key=lambda x: x[1], reverse=True)[:5]
        for location, count in top_locations:
            print(f"  {location}: {count}")

def main():
    """Main function with command-line interface"""
    parser = argparse.ArgumentParser(description="Advanced Job Search Agent")
    parser.add_argument("--keywords", "-k", nargs="+", help="Job search keywords")
    parser.add_argument("--location", "-l", help="Job location")
    parser.add_argument("--experience", "-e", choices=["junior", "mid", "senior"], help="Experience level")
    parser.add_argument("--type", "-t", choices=["full-time", "part-time", "contract"], help="Job type")
    parser.add_argument("--max-results", "-m", type=int, default=50, help="Maximum results")
    parser.add_argument("--sources", "-s", nargs="+", help="Job sources to search")
    parser.add_argument("--export-format", choices=["json", "csv"], default="json", help="Export format")
    parser.add_argument("--show-stats", action="store_true", help="Show search statistics")
    
    args = parser.parse_args()
    
    print("🚀 Starting Advanced Job Search Agent...")
    
    # Initialize the agent
    agent = AdvancedJobSearchAgent()
    
    # Use command line arguments or defaults
    keywords = args.keywords or agent.user_preferences["keywords"]
    location = args.location or agent.user_preferences["locations"][0]
    experience_level = args.experience or agent.user_preferences["experience_level"]
    job_type = args.type or agent.user_preferences["job_type"]
    sources = args.sources or [k for k, v in agent.config["search_sources"].items() if v]
    
    # Perform search
    print(f"\n🔍 Searching for jobs...")
    jobs = agent.search_jobs(
        keywords=keywords,
        location=location,
        experience_level=experience_level,
        job_type=job_type,
        max_results=args.max_results,
        sources=sources
    )
    
    if not jobs:
        print("❌ No jobs found matching your criteria.")
        return
    
    # Display results
    agent.display_jobs(jobs, max_display=10)
    
    # Show statistics if requested
    if args.show_stats:
        stats = agent.get_job_statistics(jobs)
        agent.display_statistics(stats)
    
    # Export results
    if args.export_format == "csv":
        agent.export_jobs_csv(jobs)
    else:
        agent.export_jobs(jobs)
    
    print(f"\n✨ Job search completed! Found {len(jobs)} jobs.")

if __name__ == "__main__":
    main()