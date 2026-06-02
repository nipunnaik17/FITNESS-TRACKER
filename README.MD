# ⚡ FitTrack PRO

FitTrack PRO is an elite, professional-grade fitness and nutrition tracking web application. It transitions users from a biometric scan to a dynamically scaled nutrition protocol, assigns a targeted workout split, and unifies all data into a Master Profile dashboard. 

It features an integrated **NLP Smart Logger** and a context-aware **AI Fitness Coach** powered by Google's Gemini API.

## 🚀 Features
* **Secure Authentication:** User signup/login system with Werkzeug password hashing and MongoDB.
* **Biometric Engine:** Calculates exact BMI and TDEE (Total Daily Energy Expenditure) based on user vitals and goals.
* **Dynamic Nutrition:** Scales meal calories and macros (Protein, Carbs, Fats) precisely to the user's TDEE.
* **Rule-Based Training:** Automatically assigns the optimal workout protocol (Full Body, Upper/Lower, 2-Muscle Split, etc.) based on BMI and experience level.
* **NLP Smart Logger:** Log food and exercise using natural language (e.g., *"I ate 2 slices of pizza and ran for 20 minutes"*).
* **AI Coach (Gemini):** An embedded chatbot that knows the user's specific diet and workout plan to provide highly personalized fitness advice.
* **PDF Export:** Generates a branded, highly professional PDF of the user's master protocol using `reportlab`.

## 📂 Folder Structure
Ensure your project directory looks exactly like this before running the application:

```text
FitTrack_PRO/
│
├── app.py                 # The main Flask server and API routes
├── ml.py                  # The logic engine for calculations, diets, and workouts
├── requirements.txt       # Python dependencies
├── README.md              # Project documentation
│
└── templates/             # HTML UI files (Tailwind CSS embedded)
    ├── base.html          # Master layout and styling theme
    ├── index.html         # Landing page
    ├── signup.html        # Registration page
    ├── login.html         # Login page
    ├── bmi.html           # Vitals and TDEE calculator
    ├── diet.html          # Nutrition protocol generator
    ├── workout.html       # Workout split selection
    └── profile.html       # Master Dashboard (with AI Chatbot & NLP Logger)