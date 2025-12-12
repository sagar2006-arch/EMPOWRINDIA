from flask import Flask, render_template, request, redirect, url_for, jsonify, session
from pymongo import MongoClient
from companies import featured_companies, get_testimonials
import os
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename  
import requests
import joblib
import pandas as pd
from ml_utils import keyword_score, oop_keywords, ml_keywords, sql_keywords, communication_keywords

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

MONGO_URI = os.getenv("MONGO_URI")
client = MongoClient(MONGO_URI)
db = client["empowrindia"]
users = db["users"]
companies_collection = db["companies"]

try:
    client.admin.command('ping')
    print("MongoDB connected successfully")
except Exception as e:
    print("MongoDB connection failed:", e)

API_URL = "https://jsearch.p.rapidapi.com/search"
API_HEADERS = {
    "x-rapidapi-host": "jsearch.p.rapidapi.com",
    "x-rapidapi-key": "06a44e06b0msh749abfe79843ac2p196a45jsn40e07439b30a"
}

# ------------------ File upload config ------------------
UPLOAD_FOLDER = 'static/uploads/profile_photos'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

def allowed_file(filename):
    """Check if uploaded file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# ------------------ Routes ------------------

@app.route('/')
def home():
    testimonial_list = get_testimonials()
    return render_template(
        "homescreen.html",
        featured_companies=featured_companies,
        testimonials=testimonial_list,
    )

@app.route('/homepage')
def homepage():
    if "user_email" not in session:
        return redirect(url_for('login'))
    
    user = users.find_one({"email": session["user_email"]})
    if not user:
        return redirect(url_for("login"))

    profile_photo = user.get("profile_photo", "default.png") 

    return render_template(
        "homepage.html", 
        name=user.get("name", ""),
        email=user.get("email", ""),
        phone=user.get("phone", ""),
        gender=user.get("gender", ""),
        location=user.get("location", ""),
        profile_photo=profile_photo,
        featured_companies=featured_companies
    )

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        data = {
            "name": request.form.get("name"),
            "email": request.form.get("email"),
            "phone": request.form.get("phone"),
            "password": generate_password_hash(request.form.get("password")),
            "experience": request.form.get("experience")
        }

        if users.find_one({"email": data["email"]}):
            return render_template("signup.html", message="Email already registered", status="error")

        users.insert_one(data)
        session["user_email"] = data["email"]
        return redirect(url_for('homepage'))
    return render_template("signup.html")

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get("email")
        password = request.form.get("password")

        user = users.find_one({"email": email})
        if user and check_password_hash(user["password"], password):
            session["user_email"] = email
            return redirect(url_for('homepage'))
        else:
            return render_template("login.html", message="Invalid email or password", status="error")

    return render_template("login.html")

@app.route('/logout')
def logout():
    session.pop("user_email", None)
    return redirect(url_for("login"))

@app.route('/jobs', methods=['GET', 'POST'])
def jobs():
    query = "freshers jobs in India"
    filtered_jobs = []

    
    if request.method == 'POST':
        query = request.form.get("query") or query
    else:
        query = request.args.get("query") or query 

    params = {"query": query, "page": "1", "num_pages": "50", "country": "in", "date_posted": "all"}

    try:
        response = requests.get(API_URL, headers=API_HEADERS, params=params)
        data = response.json()
        jobs_list = data.get("data", [])

        for job in jobs_list:
            logo = job.get("employer_logo")
            city = job.get("job_city")
           
            if not logo or not city:
                continue

            filtered_jobs.append({
                "title": job.get("job_title") or "Not specified",
                "company": job.get("employer_name") or "Not specified",
                "logo": logo,
                "apply_link": job.get("job_apply_link") or "#",
                "job_employment_type": job.get("job_employment_type") or "Not specified",
                "job_city": city,
                "job_country": job.get("job_country") or "",
                "job_remote_interview": job.get("job_remote_interview")  
            })

    except Exception as e:
        print("Error fetching jobs:", e)

    return render_template("jobs.html", jobs=filtered_jobs, query=query)


@app.route('/company/<company_name>')
def company_jobs(company_name):
    query = f"{company_name} jobs in India"
    params = {"query": query, "page": "1", "num_pages": "1", "country": "in", "date_posted": "all"}
    jobs_list = []

    try:
        response = requests.get(API_URL, headers=API_HEADERS, params=params)
        data = response.json()
        jobs_list = data.get("data", [])
    except Exception as e:
        print(f"Error fetching jobs for {company_name}: {e}")

    return jsonify(jobs_list)

@app.route('/companies')
def companies():
    search_query = request.args.get("search", "").lower()
    
    if search_query:
        filtered_companies = [
            c for c in featured_companies if search_query in c["name"].lower()
        ]
    else:
        filtered_companies = featured_companies

    return render_template(
        "companies.html",
        companies=filtered_companies,
        search=search_query
    )
    
@app.route('/update_profile', methods=['GET', 'POST'])
def update_profile():
    if "user_email" not in session:
        return redirect(url_for('login'))

    user = users.find_one({"email": session["user_email"]})
    if not user:
        return redirect(url_for('login'))

    if request.method == 'POST':
       
        updated_data = {
            "name": request.form.get("name"),
            "phone": request.form.get("phone"),
            "experience": request.form.get("experience"),
            "schooling": request.form.get("schooling"),
            "higher_secondary": request.form.get("higher_secondary"),
            "undergraduate": request.form.get("undergraduate"),
            "postgraduate": request.form.get("postgraduate"),
            "skills": request.form.get("skills"),
            "hobbies": request.form.get("hobbies"),
            "internships": request.form.get("internships"),
            "projects": request.form.get("projects"),
            "achievements": request.form.get("achievements"),
            "extracurriculars": request.form.get("extracurriculars")
        }

        
        file = request.files.get('photo')
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)
            updated_data["profile_photo"] = filename

        
        users.update_one({"email": session["user_email"]}, {"$set": updated_data})

        return redirect(url_for('homepage'))

    
    profile_photo = user.get("profile_photo", "default.png")
    return render_template(
        "update_profile.html",
        name=user.get("name", ""),
        phone=user.get("phone", ""),
        experience=user.get("experience", ""),
        schooling=user.get("schooling", ""),
        higher_secondary=user.get("higher_secondary", ""),
        undergraduate=user.get("undergraduate", ""),
        postgraduate=user.get("postgraduate", ""),
        skills=user.get("skills", ""),
        hobbies=user.get("hobbies", ""),
        internships=user.get("internships", ""),
        projects=user.get("projects", ""),
        achievements=user.get("achievements", ""),
        extracurriculars=user.get("extracurriculars", ""),
        profile_photo=profile_photo
    )

    
@app.route('/api/search_companies')
def api_search_companies():
    query = request.args.get('query', '').lower()
    results = []

    if query:
        results = [
            {"name": c["name"], "link": c["link"]}
            for c in featured_companies
            if query in c["name"].lower()
        ]
    return jsonify(results)

@app.after_request
def add_header(response):
    """
    Prevent caching of pages so that after logout, back button won't show protected pages.
    """
    response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, post-check=0, pre-check=0, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response


MODEL_PATH = "ml_model/job_recommender.pkl"
try:
    model = joblib.load(MODEL_PATH)
    print("ML model loaded successfully")
except Exception as e:
    print("Failed to load ML model:", e)

@app.route('/skill_test')
def skill_test():
    return render_template('skill_test.html')


@app.route("/skill_test_result", methods=["POST"])
def skill_test_result():
    form = request.form

    
    python_skill = int(form.get("python_skill", 0))
    javascript_skill = int(form.get("javascript_skill", 0))
    cpp_skill = int(form.get("cpp_skill", 0))
    api_skill = int(form.get("api_skill", 0))
    debugging_skill = int(form.get("debugging_skill", 0))
    cs_fundamentals = int(form.get("cs_fundamentals", 0))
    ml_skill = int(form.get("ml_skill", 0))
    statistics_skill = int(form.get("statistics_skill", 0))
    data_cleaning_skill = int(form.get("data_cleaning_skill", 0))
    viz_skill = int(form.get("viz_skill", 0))
    sql_skill = int(form.get("sql_skill", 0))
    etl_skill = int(form.get("etl_skill", 0))
    presentation_skill = int(form.get("presentation_skill", 0))
    leadership = int(form.get("leadership", 0))

    
    oop_score = keyword_score(form.get("oop_explanation",""), oop_keywords)
    ml_keyword_score = keyword_score(form.get("ml_models_used",""), ml_keywords)
    sql_keyword_score = keyword_score(form.get("sql_count_users",""), sql_keywords)
    communication_score = keyword_score(form.get("teamwork",""), communication_keywords)

    
    feature_vector = [
        python_skill, javascript_skill, cpp_skill, api_skill, debugging_skill,
        cs_fundamentals, ml_skill + ml_keyword_score, statistics_skill, data_cleaning_skill,
        viz_skill, sql_skill + sql_keyword_score, etl_skill, presentation_skill, leadership,
        oop_score, communication_score
    ]

    feature_names = [
        "python_skill","javascript_skill","cpp_skill","api_skill","debugging_skill",
        "cs_fundamentals","ml_skill","statistics_skill","data_cleaning_skill","viz_skill",
        "sql_skill","etl_skill","presentation_skill","leadership",
        "oop_score","communication_score"
    ]

    input_df = pd.DataFrame([feature_vector], columns=feature_names)

    prediction = model.predict(input_df)
    if prediction is not None and len(prediction) > 0:
        predicted_job = prediction[0]
    else:
        predicted_job = None  

    return render_template("skill_test_result.html", job=predicted_job)

if __name__ == "__main__":
    app.run(debug=True, use_reloader=True)

