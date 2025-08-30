#!/usr/bin/env python3
"""
Web Application for Resume-Based Job Search Agent
Provides a modern web interface for resume upload, job search, and application tracking
"""

from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from flask_cors import CORS
import os
import json
import logging
from datetime import datetime
from werkzeug.utils import secure_filename
import threading
import time

from resume_based_job_agent import ResumeBasedJobAgent

# Configure Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Enable CORS
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Global agent instance
agent = None
agent_lock = threading.Lock()

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_agent():
    """Get or create the job agent instance"""
    global agent
    with agent_lock:
        if agent is None:
            agent = ResumeBasedJobAgent()
        return agent

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/upload_resume', methods=['POST'])
def upload_resume():
    """Handle resume upload and parsing"""
    try:
        if 'resume' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['resume']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            # Secure filename and save
            filename = secure_filename(file.filename)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{timestamp}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Parse resume
            agent = get_agent()
            profile = agent.parse_resume(filepath)
            
            # Clean up uploaded file
            os.remove(filepath)
            
            return jsonify({
                'success': True,
                'message': 'Resume parsed successfully',
                'profile': {
                    'name': profile.name,
                    'email': profile.email,
                    'skills': profile.skills,
                    'years_experience': profile.years_experience,
                    'target_roles': profile.target_roles
                }
            })
        
        else:
            return jsonify({'error': 'Invalid file type. Please upload PDF, DOCX, or TXT files.'}), 400
    
    except Exception as e:
        logger.error(f"Error uploading resume: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/search_jobs', methods=['POST'])
def search_jobs():
    """Search for relevant jobs"""
    try:
        data = request.get_json()
        max_results = data.get('max_results', 50)
        
        agent = get_agent()
        
        if not agent.resume_profile:
            return jsonify({'error': 'No resume profile loaded. Please upload a resume first.'}), 400
        
        # Search for jobs
        jobs = agent.search_relevant_jobs(max_results=max_results)
        
        # Convert to serializable format
        job_list = []
        for job in jobs:
            job_data = {
                'id': job.job_id,
                'title': job.title,
                'company': job.company,
                'location': job.location,
                'description': job.description[:200] + '...' if len(job.description) > 200 else job.description,
                'salary': job.salary,
                'requirements': job.requirements,
                'skills_required': job.skills_required,
                'experience_level': job.experience_level,
                'job_type': job.job_type,
                'remote_work': job.remote_work,
                'application_url': job.application_url,
                'source': job.source,
                'score': round(job.score, 2) if hasattr(job, 'score') else 0
            }
            job_list.append(job_data)
        
        return jsonify({
            'success': True,
            'jobs': job_list,
            'total_found': len(job_list)
        })
    
    except Exception as e:
        logger.error(f"Error searching jobs: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/auto_apply', methods=['POST'])
def auto_apply():
    """Auto-apply to selected jobs"""
    try:
        data = request.get_json()
        job_ids = data.get('job_ids', [])
        max_applications = data.get('max_applications', 10)
        
        agent = get_agent()
        
        if not agent.auto_applicator:
            return jsonify({'error': 'No auto-applicator available. Please upload a resume first.'}), 400
        
        # Get jobs by IDs
        all_jobs = agent.search_relevant_jobs(max_results=100)
        selected_jobs = [job for job in all_jobs if job.job_id in job_ids]
        
        if not selected_jobs:
            return jsonify({'error': 'No valid jobs found for the provided IDs'}), 400
        
        # Start auto-application in background thread
        def apply_jobs():
            try:
                results = agent.auto_apply_to_relevant_jobs(selected_jobs, max_applications)
                logger.info(f"Auto-application completed: {len(results)} results")
            except Exception as e:
                logger.error(f"Error in auto-application: {e}")
        
        thread = threading.Thread(target=apply_jobs)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'message': f'Auto-application started for {len(selected_jobs)} jobs',
            'jobs_queued': len(selected_jobs)
        })
    
    except Exception as e:
        logger.error(f"Error starting auto-application: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/get_application_history')
def get_application_history():
    """Get application history"""
    try:
        agent = get_agent()
        
        if not agent.auto_applicator:
            return jsonify({'error': 'No auto-applicator available'}), 400
        
        # Load application history
        agent.auto_applicator.load_application_history()
        
        # Get recent applications
        recent_applications = agent.auto_applicator.application_history[-50:]  # Last 50
        
        applications = []
        for app in recent_applications:
            app_data = {
                'id': app.job_id,
                'company': app.company,
                'position': app.position,
                'status': app.status,
                'applied_date': app.applied_date,
                'application_url': app.application_url,
                'error_message': app.error_message
            }
            applications.append(app_data)
        
        return jsonify({
            'success': True,
            'applications': applications,
            'total_applications': len(agent.auto_applicator.application_history)
        })
    
    except Exception as e:
        logger.error(f"Error getting application history: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/get_daily_report')
def get_daily_report():
    """Get daily application report"""
    try:
        agent = get_agent()
        
        if not agent.auto_applicator:
            return jsonify({'error': 'No auto-applicator available'}), 400
        
        daily_report = agent.generate_daily_report()
        
        return jsonify({
            'success': True,
            'report': daily_report
        })
    
    except Exception as e:
        logger.error(f"Error getting daily report: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/get_statistics')
def get_statistics():
    """Get application statistics"""
    try:
        agent = get_agent()
        
        if not agent.auto_applicator:
            return jsonify({'error': 'No auto-applicator available'}), 400
        
        stats = agent.auto_applicator.get_application_statistics()
        
        return jsonify({
            'success': True,
            'statistics': stats
        })
    
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/get_system_status')
def get_system_status():
    """Get system status"""
    try:
        agent = get_agent()
        status = agent.get_system_status()
        
        return jsonify({
            'success': True,
            'status': status
        })
    
    except Exception as e:
        logger.error(f"Error getting system status: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/update_preferences', methods=['POST'])
def update_preferences():
    """Update user preferences"""
    try:
        data = request.get_json()
        
        agent = get_agent()
        agent.update_user_preferences(data)
        
        return jsonify({
            'success': True,
            'message': 'Preferences updated successfully'
        })
    
    except Exception as e:
        logger.error(f"Error updating preferences: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/schedule_tasks', methods=['POST'])
def schedule_tasks():
    """Schedule daily tasks"""
    try:
        data = request.get_json()
        frequency = data.get('frequency', 'daily')
        
        agent = get_agent()
        
        # Update frequency in preferences
        agent.update_user_preferences({'search_frequency': frequency})
        
        # Schedule tasks
        agent.schedule_daily_job_search_and_apply()
        
        return jsonify({
            'success': True,
            'message': f'Daily tasks scheduled with frequency: {frequency}'
        })
    
    except Exception as e:
        logger.error(f"Error scheduling tasks: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download_report')
def download_report():
    """Download daily report as JSON"""
    try:
        agent = get_agent()
        
        if not agent.auto_applicator:
            return jsonify({'error': 'No auto-applicator available'}), 400
        
        daily_report = agent.generate_daily_report()
        
        # Save report to temporary file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"daily_report_{timestamp}.json"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        with open(filepath, 'w') as f:
            json.dump(daily_report, f, indent=2, default=str)
        
        # Send file and clean up
        response = send_file(filepath, as_attachment=True, download_name=filename)
        
        def cleanup():
            time.sleep(1)  # Wait for file to be sent
            try:
                os.remove(filepath)
            except:
                pass
        
        thread = threading.Thread(target=cleanup)
        thread.daemon = True
        thread.start()
        
        return response
    
    except Exception as e:
        logger.error(f"Error downloading report: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'agent_available': agent is not None
    })

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize agent
    agent = ResumeBasedJobAgent()
    
    print("🚀 Starting Resume-Based Job Search Agent Web Application...")
    print("📱 Web UI will be available at: http://localhost:5000")
    print("🔧 API endpoints available at: http://localhost:5000/api/...")
    
    # Run the Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)