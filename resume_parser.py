#!/usr/bin/env python3
"""
Resume Parser - Extracts key information from resumes for job matching
"""

import re
import json
import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
import PyPDF2
from docx import Document
import spacy
from datetime import datetime
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ResumeProfile:
    """Data class for parsed resume information"""
    name: str
    email: str
    phone: Optional[str]
    location: Optional[str]
    summary: Optional[str]
    skills: List[str]
    experience: List[Dict[str, Any]]
    education: List[Dict[str, Any]]
    projects: List[Dict[str, Any]]
    certifications: List[str]
    languages: List[str]
    linkedin: Optional[str]
    github: Optional[str]
    portfolio: Optional[str]
    years_experience: float
    current_role: Optional[str]
    target_roles: List[str]
    salary_expectation: Optional[str]
    remote_preference: Optional[str]
    relocation_willingness: bool
    parsed_date: str

class ResumeParser:
    """Advanced resume parser with multiple format support"""
    
    def __init__(self):
        self.nlp = None
        try:
            # Load English language model for NLP
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
        
        # Common skill patterns
        self.skill_patterns = [
            r'\b(python|java|javascript|react|node\.js|aws|docker|kubernetes|sql|mongodb|postgresql|git|agile|scrum)\b',
            r'\b(machine learning|ai|artificial intelligence|data science|analytics|statistics)\b',
            r'\b(html|css|bootstrap|jquery|angular|vue\.js|typescript|php|ruby|go|rust|c\+\+|c#)\b',
            r'\b(devops|ci/cd|jenkins|terraform|ansible|kubernetes|microservices|api|rest|graphql)\b',
            r'\b(project management|leadership|team management|mentoring|agile|scrum|kanban)\b'
        ]
        
        # Experience patterns
        self.experience_patterns = [
            r'(\d{4})\s*[-–]\s*(\d{4}|present|current|now)',
            r'(\d{4})\s*[-–]\s*(\d{4}|present|current|now)',
            r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4}|present|current|now)'
        ]
        
        # Education patterns
        self.education_patterns = [
            r'(bachelor|master|phd|b\.s|m\.s|ph\.d|bachelor\'s|master\'s|doctorate)',
            r'(computer science|engineering|information technology|software|data science)',
            r'(university|college|institute|school)'
        ]
    
    def parse_resume(self, file_path: str) -> ResumeProfile:
        """Parse resume from file and extract information"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_extension == '.pdf':
                text = self._extract_text_from_pdf(file_path)
            elif file_extension == '.docx':
                text = self._extract_text_from_docx(file_path)
            elif file_extension == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
            
            return self._parse_text(text)
            
        except Exception as e:
            logger.error(f"Error parsing resume: {e}")
            raise
    
    def _extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            logger.error(f"Error reading PDF: {e}")
            raise
        return text
    
    def _extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error reading DOCX: {e}")
            raise
    
    def _parse_text(self, text: str) -> ResumeProfile:
        """Parse text and extract resume information"""
        # Extract basic information
        name = self._extract_name(text)
        email = self._extract_email(text)
        phone = self._extract_phone(text)
        location = self._extract_location(text)
        summary = self._extract_summary(text)
        skills = self._extract_skills(text)
        experience = self._extract_experience(text)
        education = self._extract_education(text)
        projects = self._extract_projects(text)
        certifications = self._extract_certifications(text)
        languages = self._extract_languages(text)
        linkedin = self._extract_linkedin(text)
        github = self._extract_github(text)
        portfolio = self._extract_portfolio(text)
        
        # Calculate derived fields
        years_experience = self._calculate_years_experience(experience)
        current_role = self._extract_current_role(experience)
        target_roles = self._suggest_target_roles(skills, experience)
        salary_expectation = self._extract_salary_expectation(text)
        remote_preference = self._extract_remote_preference(text)
        relocation_willingness = self._extract_relocation_willingness(text)
        
        return ResumeProfile(
            name=name,
            email=email,
            phone=phone,
            location=location,
            summary=summary,
            skills=skills,
            experience=experience,
            education=education,
            projects=projects,
            certifications=certifications,
            languages=languages,
            linkedin=linkedin,
            github=github,
            portfolio=portfolio,
            years_experience=years_experience,
            current_role=current_role,
            target_roles=target_roles,
            salary_expectation=salary_expectation,
            remote_preference=remote_preference,
            relocation_willingness=relocation_willingness,
            parsed_date=datetime.now().isoformat()
        )
    
    def _extract_name(self, text: str) -> str:
        """Extract name from resume text"""
        # Look for name patterns at the beginning of the document
        lines = text.split('\n')
        for line in lines[:10]:  # Check first 10 lines
            line = line.strip()
            if line and len(line.split()) <= 4:  # Name is usually 1-4 words
                # Check if it looks like a name (no special characters, proper case)
                if re.match(r'^[A-Z][a-z]+(\s+[A-Z][a-z]+)*$', line):
                    return line
        return "Unknown"
    
    def _extract_email(self, text: str) -> str:
        """Extract email address from text"""
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        match = re.search(email_pattern, text)
        return match.group(0) if match else ""
    
    def _extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from text"""
        phone_patterns = [
            r'\+?1?[-.\s]?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            r'\+?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,4}[-.\s]?[0-9]{1,4}'
        ]
        
        for pattern in phone_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(0)
        return None
    
    def _extract_location(self, text: str) -> Optional[str]:
        """Extract location from text"""
        # Look for common location patterns
        location_patterns = [
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z]{2})',  # City, State
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*([A-Z][a-z]+)',  # City, Country
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text)
            if match:
                return f"{match.group(1)}, {match.group(2)}"
        
        # Look for remote indicators
        if re.search(r'\bremote\b', text, re.IGNORECASE):
            return "Remote"
        
        return None
    
    def _extract_summary(self, text: str) -> Optional[str]:
        """Extract professional summary from text"""
        # Look for summary section
        summary_patterns = [
            r'(?:summary|profile|objective)[:\s]+([^•\n]+(?:\n[^•\n]+)*)',
            r'(?:about|overview)[:\s]+([^•\n]+(?:\n[^•\n]+)*)'
        ]
        
        for pattern in summary_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None
    
    def _extract_skills(self, text: str) -> List[str]:
        """Extract skills from text"""
        skills = set()
        
        # Extract skills using patterns
        for pattern in self.skill_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            skills.update(matches)
        
        # Look for skills section
        skills_section_patterns = [
            r'(?:skills|technologies|tools)[:\s]+([^•\n]+(?:\n[^•\n]+)*)',
            r'(?:technical skills|programming languages)[:\s]+([^•\n]+(?:\n[^•\n]+)*)'
        ]
        
        for pattern in skills_section_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                skills_text = match.group(1)
                # Extract individual skills
                skill_matches = re.findall(r'\b\w+(?:\+\+|\#)?\b', skills_text)
                skills.update(skill_matches)
        
        return list(skills)
    
    def _extract_experience(self, text: str) -> List[Dict[str, Any]]:
        """Extract work experience from text"""
        experience = []
        
        # Look for experience section
        exp_patterns = [
            r'(?:experience|work history|employment)[:\s]+([^•\n]+(?:\n[^•\n]+)*)',
            r'(?:professional experience|career)[:\s]+([^•\n]+(?:\n[^•\n]+)*)'
        ]
        
        for pattern in exp_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                exp_text = match.group(1)
                # Parse individual experiences
                exp_entries = self._parse_experience_entries(exp_text)
                experience.extend(exp_entries)
        
        return experience
    
    def _parse_experience_entries(self, text: str) -> List[Dict[str, Any]]:
        """Parse individual experience entries"""
        entries = []
        
        # Split by common separators
        exp_sections = re.split(r'\n\s*\n|\n\s*•\s*', text)
        
        for section in exp_sections:
            if len(section.strip()) < 20:  # Skip very short sections
                continue
            
            # Extract company and title
            company_match = re.search(r'([A-Z][A-Za-z\s&]+(?:Inc|Corp|LLC|Ltd)?)', section)
            title_match = re.search(r'([A-Z][a-z\s]+(?:Developer|Engineer|Manager|Analyst|Specialist))', section)
            
            if company_match and title_match:
                entry = {
                    'company': company_match.group(1).strip(),
                    'title': title_match.group(1).strip(),
                    'duration': self._extract_duration(section),
                    'description': section.strip()
                }
                entries.append(entry)
        
        return entries
    
    def _extract_duration(self, text: str) -> Optional[str]:
        """Extract duration from experience text"""
        duration_patterns = [
            r'(\d{4})\s*[-–]\s*(\d{4}|present|current|now)',
            r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4}|present|current|now)'
        ]
        
        for pattern in duration_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return f"{match.group(1)} - {match.group(2)}"
        
        return None
    
    def _extract_education(self, text: str) -> List[Dict[str, Any]]:
        """Extract education information from text"""
        education = []
        
        # Look for education section
        edu_patterns = [
            r'(?:education|academic|qualifications)[:\s]+([^•\n]+(?:\n[^•\n]+)*)',
            r'(?:degree|university|college)[:\s]+([^•\n]+(?:\n[^•\n]+)*)'
        ]
        
        for pattern in edu_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                edu_text = match.group(1)
                # Parse individual education entries
                edu_entries = self._parse_education_entries(edu_text)
                education.extend(edu_entries)
        
        return education
    
    def _parse_education_entries(self, text: str) -> List[Dict[str, Any]]:
        """Parse individual education entries"""
        entries = []
        
        # Split by common separators
        edu_sections = re.split(r'\n\s*\n|\n\s*•\s*', text)
        
        for section in edu_sections:
            if len(section.strip()) < 15:  # Skip very short sections
                continue
            
            # Extract degree and institution
            degree_match = re.search(r'(bachelor|master|phd|b\.s|m\.s|ph\.d|bachelor\'s|master\'s|doctorate)', section, re.IGNORECASE)
            institution_match = re.search(r'([A-Z][A-Za-z\s&]+(?:University|College|Institute|School))', section)
            
            if degree_match or institution_match:
                entry = {
                    'degree': degree_match.group(1) if degree_match else "Unknown",
                    'institution': institution_match.group(1) if institution_match else "Unknown",
                    'year': self._extract_year(section),
                    'description': section.strip()
                }
                entries.append(entry)
        
        return entries
    
    def _extract_year(self, text: str) -> Optional[str]:
        """Extract year from text"""
        year_match = re.search(r'\b(19|20)\d{2}\b', text)
        return year_match.group(0) if year_match else None
    
    def _extract_projects(self, text: str) -> List[Dict[str, Any]]:
        """Extract project information from text"""
        projects = []
        
        # Look for projects section
        project_patterns = [
            r'(?:projects|portfolio|achievements)[:\s]+([^•\n]+(?:\n[^•\n]+)*)',
            r'(?:key projects|notable work)[:\s]+([^•\n]+(?:\n[^•\n]+)*)'
        ]
        
        for pattern in project_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                project_text = match.group(1)
                # Parse individual projects
                project_entries = self._parse_project_entries(project_text)
                projects.extend(project_entries)
        
        return projects
    
    def _parse_project_entries(self, text: str) -> List[Dict[str, Any]]:
        """Parse individual project entries"""
        entries = []
        
        # Split by common separators
        project_sections = re.split(r'\n\s*\n|\n\s*•\s*', text)
        
        for section in project_sections:
            if len(section.strip()) < 20:  # Skip very short sections
                continue
            
            # Extract project name and description
            project_match = re.search(r'([A-Z][A-Za-z\s]+(?:App|System|Platform|Tool|Dashboard))', section)
            
            if project_match:
                entry = {
                    'name': project_match.group(1).strip(),
                    'description': section.strip(),
                    'technologies': self._extract_technologies_from_text(section)
                }
                entries.append(entry)
        
        return entries
    
    def _extract_technologies_from_text(self, text: str) -> List[str]:
        """Extract technologies mentioned in text"""
        tech_patterns = [
            r'\b(python|java|javascript|react|node\.js|aws|docker|sql|mongodb|git)\b',
            r'\b(html|css|bootstrap|jquery|angular|vue\.js|typescript|php|ruby|go)\b'
        ]
        
        technologies = set()
        for pattern in tech_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            technologies.update(matches)
        
        return list(technologies)
    
    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications from text"""
        cert_patterns = [
            r'(?:certifications|certificates|credentials)[:\s]+([^•\n]+(?:\n[^•\n]+)*)',
            r'(?:aws|azure|google|cisco|microsoft|oracle)\s+certified',
            r'(?:pmp|scrum|agile|six\s+sigma|lean)\s+certification'
        ]
        
        certifications = []
        for pattern in cert_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            certifications.extend(matches)
        
        return list(set(certifications))
    
    def _extract_languages(self, text: str) -> List[str]:
        """Extract languages from text"""
        language_patterns = [
            r'(?:languages|fluent in|speak)[:\s]+([^•\n]+(?:\n[^•\n]+)*)',
            r'\b(english|spanish|french|german|chinese|japanese|korean|arabic|hindi|portuguese)\b'
        ]
        
        languages = []
        for pattern in language_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            languages.extend(matches)
        
        return list(set(languages))
    
    def _extract_linkedin(self, text: str) -> Optional[str]:
        """Extract LinkedIn profile URL"""
        linkedin_pattern = r'https?://(?:www\.)?linkedin\.com/in/[A-Za-z0-9-]+'
        match = re.search(linkedin_pattern, text)
        return match.group(0) if match else None
    
    def _extract_github(self, text: str) -> Optional[str]:
        """Extract GitHub profile URL"""
        github_pattern = r'https?://(?:www\.)?github\.com/[A-Za-z0-9-]+'
        match = re.search(github_pattern, text)
        return match.group(0) if match else None
    
    def _extract_portfolio(self, text: str) -> Optional[str]:
        """Extract portfolio URL"""
        portfolio_patterns = [
            r'https?://(?:www\.)?[A-Za-z0-9-]+\.(?:com|net|org|dev|io)',
            r'(?:portfolio|website|blog)[:\s]+(https?://[^\s]+)'
        ]
        
        for pattern in portfolio_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0) if 'http' in match.group(0) else match.group(1)
        
        return None
    
    def _calculate_years_experience(self, experience: List[Dict[str, Any]]) -> float:
        """Calculate total years of experience"""
        total_years = 0.0
        
        for exp in experience:
            duration = exp.get('duration', '')
            if duration:
                # Extract years from duration
                years = self._extract_years_from_duration(duration)
                if years:
                    total_years += years
        
        return round(total_years, 1)
    
    def _extract_years_from_duration(self, duration: str) -> Optional[float]:
        """Extract years from duration string"""
        # Look for year patterns
        year_pattern = r'(\d{4})\s*[-–]\s*(\d{4}|present|current|now)'
        match = re.search(year_pattern, duration)
        
        if match:
            start_year = int(match.group(1))
            end_year_str = match.group(2)
            
            if end_year_str.lower() in ['present', 'current', 'now']:
                end_year = datetime.now().year
            else:
                end_year = int(end_year_str)
            
            return end_year - start_year
        
        return None
    
    def _extract_current_role(self, experience: List[Dict[str, Any]]) -> Optional[str]:
        """Extract current role from experience"""
        if not experience:
            return None
        
        # Look for current role (usually first in list, or marked as current)
        for exp in experience:
            duration = exp.get('duration', '')
            if 'present' in duration.lower() or 'current' in duration.lower():
                return exp.get('title')
        
        # If no current marker, return the first role
        return experience[0].get('title') if experience else None
    
    def _suggest_target_roles(self, skills: List[str], experience: List[Dict[str, Any]]) -> List[str]:
        """Suggest target roles based on skills and experience"""
        target_roles = []
        
        # Map skills to common job titles
        skill_role_mapping = {
            'python': ['Python Developer', 'Software Engineer', 'Backend Developer'],
            'javascript': ['JavaScript Developer', 'Frontend Developer', 'Full Stack Developer'],
            'react': ['React Developer', 'Frontend Developer', 'UI Developer'],
            'aws': ['DevOps Engineer', 'Cloud Engineer', 'Infrastructure Engineer'],
            'machine learning': ['Machine Learning Engineer', 'Data Scientist', 'AI Engineer'],
            'data science': ['Data Scientist', 'Data Analyst', 'Business Intelligence Developer']
        }
        
        for skill in skills:
            if skill.lower() in skill_role_mapping:
                target_roles.extend(skill_role_mapping[skill.lower()])
        
        # Remove duplicates and return
        return list(set(target_roles))
    
    def _extract_salary_expectation(self, text: str) -> Optional[str]:
        """Extract salary expectation from text"""
        salary_patterns = [
            r'(?:salary|compensation|pay)[:\s]+([$]?\d{1,3}(?:,\d{3})*(?:k|K)?(?:\s*[-–]\s*[$]?\d{1,3}(?:,\d{3})*(?:k|K)?)?)',
            r'(?:expected|desired|target)\s+(?:salary|compensation)[:\s]+([$]?\d{1,3}(?:,\d{3})*(?:k|K)?(?:\s*[-–]\s*[$]?\d{1,3}(?:,\d{3})*(?:k|K)?)?)'
        ]
        
        for pattern in salary_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1)
        
        return None
    
    def _extract_remote_preference(self, text: str) -> Optional[str]:
        """Extract remote work preference from text"""
        if re.search(r'\bremote\b', text, re.IGNORECASE):
            return "remote"
        elif re.search(r'\bhybrid\b', text, re.IGNORECASE):
            return "hybrid"
        elif re.search(r'\bonsite\b', text, re.IGNORECASE):
            return "onsite"
        
        return None
    
    def _extract_relocation_willingness(self, text: str) -> bool:
        """Extract relocation willingness from text"""
        relocation_indicators = [
            r'\bwilling\s+to\s+relocate\b',
            r'\bopen\s+to\s+relocation\b',
            r'\brelocation\s+available\b',
            r'\bcan\s+relocate\b'
        ]
        
        for pattern in relocation_indicators:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def save_profile(self, profile: ResumeProfile, file_path: str):
        """Save parsed profile to JSON file"""
        try:
            with open(file_path, 'w') as f:
                json.dump(asdict(profile), f, indent=2, default=str)
            logger.info(f"Profile saved to {file_path}")
        except Exception as e:
            logger.error(f"Error saving profile: {e}")
            raise
    
    def load_profile(self, file_path: str) -> ResumeProfile:
        """Load profile from JSON file"""
        try:
            with open(file_path, 'r') as f:
                data = json.load(f)
            
            # Convert back to ResumeProfile object
            return ResumeProfile(**data)
        except Exception as e:
            logger.error(f"Error loading profile: {e}")
            raise

def main():
    """Demo function to test resume parsing"""
    parser = ResumeParser()
    
    # Example usage
    print("Resume Parser Demo")
    print("=" * 50)
    
    # You would typically use this with an actual resume file
    # profile = parser.parse_resume("path/to/resume.pdf")
    # parser.save_profile(profile, "parsed_profile.json")
    
    print("Resume parser initialized successfully!")
    print("Use parse_resume() method with your resume file to extract information.")

if __name__ == "__main__":
    main()