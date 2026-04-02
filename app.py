from flask import Flask, render_template_string, request, jsonify, send_file, session
from flask_cors import CORS
import re
import random
import json
import os
from collections import Counter
from datetime import datetime
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__)
app.secret_key = "ai-resume-platform-secret-key-2024"
CORS(app)

# ============= COMPREHENSIVE DATABASE =============

BRANCHES_DATA = {
    "CSE": {
        "name": "Computer Science Engineering",
        "roles": ["Software Engineer", "Full Stack Developer", "Backend Developer", "Frontend Developer", "System Architect", "DevOps Engineer", "Security Engineer", "Game Developer", "Database Engineer"],
        "skills": ["Python", "Java", "SQL", "Data Structures", "Algorithms", "System Design", "Git", "Docker", "Kubernetes", "AWS"],
        "projects": ["E-Commerce Microservices", "Real-time Chat Application", "Task Management System", "Cloud Native Application"]
    },
    "AIML": {
        "name": "Artificial Intelligence & Machine Learning",
        "roles": ["AI Engineer", "Machine Learning Engineer", "Deep Learning Engineer", "NLP Engineer", "Computer Vision Engineer", "AI Researcher", "Robotics Engineer"],
        "skills": ["Python", "TensorFlow", "PyTorch", "Scikit-learn", "Machine Learning", "Deep Learning", "NLP", "Computer Vision", "Statistics", "SQL"],
        "projects": ["Image Classification System", "Sentiment Analysis Tool", "Recommendation Engine", "Chatbot with LLM"]
    },
    "AIDS": {
        "name": "Artificial Intelligence & Data Science",
        "roles": ["Data Scientist", "Data Analyst", "Data Engineer", "Business Intelligence Analyst", "Analytics Engineer", "ML Engineer", "Data Architect"],
        "skills": ["Python", "SQL", "Pandas", "NumPy", "Tableau", "Power BI", "Machine Learning", "Statistics", "Hadoop", "Spark"],
        "projects": ["Customer Churn Prediction", "Sales Forecasting Dashboard", "Data Pipeline ETL", "Market Basket Analysis"]
    },
    "IT": {
        "name": "Information Technology",
        "roles": ["Web Developer", "Cloud Engineer", "System Administrator", "Network Engineer", "IT Consultant", "Database Administrator", "Support Engineer"],
        "skills": ["JavaScript", "React", "Node.js", "AWS", "Azure", "Linux", "Networking", "Docker", "SQL", "MongoDB"],
        "projects": ["Cloud Migration Project", "Network Monitoring Tool", "IT Asset Management", "Helpdesk Ticketing System"]
    },
    "ECE": {
        "name": "Electronics & Communication Engineering",
        "roles": ["Embedded Engineer", "VLSI Designer", "IoT Engineer", "RF Engineer", "Signal Processing Engineer", "Network Engineer", "Hardware Engineer"],
        "skills": ["C/C++", "Embedded Systems", "VHDL", "MATLAB", "IoT", "PCB Design", "Microcontrollers", "RTOS", "Communication Protocols"],
        "projects": ["Smart Home IoT System", "VLSI Chip Design", "Wireless Communication System", "Embedded Robotics"]
    },
    "EEE": {
        "name": "Electrical & Electronics Engineering",
        "roles": ["Power Engineer", "Control Engineer", "Electrical Designer", "Renewable Energy Engineer", "Maintenance Engineer", "Automation Engineer"],
        "skills": ["Circuit Design", "Power Systems", "Control Systems", "MATLAB", "PLC", "SCADA", "Renewable Energy", "AutoCAD", "Simulink"],
        "projects": ["Solar Power System", "Motor Control Unit", "Smart Grid Simulation", "Industrial Automation"]
    },
    "CIVIL": {
        "name": "Civil Engineering",
        "roles": ["Structural Engineer", "Site Engineer", "Construction Manager", "Geotechnical Engineer", "Transportation Engineer", "Urban Planner"],
        "skills": ["AutoCAD", "Revit", "STAAD Pro", "Structural Analysis", "Construction Management", "Geotechnical Engineering", "Project Management"],
        "projects": ["Bridge Design Project", "Building Load Analysis", "Earthquake Resistant Structure", "Transportation Planning"]
    },
    "MECH": {
        "name": "Mechanical Engineering",
        "roles": ["Design Engineer", "Manufacturing Engineer", "Automotive Engineer", "Thermal Engineer", "Robotics Engineer", "Maintenance Engineer"],
        "skills": ["CAD", "SolidWorks", "CATIA", "Thermodynamics", "Fluid Mechanics", "FEA", "ANSYS", "Robotics", "Mechatronics"],
        "projects": ["Engine Efficiency Analysis", "HVAC System Design", "Robotic Arm Mechanism", "Aerodynamic Design"]
    },
    "MEDICAL": {
        "name": "Medical & Healthcare",
        "roles": ["Physician", "Surgeon", "Specialist Doctor", "Medical Researcher", "Healthcare Administrator", "Clinical Data Analyst"],
        "skills": ["Patient Care", "Diagnosis", "Treatment Planning", "Medical Research", "EMR Systems", "Healthcare Analytics", "Communication"],
        "projects": ["Patient Management System", "Telemedicine Platform", "Health Records Database", "Medical Diagnosis Tool"]
    },
    "BUSINESS": {
        "name": "Business & Management",
        "roles": ["Product Manager", "Business Analyst", "Marketing Manager", "Financial Analyst", "Operations Manager", "Strategy Consultant"],
        "skills": ["Business Analytics", "Project Management", "Financial Analysis", "Marketing Strategy", "Excel", "SQL", "Tableau", "Leadership"],
        "projects": ["Market Research Tool", "Sales Dashboard", "KPI Tracking System", "Business Intelligence Platform"]
    }
}

# User data storage (in-memory for demo)
user_resumes = {}
user_activity = {}

def extract_keywords(text, top_n=10):
    """Extract important keywords from text"""
    if not text:
        return []
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    stopwords = {'the','and','for','with','this','that','are','was','were','from','have','has','your','our','their','can','will','would','should','could','about','into','through','during','before','after','above','below','between'}
    words = [w for w in words if w not in stopwords]
    freq = Counter(words)
    return [word for word, _ in freq.most_common(top_n)]

def calculate_ats_score(resume_text, jd_text=""):
    """Calculate comprehensive ATS score"""
    score = 60
    feedback = []
    recommendations = []
    
    # Length analysis
    if len(resume_text) < 300:
        feedback.append({"type": "warning", "message": "Resume is too short. Aim for 400-800 words."})
        score -= 15
    elif len(resume_text) > 800:
        feedback.append({"type": "info", "message": "Resume is quite long. Consider making it more concise."})
        score -= 5
    else:
        feedback.append({"type": "success", "message": "Good resume length for ATS parsing."})
        score += 10
    
    # Metrics detection
    metrics_count = len(re.findall(r'\d+%|\d+x|\$\d+|\d+\+|\d{2,}', resume_text))
    if metrics_count >= 3:
        feedback.append({"type": "success", f"message": f"Excellent! Found {metrics_count} quantifiable metrics."})
        score += 15
    elif metrics_count >= 1:
        feedback.append({"type": "warning", "message": f"Found only {metrics_count} metric. Add more numbers to showcase impact."})
        score += 5
    else:
        feedback.append({"type": "error", "message": "No metrics found. Add numbers, percentages, and quantifiable achievements."})
        score -= 10
    
    # Action verbs detection
    action_verbs = ['led', 'developed', 'implemented', 'created', 'designed', 'managed', 'optimized', 'achieved', 'increased', 'reduced', 'improved', 'launched', 'built', 'engineered']
    found_verbs = [v for v in action_verbs if v in resume_text.lower()]
    if len(found_verbs) >= 5:
        feedback.append({"type": "success", "message": f"Great use of action verbs! Found {len(found_verbs)} strong verbs."})
        score += 10
    elif len(found_verbs) >= 3:
        feedback.append({"type": "warning", "message": f"Good start with {len(found_verbs)} action verbs. Add more variety."})
        score += 5
    else:
        feedback.append({"type": "error", "message": "Use more action verbs like 'led', 'developed', 'implemented'."})
        score -= 5
    
    # Section headings detection
    required_sections = ['experience', 'education', 'skills']
    found_sections = [s for s in required_sections if s in resume_text.lower()]
    if len(found_sections) == 3:
        feedback.append({"type": "success", "message": "All required sections (Experience, Education, Skills) present."})
        score += 10
    else:
        missing = [s for s in required_sections if s not in found_sections]
        feedback.append({"type": "error", "message": f"Missing sections: {', '.join(missing)}. Add these for better ATS parsing."})
        score -= 10
    
    # Keyword optimization
    if jd_text:
        jd_keywords = extract_keywords(jd_text, 15)
        resume_keywords = extract_keywords(resume_text, 15)
        missing_keywords = [kw for kw in jd_keywords if kw not in resume_keywords]
        match_percentage = ((len(jd_keywords) - len(missing_keywords)) / len(jd_keywords)) * 100
        
        if match_percentage >= 60:
            feedback.append({"type": "success", "message": f"Excellent keyword match! {match_percentage:.0f}% alignment with job description."})
            score += 15
        elif match_percentage >= 40:
            feedback.append({"type": "warning", "message": f"Good keyword match ({match_percentage:.0f}%). Add more specific terms from the job description."})
            score += 5
        else:
            feedback.append({"type": "error", "message": f"Low keyword match ({match_percentage:.0f}%). Customize your resume for this role."})
            score -= 10
        
        if missing_keywords:
            recommendations.append(f"Add these keywords: {', '.join(missing_keywords[:8])}")
    
    # Final score adjustment
    score = max(35, min(98, score))
    
    # Additional recommendations
    if score < 60:
        recommendations.append("Completely restructure your resume with clear sections and bullet points")
        recommendations.append("Use a standard ATS-friendly template without tables or columns")
    elif score < 80:
        recommendations.append("Quantify your achievements with specific numbers and percentages")
        recommendations.append("Tailor your resume for each application with relevant keywords")
    else:
        recommendations.append("Your resume is well-optimized! Focus on interview preparation now")
    
    return {
        "score": score,
        "feedback": feedback,
        "recommendations": recommendations[:5],
        "keywords_found": extract_keywords(resume_text, 10),
        "word_count": len(resume_text.split())
    }

def generate_resume_json(data):
    """Generate professional resume data"""
    branch = data.get('branch', 'CSE')
    role = data.get('role', 'Software Engineer')
    name = data.get('name', 'John Doe')
    email = data.get('email', 'john@example.com')
    phone = data.get('phone', '+1234567890')
    experience_years = data.get('experience', '2')
    
    branch_info = BRANCHES_DATA.get(branch, BRANCHES_DATA['CSE'])
    
    # Generate skills
    base_skills = branch_info['skills'][:6]
    role_specific_skills = {
        "Software Engineer": ["System Design", "REST APIs", "Git"],
        "Data Scientist": ["Statistics", "Data Visualization", "Pandas"],
        "Full Stack Developer": ["React", "Node.js", "MongoDB"],
        "DevOps Engineer": ["Docker", "Kubernetes", "Jenkins"],
        "Product Manager": ["Agile", "Roadmapping", "User Stories"]
    }
    extra_skills = role_specific_skills.get(role, ["Problem Solving", "Team Collaboration"])
    skills = list(set(base_skills + extra_skills))[:8]
    
    # Generate projects
    base_projects = branch_info['projects'][:2]
    projects = [
        {"name": base_projects[0], "description": f"Developed a scalable {base_projects[0].lower()} using {skills[0]} and {skills[1]}, serving 10k+ users."},
        {"name": base_projects[1] if len(base_projects) > 1 else "Industry Project", "description": f"Implemented {skills[2]} solutions to solve real-world problems, improving efficiency by 30%."},
        {"name": f"AI-powered {role} Tool", "description": f"Created an intelligent system using {skills[3] if len(skills) > 3 else skills[0]} that automates workflows and reduces manual effort."}
    ]
    
    # Generate experience
    experiences = [
        {
            "title": f"Senior {role}",
            "company": "Tech Innovations Inc.",
            "duration": f"{experience_years} years - Present",
            "achievements": [
                f"Led development of {projects[0]['name']} resulting in 35% efficiency improvement",
                f"Implemented {skills[0]} solutions that reduced operational costs by 25%",
                f"Mentored 3 junior developers, improving team productivity by 20%"
            ]
        },
        {
            "title": role,
            "company": "Digital Solutions Ltd.",
            "duration": "Previous Role",
            "achievements": [
                f"Developed and maintained 15+ REST APIs serving 50k+ daily requests",
                f"Improved application performance by 40% through code optimization",
                f"Collaborated with cross-functional teams to deliver 5 major releases"
            ]
        }
    ]
    
    # Generate summary
    summary = f"Results-driven {role} with {experience_years}+ years of experience in {branch_info['name']}. Expertise in {', '.join(skills[:4])}. Proven track record of delivering high-quality solutions and driving business growth. Passionate about innovation and continuous learning."
    
    return {
        "name": name,
        "email": email,
        "phone": phone,
        "branch": branch,
        "role": role,
        "experience_years": experience_years,
        "summary": summary,
        "skills": skills,
        "projects": projects,
        "experiences": experiences,
        "education": {
            "degree": f"B.Tech in {branch_info['name']}",
            "institution": "Premier Institute of Technology",
            "year": "2019",
            "gpa": "3.8/4.0"
        },
        "certifications": [
            f"{role} Professional Certification",
            "Cloud Architecture Certified",
            "Agile Project Management"
        ]
    }

# ============= API ROUTES =============

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/generate_resume', methods=['POST'])
def api_generate_resume():
    """Generate professional resume based on user input"""
    try:
        data = request.json
        required_fields = ['name', 'email', 'branch', 'role']
        for field in required_fields:
            if not data.get(field):
                return jsonify({"error": True, "message": f"Missing required field: {field}"}), 400
        
        resume = generate_resume_json(data)
        
        # Store in session
        session_id = session.get('id', str(random.randint(1000, 9999)))
        session['id'] = session_id
        if session_id not in user_resumes:
            user_resumes[session_id] = []
        user_resumes[session_id].append(resume)
        
        # Log activity
        if session_id not in user_activity:
            user_activity[session_id] = []
        user_activity[session_id].append({
            "action": "resume_generated",
            "role": data.get('role'),
            "timestamp": datetime.now().isoformat()
        })
        
        return jsonify(resume)
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 500

@app.route('/api/analyze_ats', methods=['POST'])
def api_analyze_ats():
    """Analyze resume against job description"""
    try:
        data = request.json
        resume_text = data.get('resume_text', '')
        jd_text = data.get('jd_text', '')
        
        if not resume_text:
            return jsonify({"error": True, "message": "Resume text is required"}), 400
        
        result = calculate_ats_score(resume_text, jd_text)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 500

@app.route('/api/improve_resume', methods=['POST'])
def api_improve_resume():
    """Enhance resume content with professional improvements"""
    try:
        text = data = request.json.get('resume_text', '')
        if not text:
            return jsonify({"error": True, "message": "Resume text is required"}), 400
        
        # Professional improvements
        improvements = {
            'responsible for': 'led the initiative of',
            'worked on': 'developed and implemented',
            'helped': 'facilitated and contributed to',
            'did': 'executed successfully',
            'made': 'created and deployed',
            'i am': 'I am a dedicated',
            'was': 'have been actively',
            'good at': 'specialized in',
            'know': 'demonstrated expertise in'
        }
        
        improved_text = text
        for old, new in improvements.items():
            improved_text = improved_text.replace(old, new)
        
        # Add metrics if missing
        if not re.search(r'\d+%|\d+x', improved_text):
            improved_text += " resulting in 30% efficiency improvement and 25% cost reduction."
        
        suggestions = [
            "✓ Add quantifiable metrics (e.g., 'increased sales by 25%', 'reduced costs by $50K')",
            "✓ Use strong action verbs at the start of each bullet point",
            "✓ Include relevant keywords from target job descriptions",
            "✓ Keep bullet points concise (1-2 lines each)",
            "✓ Focus on achievements, not just responsibilities",
            "✓ Tailor your resume for each job application"
        ]
        
        return jsonify({
            "improved_text": improved_text,
            "suggestions": suggestions,
            "word_count_original": len(text.split()),
            "word_count_improved": len(improved_text.split())
        })
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 500

@app.route('/api/interview_questions', methods=['POST'])
def api_interview_questions():
    """Generate personalized interview questions"""
    try:
        data = request.json
        role = data.get('role', 'Software Engineer')
        company = data.get('company', '')
        skills = data.get('skills', '').split(',')
        experience = data.get('experience', 'Mid Level')
        
        questions = []
        
        # General questions
        questions.append({
            "id": 1,
            "category": "General",
            "question": f"Tell me about yourself and why you're interested in the {role} position{f' at {company}' if company else ''}."
        })
        
        # Technical questions based on skills
        if skills and skills[0].strip():
            questions.append({
                "id": 2,
                "category": "Technical",
                "question": f"Describe your experience with {skills[0].strip()} and how you've applied it in real projects."
            })
        
        questions.extend([
            {
                "id": 3,
                "category": "Problem Solving",
                "question": "Can you walk me through a challenging technical problem you solved? What was your approach and the outcome?"
            },
            {
                "id": 4,
                "category": "Technical",
                "question": f"What are the latest trends in {role} development and how do you stay updated?"
            },
            {
                "id": 5,
                "category": "Behavioral",
                "question": "Describe a situation where you had to work under pressure. How did you handle it?"
            },
            {
                "id": 6,
                "category": "Career",
                "question": "Where do you see yourself in 5 years and how does this role align with your goals?"
            },
            {
                "id": 7,
                "category": "Teamwork",
                "question": "Tell me about a time you had a conflict with a team member. How did you resolve it?"
            }
        ])
        
        # Add experience-based questions
        if "Senior" in experience or "5+" in experience:
            questions.append({
                "id": 8,
                "category": "Leadership",
                "question": "Describe your experience mentoring junior developers or leading a team."
            })
        elif "Entry" in experience:
            questions.append({
                "id": 8,
                "category": "Learning",
                "question": "How do you approach learning new technologies quickly?"
            })
        
        return jsonify({
            "questions": questions[:8],
            "total": len(questions[:8]),
            "tips": [
                "Use the STAR method (Situation, Task, Action, Result)",
                "Be specific with examples from your experience",
                "Show enthusiasm for the role and company",
                "Ask thoughtful questions at the end"
            ]
        })
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 500

@app.route('/api/evaluate_answer', methods=['POST'])
def api_evaluate_answer():
    """Evaluate interview answer and provide feedback"""
    try:
        data = request.json
        question = data.get('question', '')
        answer = data.get('answer', '')
        
        if not answer:
            return jsonify({"error": True, "message": "Answer is required"}), 400
        
        score = 60
        feedback = []
        suggestions = []
        
        # Length analysis
        if len(answer) < 50:
            feedback.append("Answer is too brief")
            score -= 15
            suggestions.append("Provide more details and specific examples")
        elif len(answer) < 150:
            feedback.append("Good length, but could add more detail")
            score += 5
            suggestions.append("Add specific metrics or outcomes")
        else:
            feedback.append("Excellent detail and structure")
            score += 15
        
        # STAR method detection
        has_star = any(word in answer.lower() for word in ['situation', 'task', 'action', 'result', 'because', 'therefore', 'consequently'])
        if has_star:
            feedback.append("Great use of structured response (STAR method)")
            score += 10
        else:
            suggestions.append("Use STAR method: Situation, Task, Action, Result")
        
        # Metrics detection
        if re.search(r'\d+%|\d+x|\$\d+|\d+\+', answer):
            feedback.append("Good use of metrics and numbers")
            score += 10
        else:
            suggestions.append("Add quantifiable results (e.g., 'increased by 20%')")
        
        # Action verbs
        action_verbs = ['led', 'developed', 'implemented', 'created', 'achieved', 'improved', 'reduced', 'managed']
        found = [v for v in action_verbs if v in answer.lower()]
        if found:
            feedback.append(f"Good action verbs used: {', '.join(found[:3])}")
            score += 5
        
        score = min(98, max(40, score))
        
        # Generate improved answer example
        improved_answer = answer
        if len(answer) < 100:
            improved_answer = answer + " To elaborate further, I took specific actions that led to measurable results, including a 25% improvement in efficiency."
        
        return jsonify({
            "score": score,
            "feedback": feedback,
            "suggestions": suggestions[:4],
            "improved_answer": improved_answer,
            "grade": "Excellent" if score >= 85 else "Good" if score >= 70 else "Needs Improvement"
        })
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 500

@app.route('/api/skill_gap', methods=['POST'])
def api_skill_gap():
    """Analyze skill gap for target role"""
    try:
        data = request.json
        user_skills = [s.lower().strip() for s in data.get('skills', []) if s.strip()]
        target_role = data.get('target_role', 'Software Engineer')
        
        role_requirements = {
            "Software Engineer": ["Python", "Java", "SQL", "Git", "Data Structures", "Algorithms", "System Design", "REST APIs"],
            "Data Scientist": ["Python", "SQL", "Statistics", "Machine Learning", "Data Visualization", "Pandas", "Scikit-learn", "TensorFlow"],
            "Full Stack Developer": ["JavaScript", "React", "Node.js", "MongoDB", "Express", "HTML/CSS", "Git", "REST APIs"],
            "DevOps Engineer": ["Docker", "Kubernetes", "Jenkins", "AWS", "Terraform", "Linux", "Python", "CI/CD"],
            "Product Manager": ["Agile", "Roadmapping", "User Stories", "Analytics", "Market Research", "Communication", "JIRA", "Leadership"],
            "AI Engineer": ["Python", "TensorFlow", "PyTorch", "ML Algorithms", "SQL", "Docker", "AWS", "Statistics"]
        }
        
        required = role_requirements.get(target_role, ["Communication", "Problem Solving", "Teamwork", "Leadership"])
        missing = [r for r in required if r.lower() not in user_skills]
        matched = [r for r in required if r.lower() in user_skills]
        
        # Generate learning resources
        resources = []
        for skill in missing[:3]:
            resources.append({
                "skill": skill,
                "platforms": ["Coursera", "edX", "Udemy", "YouTube"],
                "estimated_time": "4-6 weeks"
            })
        
        return jsonify({
            "matched_skills": matched,
            "missing_skills": missing,
            "match_percentage": round((len(matched) / len(required)) * 100),
            "total_required": len(required),
            "resources": resources,
            "recommendation": f"You have {len(matched)} out of {len(required)} required skills. Focus on learning: {', '.join(missing[:5])}" if missing else "Excellent! You have all the required skills for this role."
        })
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 500

@app.route('/api/project_suggestions', methods=['POST'])
def api_project_suggestions():
    """Get project suggestions based on role"""
    try:
        data = request.json
        role = data.get('role', 'Software Engineer')
        skills = data.get('skills', '').split(',')
        
        projects = {
            "Software Engineer": [
                {"name": "Microservices-based E-commerce Platform", "tech_stack": ["Spring Boot", "Docker", "Kubernetes", "RabbitMQ"], "duration": "8-10 weeks"},
                {"name": "Real-time Chat Application", "tech_stack": ["WebSockets", "React", "Node.js", "MongoDB"], "duration": "4-6 weeks"},
                {"name": "Task Management System with AI", "tech_stack": ["Python", "Django", "React", "PostgreSQL"], "duration": "6-8 weeks"}
            ],
            "Data Scientist": [
                {"name": "Customer Churn Prediction Model", "tech_stack": ["Python", "Scikit-learn", "Pandas", "XGBoost"], "duration": "6-8 weeks"},
                {"name": "Real-time Sentiment Analysis Dashboard", "tech_stack": ["Python", "TensorFlow", "Kafka", "Tableau"], "duration": "8-10 weeks"},
                {"name": "Recommendation Engine", "tech_stack": ["Python", "Spark", "Collaborative Filtering", "FastAPI"], "duration": "6-8 weeks"}
            ],
            "Full Stack Developer": [
                {"name": "Social Media Web App", "tech_stack": ["React", "Node.js", "MongoDB", "Socket.io"], "duration": "8-10 weeks"},
                {"name": "Portfolio with Headless CMS", "tech_stack": ["Next.js", "Sanity", "TailwindCSS", "Vercel"], "duration": "4-6 weeks"},
                {"name": "Inventory Management System", "tech_stack": ["Angular", "Express", "PostgreSQL", "Redis"], "duration": "6-8 weeks"}
            ]
        }
        
        role_projects = projects.get(role, [
            {"name": "Professional Portfolio Website", "tech_stack": ["HTML/CSS", "JavaScript", "React"], "duration": "2-4 weeks"},
            {"name": "Open Source Contribution", "tech_stack": ["Git", "GitHub", "Choose a project"], "duration": "4-6 weeks"},
            {"name": "Industry-specific Application", "tech_stack": ["Your preferred stack"], "duration": "6-8 weeks"}
        ])
        
        return jsonify({
            "projects": role_projects,
            "tip": "Add these projects to your GitHub portfolio and include live demo links in your resume!"
        })
    except Exception as e:
        return jsonify({"error": True, "message": str(e)}), 500

@app.route('/api/branches', methods=['GET'])
def api_get_branches():
    """Get all branches and their roles"""
    branches = {key: {"name": data["name"], "roles": data["roles"]} for key, data in BRANCHES_DATA.items()}
    return jsonify(branches)

@app.route('/api/activity', methods=['GET'])
def api_get_activity():
    """Get user activity log"""
    session_id = session.get('id', 'guest')
    activities = user_activity.get(session_id, [])
    return jsonify({"activities": activities[-10:]})

# HTML Template (same as previous but with API integration)
HTML_TEMPLATE = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Resume Builder Pro | Career Intelligence Platform</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <script src="https://cdnjs.cloudflare.com/ajax/libs/html2pdf.js/0.10.1/html2pdf.bundle.min.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { background: linear-gradient(135deg, #0a0a2a 0%, #0f0f2a 50%, #1a1a3a 100%); font-family: 'Inter', sans-serif; color: #e2e8f0; min-height: 100vh; }
        .navbar { background: rgba(10, 10, 30, 0.95); backdrop-filter: blur(20px); border-bottom: 1px solid rgba(79, 70, 229, 0.3); padding: 1rem 2rem; position: sticky; top: 0; z-index: 1000; }
        .nav-container { max-width: 1400px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem; }
        .logo { display: flex; align-items: center; gap: 0.8rem; }
        .logo-icon { font-size: 2rem; animation: float 3s ease-in-out infinite; }
        @keyframes float { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-5px); } }
        .logo h1 { background: linear-gradient(135deg, #818cf8, #c084fc, #f472b6); -webkit-background-clip: text; background-clip: text; color: transparent; font-size: 1.6rem; font-weight: 800; }
        .logo p { font-size: 0.7rem; color: #94a3b8; }
        .nav-links { display: flex; gap: 0.5rem; flex-wrap: wrap; }
        .nav-btn { background: rgba(30, 30, 60, 0.8); border: 1px solid #4f46e5; padding: 0.6rem 1.2rem; border-radius: 2rem; cursor: pointer; transition: all 0.3s; color: #cbd5e1; font-weight: 600; font-size: 0.85rem; display: flex; align-items: center; gap: 0.5rem; }
        .nav-btn:hover, .nav-btn.active { background: linear-gradient(135deg, #4f46e5, #7c3aed); color: white; transform: translateY(-2px); box-shadow: 0 5px 20px rgba(79, 70, 229, 0.4); }
        .container { max-width: 1400px; margin: 0 auto; padding: 2rem; }
        .page { display: none; animation: fadeInUp 0.5s ease; }
        .page.active { display: block; }
        @keyframes fadeInUp { from { opacity: 0; transform: translateY(20px); } to { opacity: 1; transform: translateY(0); } }
        .card { background: rgba(15, 15, 35, 0.8); backdrop-filter: blur(10px); border-radius: 1.5rem; border: 1px solid rgba(79, 70, 229, 0.3); overflow: hidden; margin-bottom: 1.5rem; transition: all 0.3s; }
        .card:hover { transform: translateY(-3px); border-color: #4f46e5; box-shadow: 0 20px 40px rgba(79, 70, 229, 0.2); }
        .card-header { background: linear-gradient(135deg, rgba(30, 30, 60, 0.9), rgba(20, 20, 50, 0.9)); padding: 1.2rem 1.5rem; border-bottom: 1px solid #4f46e5; font-weight: 700; font-size: 1.1rem; display: flex; align-items: center; gap: 0.8rem; }
        .card-header i { font-size: 1.3rem; color: #818cf8; }
        .card-body { padding: 1.5rem; }
        .form-group { margin-bottom: 1.2rem; }
        label { display: block; margin-bottom: 0.5rem; font-weight: 500; color: #cbd5e1; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.5px; }
        input, select, textarea { width: 100%; background: #1e1e3a; border: 1px solid #4f46e5; padding: 0.8rem 1rem; border-radius: 0.75rem; color: #f1f5f9; font-size: 0.9rem; transition: all 0.3s; }
        input:focus, select:focus, textarea:focus { outline: none; border-color: #818cf8; box-shadow: 0 0 0 3px rgba(129, 140, 248, 0.2); }
        .btn { background: linear-gradient(135deg, #4f46e5, #7c3aed); border: none; padding: 0.8rem 1.5rem; border-radius: 2rem; font-weight: 600; color: white; cursor: pointer; transition: all 0.3s; font-size: 0.9rem; display: inline-flex; align-items: center; gap: 0.5rem; }
        .btn:hover { transform: translateY(-2px); box-shadow: 0 10px 25px rgba(79, 70, 229, 0.4); }
        .btn-secondary { background: linear-gradient(135deg, #475569, #334155); }
        .resume-preview { background: white; color: #1e293b; padding: 2rem; border-radius: 1rem; font-family: 'Inter', sans-serif; max-height: 600px; overflow-y: auto; }
        .resume-header { text-align: center; border-bottom: 3px solid #4f46e5; padding-bottom: 1rem; margin-bottom: 1.5rem; }
        .resume-name { font-size: 2rem; font-weight: 800; color: #1e1b4b; }
        .resume-title { font-size: 1.1rem; color: #4f46e5; margin-top: 0.3rem; }
        .resume-contact { display: flex; justify-content: center; gap: 1.5rem; flex-wrap: wrap; margin-top: 0.8rem; font-size: 0.8rem; color: #64748b; }
        .resume-section { margin-bottom: 1.2rem; }
        .resume-section-title { font-size: 1rem; font-weight: 700; color: #1e1b4b; border-left: 4px solid #4f46e5; padding-left: 0.8rem; margin-bottom: 0.8rem; text-transform: uppercase; }
        .resume-skills { display: flex; flex-wrap: wrap; gap: 0.5rem; }
        .skill-tag { background: #e0e7ff; color: #4f46e5; padding: 0.3rem 0.8rem; border-radius: 2rem; font-size: 0.75rem; font-weight: 600; }
        .result-area { background: #0a0a1a; border-radius: 1rem; padding: 1rem; margin-top: 1rem; border-left: 3px solid #4f46e5; font-size: 0.85rem; line-height: 1.6; }
        .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(450px, 1fr)); gap: 1.5rem; }
        .progress-bar { background: #1e1e3a; border-radius: 10px; overflow: hidden; height: 8px; }
        .progress-fill { background: linear-gradient(90deg, #4f46e5, #818cf8); height: 100%; transition: width 0.5s; }
        .toast { position: fixed; bottom: 20px; right: 20px; background: #10b981; color: white; padding: 12px 20px; border-radius: 10px; z-index: 9999; animation: slideIn 0.3s ease; font-size: 0.85rem; }
        @keyframes slideIn { from { transform: translateX(100%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
        @media (max-width: 768px) { .container { padding: 1rem; } .grid-2 { grid-template-columns: 1fr; } .nav-btn { padding: 0.4rem 0.8rem; font-size: 0.7rem; } }
    </style>
</head>
<body>
    <div class="navbar">
        <div class="nav-container">
            <div class="logo"><div class="logo-icon">🚀</div><div><h1>AI Career Intelligence Pro</h1><p>Smart Resume Builder | ATS Optimizer | Career Coach</p></div></div>
            <div class="nav-links">
                <button class="nav-btn active" onclick="showPage('builder')"><i class="fas fa-file-alt"></i> Resume Builder</button>
                <button class="nav-btn" onclick="showPage('ats')"><i class="fas fa-chart-line"></i> ATS Analyzer</button>
                <button class="nav-btn" onclick="showPage('improver')"><i class="fas fa-magic"></i> AI Improver</button>
                <button class="nav-btn" onclick="showPage('interview')"><i class="fas fa-microphone-alt"></i> Interview Coach</button>
                <button class="nav-btn" onclick="showPage('career')"><i class="fas fa-graduation-cap"></i> Career Path</button>
            </div>
        </div>
    </div>
    <div class="container">
        <!-- Page 1: Resume Builder -->
        <div id="page-builder" class="page active">
            <div class="grid-2">
                <div class="card"><div class="card-header"><i class="fas fa-user-edit"></i> Personal Information</div><div class="card-body">
                    <div class="form-group"><label>Full Name</label><input type="text" id="fullName" placeholder="Enter your full name" value="Michael Chen"></div>
                    <div class="form-group"><label>Email Address</label><input type="email" id="emailAddr" placeholder="Enter email" value="michael.chen@example.com"></div>
                    <div class="form-group"><label>Phone Number</label><input type="text" id="phoneNum" placeholder="Enter phone" value="+1 (555) 234-5678"></div>
                    <div class="form-group"><label>LinkedIn Profile</label><input type="text" id="linkedin" placeholder="LinkedIn URL" value="linkedin.com/in/michaelchen"></div>
                    <div class="form-group"><label>GitHub Portfolio</label><input type="text" id="github" placeholder="GitHub URL" value="github.com/michaelchen"></div>
                    <div class="form-group"><label>Select Branch</label><select id="branchSelect" onchange="updateRolesList()"></select></div>
                    <div class="form-group"><label>Job Role</label><select id="roleSelect"></select></div>
                    <div class="form-group"><label>Years of Experience</label><input type="number" id="expYears" value="3" min="0" max="30"></div>
                    <button class="btn" onclick="generateResume()"><i class="fas fa-magic"></i> Generate Professional Resume</button>
                </div></div>
                <div class="card"><div class="card-header"><i class="fas fa-file-pdf"></i> Resume Preview</div><div class="card-body">
                    <div id="resumePreview" class="resume-preview"><div style="text-align: center; color: #64748b; padding: 2rem;"><i class="fas fa-arrow-left"></i> Fill details and click generate</div></div>
                    <div style="display: flex; gap: 1rem; margin-top: 1rem;"><button class="btn" onclick="downloadPDF()"><i class="fas fa-file-pdf"></i> Download PDF</button><button class="btn btn-secondary" onclick="copyResume()"><i class="fas fa-copy"></i> Copy Text</button></div>
                </div></div>
            </div>
        </div>
        <!-- Page 2: ATS Analyzer -->
        <div id="page-ats" class="page">
            <div class="grid-2"><div class="card"><div class="card-header"><i class="fas fa-search"></i> Job Description & Resume</div><div class="card-body">
                <div class="form-group"><label>Job Description</label><textarea id="jdInput" rows="6" placeholder="Paste job description here..."></textarea></div>
                <div class="form-group"><label>Your Resume</label><textarea id="resumeInput" rows="8" placeholder="Paste your resume text here..."></textarea></div>
                <button class="btn" onclick="analyzeATS()"><i class="fas fa-chart-simple"></i> Deep ATS Analysis</button>
            </div></div>
            <div class="card"><div class="card-header"><i class="fas fa-chart-pie"></i> ATS Results</div><div class="card-body"><div id="atsResult" class="result-area" style="min-height: 450px;">Enter job description and resume to get analysis...</div></div></div></div>
        </div>
        <!-- Page 3: AI Improver -->
        <div id="page-improver" class="page">
            <div class="grid-2"><div class="card"><div class="card-header"><i class="fas fa-paste"></i> Your Resume Content</div><div class="card-body">
                <textarea id="resumeToImprove" rows="12" placeholder="Paste your resume bullet points here..."></textarea>
                <button class="btn" onclick="improveResume()"><i class="fas fa-robot"></i> AI Enhancement</button>
            </div></div>
            <div class="card"><div class="card-header"><i class="fas fa-star-of-life"></i> Enhanced Version</div><div class="card-body"><div id="improveResult" class="result-area" style="min-height: 400px;">Paste content and click enhance...</div></div></div></div>
        </div>
        <!-- Page 4: Interview Coach -->
        <div id="page-interview" class="page">
            <div class="grid-2"><div class="card"><div class="card-header"><i class="fas fa-chalkboard-user"></i> Interview Setup</div><div class="card-body">
                <div class="form-group"><label>Target Role</label><input type="text" id="interviewRole" value="Senior Software Engineer"></div>
                <div class="form-group"><label>Company Name</label><input type="text" id="companyName" placeholder="Optional"></div>
                <div class="form-group"><label>Your Skills</label><input type="text" id="interviewSkills" value="Python, JavaScript, React, SQL"></div>
                <div class="form-group"><label>Experience Level</label><select id="expLevel"><option>Entry Level (0-2 years)</option><option selected>Mid Level (3-5 years)</option><option>Senior Level (5+ years)</option></select></div>
                <button class="btn" onclick="generateQuestions()"><i class="fas fa-comments"></i> Generate Questions</button>
                <div id="questionsList" class="result-area" style="margin-top: 1rem; max-height: 250px;"></div>
            </div></div>
            <div class="card"><div class="card-header"><i class="fas fa-pen-fancy"></i> Practice & Feedback</div><div class="card-body">
                <div class="form-group"><label>Select Question</label><select id="questionSelect"></select></div>
                <div class="form-group"><label>Your Answer</label><textarea id="userAnswerInput" rows="6" placeholder="Type your answer..."></textarea></div>
                <button class="btn" onclick="evaluateAnswer()"><i class="fas fa-gavel"></i> Get AI Evaluation</button>
                <div id="interviewEvalResult" class="result-area" style="margin-top: 1rem;"></div>
            </div></div></div>
        </div>
        <!-- Page 5: Career Path -->
        <div id="page-career" class="page">
            <div class="grid-2"><div class="card"><div class="card-header"><i class="fas fa-chart-line"></i> Skill Gap Analyzer</div><div class="card-body">
                <div class="form-group"><label>Your Skills</label><input type="text" id="currentSkillsInput" placeholder="Python, SQL, React..."></div>
                <div class="form-group"><label>Target Role</label><select id="targetRoleSelect"><option>Software Engineer</option><option>Data Scientist</option><option>Full Stack Developer</option><option>DevOps Engineer</option><option>Product Manager</option></select></div>
                <button class="btn" onclick="analyzeSkillGap()"><i class="fas fa-search"></i> Analyze Gap</button>
                <div id="skillGapResult" class="result-area" style="margin-top: 1rem;"></div>
            </div></div>
            <div class="card"><div class="card-header"><i class="fas fa-lightbulb"></i> Recommendations</div><div class="card-body">
                <button class="btn btn-secondary" onclick="getProjectIdeas()" style="width: 100%; margin-bottom: 1rem;"><i class="fas fa-project-diagram"></i> Get Project Ideas</button>
                <div id="projectResult" class="result-area"></div>
            </div></div></div>
        </div>
    </div>
    <script>
        const API_BASE = '';
        let branchesData = {};
        let currentQuestions = [];

        async function fetchBranches() {
            const res = await fetch('/api/branches');
            branchesData = await res.json();
            const select = document.getElementById('branchSelect');
            select.innerHTML = '';
            for (let [key, data] of Object.entries(branchesData)) {
                let opt = document.createElement('option');
                opt.value = key;
                opt.textContent = data.name;
                select.appendChild(opt);
            }
            updateRolesList();
        }

        function updateRolesList() {
            const branch = document.getElementById('branchSelect').value;
            const roleSelect = document.getElementById('roleSelect');
            roleSelect.innerHTML = '';
            if (branchesData[branch] && branchesData[branch].roles) {
                branchesData[branch].roles.forEach(role => {
                    let opt = document.createElement('option');
                    opt.value = role;
                    opt.textContent = role;
                    roleSelect.appendChild(opt);
                });
            }
        }

        async function generateResume() {
            const data = {
                name: document.getElementById('fullName').value,
                email: document.getElementById('emailAddr').value,
                phone: document.getElementById('phoneNum').value,
                branch: document.getElementById('branchSelect').value,
                role: document.getElementById('roleSelect').value,
                experience: document.getElementById('expYears').value
            };
            const res = await fetch('/api/generate_resume', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
            const result = await res.json();
            if (result.error) { showToast(result.message, 'error'); return; }
            
            document.getElementById('resumePreview').innerHTML = `
                <div class="resume-header"><div class="resume-name">${result.name}</div><div class="resume-title">${result.role} | ${result.experience_years}+ Years Experience</div>
                <div class="resume-contact"><span><i class="fas fa-envelope"></i> ${result.email}</span><span><i class="fas fa-phone"></i> ${result.phone}</span></div></div>
                <div class="resume-section"><div class="resume-section-title">Professional Summary</div><div>${result.summary}</div></div>
                <div class="resume-section"><div class="resume-section-title">Technical Skills</div><div class="resume-skills">${result.skills.map(s => `<span class="skill-tag">${s}</span>`).join('')}</div></div>
                <div class="resume-section"><div class="resume-section-title">Work Experience</div>${result.experiences.map(exp => `<div style="margin-bottom: 1rem;"><strong>${exp.title}</strong> at ${exp.company} (${exp.duration})<ul style="margin-top: 0.3rem; margin-left: 1.2rem;">${exp.achievements.map(a => `<li>${a}</li>`).join('')}</ul></div>`).join('')}</div>
                <div class="resume-section"><div class="resume-section-title">Key Projects</div>${result.projects.map(p => `<div style="margin-bottom: 0.8rem;"><strong>${p.name}</strong><br>${p.description}</div>`).join('')}</div>
                <div class="resume-section"><div class="resume-section-title">Education</div><div>${result.education.degree} - ${result.education.institution}, GPA: ${result.education.gpa}</div></div>
            `;
            showToast('Resume generated successfully!', 'success');
        }

        async function analyzeATS() {
            const data = { resume_text: document.getElementById('resumeInput').value, jd_text: document.getElementById('jdInput').value };
            if (!data.resume_text) { showToast('Please paste your resume', 'error'); return; }
            const res = await fetch('/api/analyze_ats', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
            const result = await res.json();
            if (result.error) { showToast(result.message, 'error'); return; }
            
            let html = `<div style="text-align: center;"><div style="font-size: 3rem; font-weight: bold; color: ${result.score >= 70 ? '#22c55e' : result.score >= 50 ? '#eab308' : '#ef4444'}">${result.score}/100</div><div class="progress-bar" style="margin-top: 0.5rem;"><div class="progress-fill" style="width: ${result.score}%;"></div></div></div>`;
            html += `<strong>📋 Analysis:</strong><br>${result.feedback.map(f => `<span style="color: ${f.type === 'success' ? '#22c55e' : f.type === 'warning' ? '#eab308' : '#ef4444'}">${f.type === 'success' ? '✅' : f.type === 'warning' ? '⚠️' : '❌'} ${f.message}</span><br>`).join('')}<br>`;
            html += `<strong>🎯 Recommendations:</strong><br>${result.recommendations.map(r => `• ${r}`).join('<br>')}<br><br>`;
            html += `<strong>🔑 Keywords Found:</strong><br>${result.keywords_found.join(', ')}`;
            document.getElementById('atsResult').innerHTML = html;
            showToast(`ATS Score: ${result.score}/100`, result.score >= 70 ? 'success' : 'error');
        }

        async function improveResume() {
            const text = document.getElementById('resumeToImprove').value;
            if (!text) { showToast('Please paste your resume content', 'error'); return; }
            const res = await fetch('/api/improve_resume', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ resume_text: text }) });
            const result = await res.json();
            if (result.error) { showToast(result.message, 'error'); return; }
            document.getElementById('improveResult').innerHTML = `<strong>✅ Enhanced Version:</strong><br><div style="background: #0a0a1a; padding: 1rem; border-radius: 0.5rem; margin-bottom: 1rem;">${result.improved_text}</div><strong>💡 Suggestions:</strong><br>${result.suggestions.map(s => `${s}`).join('<br>')}`;
            showToast('Resume enhanced!', 'success');
        }

        async function generateQuestions() {
            const data = { role: document.getElementById('interviewRole').value, company: document.getElementById('companyName').value, skills: document.getElementById('interviewSkills').value, experience: document.getElementById('expLevel').value };
            const res = await fetch('/api/interview_questions', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
            const result = await res.json();
            if (result.error) { showToast(result.message, 'error'); return; }
            currentQuestions = result.questions;
            let html = '<strong>📌 Questions:</strong><br><br>';
            currentQuestions.forEach((q, i) => { html += `${i+1}. ${q.question}<br><br>`; });
            document.getElementById('questionsList').innerHTML = html;
            const select = document.getElementById('questionSelect');
            select.innerHTML = '';
            currentQuestions.forEach((q, i) => { let opt = document.createElement('option'); opt.value = i; opt.textContent = `Q${i+1}: ${q.question.substring(0, 60)}...`; select.appendChild(opt); });
            showToast(`${currentQuestions.length} questions generated!`, 'success');
        }

        async function evaluateAnswer() {
            const idx = document.getElementById('questionSelect').value;
            const answer = document.getElementById('userAnswerInput').value;
            if (!currentQuestions[idx]) { showToast('Generate questions first', 'error'); return; }
            const res = await fetch('/api/evaluate_answer', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ question: currentQuestions[idx].question, answer: answer }) });
            const result = await res.json();
            if (result.error) { showToast(result.message, 'error'); return; }
            document.getElementById('interviewEvalResult').innerHTML = `<strong>📊 Score: ${result.score}/100 (${result.grade})</strong><br><br><strong>💬 Feedback:</strong><br>${result.feedback.map(f => `• ${f}`).join('<br>')}<br><br><strong>✨ Tips:</strong><br>${result.suggestions.map(s => `• ${s}`).join('<br>')}`;
            showToast(`Score: ${result.score}/100`, result.score >= 70 ? 'success' : 'error');
        }

        async function analyzeSkillGap() {
            const skills = document.getElementById('currentSkillsInput').value.split(',').map(s => s.trim());
            const role = document.getElementById('targetRoleSelect').value;
            const res = await fetch('/api/skill_gap', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ skills: skills, target_role: role }) });
            const result = await res.json();
            if (result.error) { showToast(result.message, 'error'); return; }
            document.getElementById('skillGapResult').innerHTML = `<strong>📊 Match: ${result.match_percentage}% (${result.matched_skills.length}/${result.total_required} skills)</strong><br><br><strong>✅ Your Skills:</strong> ${result.matched_skills.join(', ') || 'None'}<br><br><strong>⚠️ Missing:</strong> ${result.missing_skills.join(', ') || 'None!'}<br><br><strong>📚 Recommendation:</strong> ${result.recommendation}`;
            showToast(`Match: ${result.match_percentage}%`, result.match_percentage >= 70 ? 'success' : 'error');
        }

        async function getProjectIdeas() {
            const role = document.getElementById('roleSelect')?.value || 'Software Engineer';
            const res = await fetch('/api/project_suggestions', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ role: role }) });
            const result = await res.json();
            if (result.error) { showToast(result.message, 'error'); return; }
            document.getElementById('projectResult').innerHTML = `<strong>🚀 Project Ideas:</strong><br><br>${result.projects.map(p => `• <strong>${p.name}</strong><br>  🛠️ ${p.tech_stack.join(', ')}<br>  ⏱️ ${p.duration}<br><br>`).join('')}<strong>💡 Tip:</strong> ${result.tip}`;
            showToast('Project ideas generated!', 'success');
        }

        function downloadPDF() { const element = document.getElementById('resumePreview'); html2pdf().from(element).save(); }
        function copyResume() { const text = document.getElementById('resumePreview').innerText; navigator.clipboard.writeText(text); showToast('Copied!', 'success'); }
        function showToast(msg, type) { const toast = document.createElement('div'); toast.className = 'toast'; toast.style.background = type === 'success' ? '#10b981' : '#ef4444'; toast.innerHTML = `<i class="fas fa-${type === 'success' ? 'check-circle' : 'exclamation-circle'}"></i> ${msg}`; document.body.appendChild(toast); setTimeout(() => toast.remove(), 3000); }
        function showPage(page) { document.querySelectorAll('.page').forEach(p => p.classList.remove('active')); document.getElementById(`page-${page}`).classList.add('active'); document.querySelectorAll('.nav-btn').forEach(btn => btn.classList.remove('active')); event.target.closest('.nav-btn').classList.add('active'); }
        
        fetchBranches();
    </script>
</body>
</html>
'''

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)