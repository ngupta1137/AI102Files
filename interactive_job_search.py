#!/usr/bin/env python3
"""
Interactive Job Search Script
Provides a user-friendly interface for the job search agent
"""

import sys
import os
from advanced_job_agent import AdvancedJobSearchAgent

def print_banner():
    """Print a nice banner for the application"""
    print("=" * 60)
    print("🚀 ADVANCED JOB SEARCH AGENT")
    print("=" * 60)
    print("Find your dream job with intelligent search and filtering!")
    print("=" * 60)

def get_user_input(prompt, default=None, choices=None):
    """Get user input with validation"""
    while True:
        if default:
            user_input = input(f"{prompt} [{default}]: ").strip()
            if not user_input:
                user_input = default
        else:
            user_input = input(f"{prompt}: ").strip()
        
        if choices and user_input not in choices:
            print(f"Please choose from: {', '.join(choices)}")
            continue
        
        return user_input

def get_keywords():
    """Get job search keywords from user"""
    print("\n🔍 Enter job search keywords (comma-separated):")
    print("Examples: python, software engineer, developer, react")
    
    while True:
        keywords_input = input("Keywords: ").strip()
        if keywords_input:
            keywords = [k.strip() for k in keywords_input.split(",")]
            return keywords
        else:
            print("Please enter at least one keyword.")

def get_location():
    """Get job location from user"""
    print("\n📍 Enter job location:")
    print("Examples: remote, san francisco, new york, austin")
    
    location = input("Location: ").strip()
    return location if location else "remote"

def get_experience_level():
    """Get experience level from user"""
    print("\n👤 Select experience level:")
    print("1. Junior (0-2 years)")
    print("2. Mid-level (3-5 years)")
    print("3. Senior (5+ years)")
    
    choices = {"1": "junior", "2": "mid", "3": "senior"}
    choice = get_user_input("Choice (1-3)", "2", choices.keys())
    return choices[choice]

def get_job_type():
    """Get job type from user"""
    print("\n💼 Select job type:")
    print("1. Full-time")
    print("2. Part-time")
    print("3. Contract")
    
    choices = {"1": "full-time", "2": "part-time", "3": "contract"}
    choice = get_user_input("Choice (1-3)", "1", choices.keys())
    return choices[choice]

def get_sources():
    """Get job sources from user"""
    print("\n📊 Select job sources to search:")
    print("Available sources: github_jobs, indeed, stack_overflow")
    print("Enter comma-separated list or 'all' for all sources")
    
    sources_input = input("Sources: ").strip()
    if sources_input.lower() == "all":
        return ["github_jobs", "indeed", "stack_overflow"]
    elif sources_input:
        sources = [s.strip() for s in sources_input.split(",")]
        return sources
    else:
        return ["github_jobs"]

def get_max_results():
    """Get maximum number of results from user"""
    print("\n📈 Maximum number of results to return:")
    print("Recommended: 20-50 for detailed review")
    
    while True:
        try:
            max_results = input("Max results [50]: ").strip()
            if not max_results:
                return 50
            max_results = int(max_results)
            if 1 <= max_results <= 200:
                return max_results
            else:
                print("Please enter a number between 1 and 200.")
        except ValueError:
            print("Please enter a valid number.")

def display_menu():
    """Display the main menu"""
    print("\n" + "=" * 40)
    print("📋 MAIN MENU")
    print("=" * 40)
    print("1. 🔍 Search for jobs")
    print("2. ⚙️  Update preferences")
    print("3. 📊 View search history")
    print("4. 💾 View saved jobs")
    print("5. 📁 Export saved jobs")
    print("6. 🚪 Exit")
    print("=" * 40)

def update_preferences(agent):
    """Update user preferences"""
    print("\n⚙️ UPDATE PREFERENCES")
    print("=" * 30)
    
    print("1. Update keywords")
    print("2. Update locations")
    print("3. Update salary range")
    print("4. Update skills")
    print("5. Back to main menu")
    
    choice = get_user_input("Choice (1-5)", "5")
    
    if choice == "1":
        keywords = get_keywords()
        agent.update_preferences({"keywords": keywords})
    elif choice == "2":
        locations_input = input("Enter locations (comma-separated): ").strip()
        if locations_input:
            locations = [l.strip() for l in locations_input.split(",")]
            agent.update_preferences({"locations": locations})
    elif choice == "3":
        try:
            min_salary = int(input("Minimum salary: ").strip())
            max_salary = int(input("Maximum salary: ").strip())
            agent.update_preferences({"salary_range": {"min": min_salary, "max": max_salary}})
        except ValueError:
            print("Please enter valid salary numbers.")
    elif choice == "4":
        skills_input = input("Enter skills (comma-separated): ").strip()
        if skills_input:
            skills = [s.strip() for s in skills_input.split(",")]
            agent.update_preferences({"skills": skills})

def view_search_history(agent):
    """View search history"""
    history = agent.get_search_history()
    
    if not history:
        print("\n📊 No search history found.")
        return
    
    print("\n📊 SEARCH HISTORY")
    print("=" * 50)
    
    for i, record in enumerate(reversed(history[-10:]), 1):  # Show last 10 searches
        print(f"\n{i}. Search #{len(history) - i + 1}")
        print(f"   Date: {record['timestamp'][:19]}")
        print(f"   Keywords: {', '.join(record['keywords'])}")
        print(f"   Location: {record['location']}")
        print(f"   Results: {record['results_count']}")
        print(f"   Sources: {', '.join(record.get('sources_used', []))}")

def view_saved_jobs(agent):
    """View saved jobs"""
    saved_jobs = agent.get_saved_jobs()
    
    if not saved_jobs:
        print("\n💾 No saved jobs found.")
        return
    
    print(f"\n💾 SAVED JOBS ({len(saved_jobs)})")
    print("=" * 50)
    
    for i, job in enumerate(saved_jobs, 1):
        print(f"\n{i}. {job.title}")
        print(f"   🏢 {job.company}")
        print(f"   📍 {job.location}")
        if job.salary:
            print(f"   💰 {job.salary}")
        print(f"   📅 Posted: {job.posted_date}")
        print(f"   📊 Source: {job.source}")
        print(f"   🔗 Apply: {job.application_url}")
        print("-" * 40)

def export_saved_jobs(agent):
    """Export saved jobs"""
    saved_jobs = agent.get_saved_jobs()
    
    if not saved_jobs:
        print("\n💾 No saved jobs to export.")
        return
    
    print("\n📁 EXPORT SAVED JOBS")
    print("=" * 30)
    
    print("1. Export as JSON")
    print("2. Export as CSV")
    
    choice = get_user_input("Choice (1-2)", "1")
    
    if choice == "1":
        agent.export_jobs(saved_jobs, "saved_jobs.json")
    elif choice == "2":
        agent.export_jobs_csv(saved_jobs, "saved_jobs.csv")

def main():
    """Main interactive function"""
    print_banner()
    
    # Initialize the agent
    try:
        agent = AdvancedJobSearchAgent()
        print("✅ Job search agent initialized successfully!")
    except Exception as e:
        print(f"❌ Error initializing agent: {e}")
        return
    
    while True:
        display_menu()
        choice = get_user_input("Enter your choice (1-6)", "1")
        
        if choice == "1":
            # Search for jobs
            print("\n🔍 JOB SEARCH")
            print("=" * 20)
            
            keywords = get_keywords()
            location = get_location()
            experience_level = get_experience_level()
            job_type = get_job_type()
            sources = get_sources()
            max_results = get_max_results()
            
            print(f"\n🚀 Starting job search...")
            print(f"Keywords: {', '.join(keywords)}")
            print(f"Location: {location}")
            print(f"Experience: {experience_level}")
            print(f"Type: {job_type}")
            print(f"Sources: {', '.join(sources)}")
            print(f"Max results: {max_results}")
            
            try:
                jobs = agent.search_jobs(
                    keywords=keywords,
                    location=location,
                    experience_level=experience_level,
                    job_type=job_type,
                    max_results=max_results,
                    sources=sources
                )
                
                if not jobs:
                    print("\n❌ No jobs found matching your criteria.")
                    continue
                
                # Display results
                agent.display_jobs(jobs, max_display=15)
                
                # Ask if user wants to save any jobs
                save_choice = input("\n💾 Would you like to save any jobs? (y/n): ").strip().lower()
                if save_choice in ['y', 'yes']:
                    while True:
                        try:
                            job_num = input(f"Enter job number to save (1-{min(15, len(jobs))}) or 'done': ").strip()
                            if job_num.lower() == 'done':
                                break
                            job_index = int(job_num) - 1
                            if 0 <= job_index < len(jobs):
                                agent.save_job(jobs[job_index])
                            else:
                                print("Invalid job number.")
                        except ValueError:
                            print("Please enter a valid number or 'done'.")
                
                # Ask if user wants to export results
                export_choice = input("\n📁 Would you like to export the results? (y/n): ").strip().lower()
                if export_choice in ['y', 'yes']:
                    format_choice = input("Export format (json/csv): ").strip().lower()
                    if format_choice == "csv":
                        agent.export_jobs_csv(jobs)
                    else:
                        agent.export_jobs(jobs)
                
                # Show statistics
                stats_choice = input("\n📊 Would you like to see search statistics? (y/n): ").strip().lower()
                if stats_choice in ['y', 'yes']:
                    stats = agent.get_job_statistics(jobs)
                    agent.display_statistics(stats)
                
            except Exception as e:
                print(f"\n❌ Error during job search: {e}")
        
        elif choice == "2":
            update_preferences(agent)
        
        elif choice == "3":
            view_search_history(agent)
        
        elif choice == "4":
            view_saved_jobs(agent)
        
        elif choice == "5":
            export_saved_jobs(agent)
        
        elif choice == "6":
            print("\n👋 Thank you for using the Job Search Agent!")
            print("Good luck with your job search! 🚀")
            break
        
        else:
            print("Invalid choice. Please try again.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye! Thanks for using the Job Search Agent!")
    except Exception as e:
        print(f"\n❌ An unexpected error occurred: {e}")
        print("Please check your configuration and try again.")