from flask import Flask, render_template, request, redirect, url_for
import os
import PyPDF2
import spacy
from collections import Counter

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

nlp = spacy.load("en_core_web_sm")

# Comprehensive skills database with categories
SKILLS_DB = {
    "programming": ["python", "java", "c++", "c#", "javascript", "typescript", "go", "rust", "swift", "kotlin", "php", "ruby"],
    "web": ["html", "css", "react", "angular", "vue", "nodejs", "express", "django", "flask", "fastapi", "spring boot"],
    "data": ["sql", "mongodb", "postgresql", "mysql", "redis", "elasticsearch", "pandas", "numpy"],
    "ai_ml": ["machine learning", "deep learning", "data science", "tensorflow", "pytorch", "keras", "scikit-learn", "nlp", "computer vision"],
    "devops": ["docker", "kubernetes", "aws", "azure", "gcp", "jenkins", "git", "ci/cd", "terraform", "ansible"],
    "soft_skills": ["communication", "teamwork", "leadership", "problem solving", "critical thinking", "time management", "adaptability", "creativity"]
}

# Job roles with their required skills
JOB_ROLES = {
    "Software Developer": ["python", "java", "javascript", "git", "problem solving", "communication"],
    "Frontend Developer": ["html", "css", "javascript", "react", "typescript", "communication"],
    "Backend Developer": ["python", "java", "nodejs", "sql", "api", "docker"],
    "Full Stack Developer": ["html", "css", "javascript", "python", "react", "nodejs", "sql", "docker", "git"],
    "Data Scientist": ["python", "machine learning", "data science", "sql", "pandas", "numpy", "statistics"],
    "Machine Learning Engineer": ["python", "machine learning", "deep learning", "tensorflow", "pytorch", "mlops", "docker"],
    "DevOps Engineer": ["docker", "kubernetes", "aws", "ci/cd", "jenkins", "git", "linux", "terraform"],
    "Data Analyst": ["sql", "python", "excel", "data visualization", "statistics", "communication"],
    "Mobile Developer": ["swift", "kotlin", "react native", "flutter", "mobile development", "api"],
    "Cloud Architect": ["aws", "azure", "gcp", "kubernetes", "terraform", "networking", "security"],
    "Product Manager": ["communication", "leadership", "problem solving", "agile", "data analysis", "time management"],
    "UI/UX Designer": ["figma", "user research", "prototyping", "communication", "creativity", "problem solving"]
}

# Learning resources for each skill
LEARNING_RESOURCES = {
    "python": {"courses": ["Python for Everybody on Coursera", "Complete Python Bootcamp on Udemy"], "books": ["Automate the Boring Stuff", "Python Crash Course"]},
    "java": {"courses": ["Java Programming on Coursera", "Java Masterclass on Udemy"], "books": ["Effective Java", "Head First Java"]},
    "javascript": {"courses": ["JavaScript Algorithms on FreeCodeCamp", "The Complete JavaScript Course on Udemy"], "books": ["Eloquent JavaScript", "You Don't Know JS"]},
    "machine learning": {"courses": ["Machine Learning by Andrew Ng on Coursera", "ML Specialization on Udemy"], "books": ["Hands-On Machine Learning", "Introduction to ML"]},
    "data science": {"courses": ["Data Science Specialization on Coursera", "Data Science Bootcamp on Udemy"], "books": ["Python Data Science Handbook", "Practical Statistics for Data Scientists"]},
    "react": {"courses": ["React - The Complete Guide on Udemy", "Modern React with Redux on Udemy"], "books": ["Learning React", "React Up and Running"]},
    "docker": {"courses": ["Docker Mastery on Udemy", "Docker for the Absolute Beginner on Udemy"], "books": ["Docker Deep Dive", "The Docker Book"]},
    "aws": {"courses": ["AWS Certified Solutions Architect on Udemy", "AWS Cloud Practitioner on Coursera"], "books": ["AWS Certified Solutions Architect Study Guide"]},
    "sql": {"courses": ["SQL for Data Science on Coursera", "The Complete SQL Bootcamp on Udemy"], "books": ["SQL in 10 Minutes", "Learning SQL"]},
    "communication": {"courses": ["Communication Skills on Coursera", "Effective Communication on Udemy"], "books": ["Crucial Conversations", "Never Eat Alone"]},
    "leadership": {"courses": ["Leadership Skills on Coursera", "Leadership and Management on Udemy"], "books": ["The 5 Levels of Leadership", "Leadership in Organizations"]}
}

# Extract text from PDF
def extract_text(file_path):
    text = ""
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text()
    return text.lower()

# Extract skills using NLP for better matching
def extract_skills(text):
    doc = nlp(text)
    found_skills = []
    
    # Flatten all skills from database
    all_skills = [skill for category in SKILLS_DB.values() for skill in category]
    
    # Extract entities and noun phrases
    entities = [ent.text.lower() for ent in doc.ents]
    noun_phrases = [chunk.text.lower() for chunk in doc.noun_chunks]
    
    # Check for skill matches with partial matching
    for skill in all_skills:
        skill_lower = skill.lower()
        # Exact match
        if skill_lower in text.lower():
            found_skills.append(skill)
        # Partial match for multi-word skills
        elif ' ' in skill_lower:
            words = skill_lower.split()
            if all(word in text.lower() for word in words):
                found_skills.append(skill)
    
    return list(set(found_skills))  # Remove duplicates

# Get skill category
def get_skill_category(skill):
    for category, skills in SKILLS_DB.items():
        if skill.lower() in [s.lower() for s in skills]:
            return category
    return "other"

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Analyze Resume
@app.route('/analyze', methods=['POST'])
def analyze():
    resume = request.files['resume']
    job_role = request.form.get('job_role', '')
    custom_job_desc = request.form.get('job_desc', '')

    if resume:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], resume.filename)
        resume.save(file_path)

        resume_text = extract_text(file_path)
        resume_skills = extract_skills(resume_text)

        # Use job role requirements if selected, otherwise use custom job description
        if job_role and job_role in JOB_ROLES:
            job_skills = JOB_ROLES[job_role]
            job_desc_text = f"Requirements for {job_role}: {', '.join(job_skills)}"
        elif custom_job_desc:
            job_skills = extract_skills(custom_job_desc.lower())
            job_desc_text = custom_job_desc
        else:
            job_skills = []
            job_desc_text = ""

        matched = list(set(resume_skills) & set(job_skills))
        missing = list(set(job_skills) - set(resume_skills))
        extra = list(set(resume_skills) - set(job_skills))

        match_percent = int((len(matched) / len(job_skills)) * 100) if job_skills else 0

        # Categorize skills
        matched_categories = Counter([get_skill_category(skill) for skill in matched])
        missing_categories = Counter([get_skill_category(skill) for skill in missing])

        return render_template('analysis.html',
                               score=match_percent,
                               missing=missing,
                               matched=matched,
                               extra=extra,
                               matched_categories=dict(matched_categories),
                               missing_categories=dict(missing_categories),
                               job_role=job_role,
                               job_desc=job_desc_text)

# API endpoint for real-time analysis
@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    data = request.json
    job_role = data.get('job_role', '')
    
    if job_role and job_role in JOB_ROLES:
        required_skills = JOB_ROLES[job_role]
        return {
            'success': True,
            'job_role': job_role,
            'required_skills': required_skills,
            'skill_count': len(required_skills)
        }
    
    return {'success': False, 'error': 'Invalid job role'}

# Get job roles endpoint
@app.route('/api/job-roles', methods=['GET'])
def get_job_roles():
    return {
        'success': True,
        'job_roles': list(JOB_ROLES.keys())
    }

# Suggestions Page
@app.route('/suggestions', methods=['POST'])
def suggestions():
    missing_skills = request.form.getlist('missing_skills')

    # Get detailed resources for each missing skill
    resources = {}
    for skill in missing_skills:
        skill_lower = skill.lower()
        if skill_lower in LEARNING_RESOURCES:
            resources[skill] = LEARNING_RESOURCES[skill_lower]
        else:
            resources[skill] = {
                "courses": [f"Learn {skill} on Coursera", f"{skill} courses on Udemy"],
                "books": [f"Best books for {skill}", f"{skill} programming guide"]
            }

    # Generate personalized suggestions
    suggestions = []
    for skill in missing_skills:
        category = get_skill_category(skill)
        if category == "programming":
            suggestions.append(f"Build a portfolio project using {skill} to demonstrate your skills")
        elif category == "web":
            suggestions.append(f"Create a web application using {skill} and deploy it")
        elif category == "ai_ml":
            suggestions.append(f"Work on ML projects involving {skill} and contribute to open-source")
        elif category == "data":
            suggestions.append(f"Practice with real datasets using {skill} and build data visualizations")
        elif category == "devops":
            suggestions.append(f"Set up a CI/CD pipeline using {skill} and containerize applications")
        elif category == "soft_skills":
            suggestions.append(f"Practice {skill} through group projects and presentations")
        else:
            suggestions.append(f"Dedicate 2-3 hours weekly to learning and practicing {skill}")

    # Add general advice
    if len(missing_skills) > 5:
        suggestions.insert(0, "Focus on learning 2-3 skills at a time rather than trying to learn everything at once")
    suggestions.append("Update your resume as you acquire new skills")
    suggestions.append("Consider getting certified in the most in-demand skills")

    if not suggestions:
        suggestions = ["Great job! Your resume matches the job requirements well.", "Focus on deepening your existing skills and building impressive projects."]

    # Suggest job roles based on matched skills (passed from previous page)
    job_roles = suggest_job_roles(missing_skills)

    return render_template('suggestions.html',
                           resources=resources,
                           missing=missing_skills,
                           skills=missing_skills,
                           suggestions=suggestions,
                           job_roles=job_roles)

# Suggest job roles based on skills
def suggest_job_roles(skills):
    roles = []
    skills_lower = [s.lower() for s in skills]
    
    if any(s in skills_lower for s in ["python", "java", "c++"]):
        roles.append("Software Developer")
    if any(s in skills_lower for s in ["react", "angular", "vue", "html", "css"]):
        roles.append("Frontend Developer")
    if any(s in skills_lower for s in ["nodejs", "django", "flask", "express"]):
        roles.append("Backend Developer")
    if any(s in skills_lower for s in ["machine learning", "data science", "tensorflow", "pytorch"]):
        roles.append("Data Scientist")
        roles.append("ML Engineer")
    if any(s in skills_lower for s in ["docker", "kubernetes", "aws", "azure"]):
        roles.append("DevOps Engineer")
    if "sql" in skills_lower:
        roles.append("Data Analyst")
    
    return list(set(roles))

if __name__ == "__main__":
    if not os.path.exists("uploads"):
        os.makedirs("uploads")

    if not os.path.exists("static"):
        os.makedirs("static")

    if not os.path.exists("static/css"):
        os.makedirs("static/css")

    if not os.path.exists("static/js"):
        os.makedirs("static/js")

    app.run(debug=True)