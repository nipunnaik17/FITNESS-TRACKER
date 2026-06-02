from flask import Flask, render_template, request, redirect, session, jsonify, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from pymongo import MongoClient
from functools import wraps
import google.generativeai as genai
import os

# --- PDF Generation Imports ---
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

from ml import calculate_tdee, get_diet_plan, get_all_workouts

app = Flask(__name__)
app.secret_key = "super_secret_business_key"

# --- AI CHATBOT SETUP ---
genai.configure(api_key='AIzaSyATyMSPffWIzAbLz0-ZLFVHpNdxISVXaBc')
system_instruction = "You are a professional elite fitness coach. Be concise, expert, and strictly answer questions related to fitness, diet, and the user's profile. Be highly encouraging but strict."
ai_model = genai.GenerativeModel('gemini-2.5-flash', system_instruction=system_instruction)

client = MongoClient("mongodb://localhost:27017/")
db = client["fittrack_pro"]

def login_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if "user" not in session: return redirect("/login")
        return f(*args, **kwargs)
    return wrap

@app.route("/")
def home(): 
    if "user" in session: return redirect("/profile")
    return render_template("index.html")

@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form.get("email")
        if db.users.find_one({"email": email}):
            return render_template("signup.html", error="Email already registered.")
        
        user_data = {
            "username": request.form.get("username"),
            "email": email,
            "password": generate_password_hash(request.form.get("password"))
        }
        db.users.insert_one(user_data)
        session["user"] = email
        return redirect("/bmi")
    return render_template("signup.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        user = db.users.find_one({"email": email})
        if user and check_password_hash(user["password"], request.form.get("password")):
            session["user"] = email
            return redirect("/profile") if "bmi" in session else redirect("/bmi")
        return render_template("login.html", error="Invalid credentials.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/bmi", methods=["GET","POST"])
@login_required
def bmi():
    if request.method=="POST":
        h_ft = float(request.form["height"])
        w_kg = float(request.form["weight"])
        
        session["goal"] = request.form["goal"]
        
        # 1. Call the fixed ml.py function, which handles the 5.11 math perfectly
        metrics = calculate_tdee(w_kg, h_ft, int(request.form["age"]), request.form["gender"], request.form["activity"], session["goal"])
        
        # 2. Extract the correct numbers from the dictionary
        session["bmi"] = metrics["BMI"]
        session["tdee"] = metrics["TDEE"]
        
        # 3. Categorize the fixed BMI
        if session["bmi"] < 18.5: session["category"] = "Underweight"
        elif 18.5 <= session["bmi"] < 25: session["category"] = "Normal"
        elif 25 <= session["bmi"] < 30: session["category"] = "Overweight"
        else: session["category"] = "Obese"
        
        return render_template("bmi.html", bmi=session["bmi"], tdee=session["tdee"], category=session["category"])
    return render_template("bmi.html")

@app.route("/diet", methods=["GET", "POST"])
@login_required
def diet():
    if "tdee" not in session: return redirect("/bmi")
    if request.method=="POST":
        session["diet_data"] = get_diet_plan(session["tdee"], request.form.get("diet_type"))
    return render_template("diet.html", tdee=session["tdee"], diet_data=session.get("diet_data"))

@app.route("/workout", methods=["GET", "POST"])
@login_required
def workout():
    if "bmi" not in session: return redirect("/bmi")
    all_workouts, recommended_name = get_all_workouts(session["bmi"])
    if request.method == "POST":
        session["recommended_workout"] = request.form.get("selected_workout")
        session["all_workouts"] = all_workouts
        return redirect("/profile")
    return render_template("workout.html", workouts=all_workouts, recommended=recommended_name)

@app.route("/profile")
@login_required
def profile():
    if "diet_data" not in session or "recommended_workout" not in session:
        return redirect("/bmi")
    return render_template("profile.html")

# --- UPGRADED CHATBOT ROUTE ---
@app.route("/ask_ai", methods=["POST"])
@login_required
def ask_ai():
    try:
        user_msg = request.json.get("message")
        
        # Secretly inject the user's specific data so the AI knows who it is talking to!
        context = f"CONTEXT: The user has a TDEE of {session.get('tdee')} kcal and is doing the '{session.get('recommended_workout')}' protocol. "
        full_prompt = context + "USER MESSAGE: " + user_msg
        
        response = ai_model.generate_content(full_prompt)
        return jsonify({"reply": response.text})
    except Exception as e:
        print(f"AI Error: {e}")
        return jsonify({"reply": "System busy. Please try again."})

# --- FIXED PDF GENERATOR (NOW INCLUDES ACTUAL MEALS) ---
@app.route("/pdf")
@login_required
def pdf():
    if "bmi" not in session: return redirect("/")
    
    filename = "FitTrack_PRO_Master_Protocol.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(name='TitleStyle', parent=styles['Heading1'], fontName='Helvetica-Bold', fontSize=26, textColor=colors.HexColor('#ea580c'), alignment=TA_CENTER)
    subtitle_style = ParagraphStyle(name='SubTitle', parent=styles['Normal'], fontName='Helvetica', fontSize=12, textColor=colors.HexColor('#71717a'), alignment=TA_CENTER)
    header_style = ParagraphStyle(name='Header', parent=styles['Heading2'], fontName='Helvetica-Bold', fontSize=16, textColor=colors.HexColor('#dc2626'), spaceBefore=20, spaceAfter=10)
    
    elements = []
    
    # 1. Header
    elements.append(Paragraph("FITTRACK PRO", title_style))
    elements.append(Paragraph("OFFICIAL FITNESS PROTOCOL", subtitle_style))
    elements.append(Spacer(1, 30))
    
    # 2. Vitals Box
    elements.append(Paragraph("1. BIOMETRIC DATA", header_style))
    vitals_data = [
        ["Metric", "Result"],
        ["Target Goal", session.get('goal', '').title()],
        ["Calculated BMI", str(session.get('bmi')) + f" ({session.get('category')})"],
        ["Daily TDEE Target", str(session.get('tdee')) + " kcal/day"]
    ]
    vitals_table = Table(vitals_data, colWidths=[200, 300])
    vitals_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#18181b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f4f4f5')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e4e4e7')),
        ('PADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(vitals_table)
    elements.append(Spacer(1, 20))
    
    # 3. Nutrition Macros
    elements.append(Paragraph("2. NUTRITION PROTOCOL", header_style))
    diet_data = session.get('diet_data', {})
    macros = diet_data.get('macros', {})
    macro_data = [
        ["Total Calories", "Protein", "Carbohydrates", "Fats"],
        [f"{macros.get('Calories', 0)} kcal", f"{macros.get('Protein', 0)}g", f"{macros.get('Carbs', 0)}g", f"{macros.get('Fat', 0)}g"]
    ]
    macro_table = Table(macro_data, colWidths=[125, 125, 125, 125])
    macro_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#18181b')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e4e4e7')),
        ('PADDING', (0, 0), (-1, -1), 10),
    ]))
    elements.append(macro_table)
    elements.append(Spacer(1, 10))

    # --- THE FIX: ADDING THE ACTUAL MEALS TO THE PDF ---
    if 'plan' in diet_data:
        meal_data = [["Meal", "Food Item", "Cals", "Macros"]]
        for meal_name, data in diet_data['plan'].items():
            macro_str = f"P:{data['Protein']}g  C:{data['Carbs']}g  F:{data['Fat']}g"
            meal_data.append([meal_name.upper(), data['Food'], f"{data['Calories']}", macro_str])
        
        meal_table = Table(meal_data, colWidths=[80, 240, 60, 120])
        meal_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ea580c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e4e4e7')),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(meal_table)
        elements.append(Spacer(1, 20))
    
    # 4. Workout Schedule
    rec = session.get("recommended_workout")
    if rec:
        elements.append(Paragraph(f"3. TRAINING PROTOCOL: {rec.upper()}", header_style))
        sched = session["all_workouts"][rec]["schedule"]
        workout_data = [["Day", "Prescribed Routine"]]
        for day, task in sched.items():
            workout_data.append([day, task])
            
        workout_table = Table(workout_data, colWidths=[80, 420])
        workout_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc2626')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e4e4e7')),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(workout_table)
    
    doc.build(elements)
    return send_file(filename, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)