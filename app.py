from flask import Flask, render_template, request, redirect, url_for
import os
import PyPDF2
import spacy
import matplotlib.pyplot as plt

app = Flask(__name__)

UPLOAD_FOLDER = 'uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

nlp = spacy.load("en_core_web_sm")

# Predefined skills database
SKILLS_DB = [
    "python", "java", "c++", "html", "css", "javascript",
    "machine learning", "data science", "sql", "react",
    "nodejs", "flask", "django", "communication",
    "problem solving", "teamwork"
]

# Extract text from PDF
def extract_text(file_path):
    text = ""
    with open(file_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text()
    return text.lower()

# Extract skills
def extract_skills(text):
    found_skills = []
    for skill in SKILLS_DB:
        if skill in text:
            found_skills.append(skill)
    return found_skills

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

# Analyze Resume
@app.route('/analyze', methods=['POST'])
def analyze():
    resume = request.files['resume']
    job_desc = request.form['job_description'].lower()

    if resume:
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], resume.filename)
        resume.save(file_path)

        resume_text = extract_text(file_path)

        resume_skills = extract_skills(resume_text)
        job_skills = extract_skills(job_desc)

        matched = list(set(resume_skills) & set(job_skills))
        missing = list(set(job_skills) - set(resume_skills))

        match_percent = int((len(matched) / len(job_skills)) * 100) if job_skills else 0

        # Create Pie Chart
        labels = ['Matched', 'Missing']
        sizes = [match_percent, 100 - match_percent]

        plt.figure(figsize=(5,5))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%')
        plt.title("Resume Match")
        chart_path = "static/pie_chart.png"
        plt.savefig(chart_path)
        plt.close()

        return render_template('analysis.html',
                               match=match_percent,
                               missing=missing,
                               chart=chart_path)

# Suggestions Page
@app.route('/suggestions', methods=['POST'])
def suggestions():
    missing_skills = request.form.getlist('missing_skills')

    resources = {}
    for skill in missing_skills:
        resources[skill] = {
            "courses": f"Learn {skill} on Coursera / Udemy",
            "books": f"Best books for {skill}",
            "apps": f"Use apps like SoloLearn for {skill}"
        }

    return render_template('suggestions.html',
                           resources=resources,
                           skills=missing_skills)

if __name__ == "__main__":
    if not os.path.exists("uploads"):
        os.makedirs("uploads")

    if not os.path.exists("static"):
        os.makedirs("static")

    app.run(debug=True)