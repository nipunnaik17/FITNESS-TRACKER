def calculate_tdee(weight_kg, height_ft, age, gender, activity, goal):
    """
    Calculates accurate BMI and TDEE. 
    Safely handles height inputs like 5.11 (5 feet 11 inches).
    """
    # 1. Safely extract feet and inches from a float like 5.11
    feet = int(height_ft)
    inches = round((height_ft - feet) * 100)
    
    # 2. Convert exactly to centimeters and meters
    height_cm = ((feet * 12) + inches) * 2.54
    height_m = height_cm / 100  # Meters are required for the BMI formula
    
    # 3. Calculate Accurate BMI
    bmi = weight_kg / (height_m ** 2)
    
    # 4. Calculate BMR
    if gender.lower() == "male":
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
        
    # 5. Calculate TDEE
    multipliers = {"sedentary": 1.2, "moderate": 1.55, "active": 1.725}
    tdee = bmr * multipliers.get(activity.lower(), 1.2)
    
    # 6. Adjust for goals
    if goal.lower() == "weight loss": 
        tdee -= 500  
    elif goal.lower() == "gain": 
        tdee += 500 
              
    return {
        "BMI": round(bmi, 2),
        "TDEE": int(tdee)
    }


def get_diet_plan(tdee_target, diet_type):
    diet_db = {
        "Veg": {
            "Breakfast": {"Food": "Oatmeal with Whey Protein & Almonds", "Calories": 320, "Protein": 25, "Carbs": 35, "Fat": 8},
            "Lunch": {"Food": "Paneer Bhurji (150g) with 2 Multigrain Rotis & Salad", "Calories": 450, "Protein": 28, "Carbs": 45, "Fat": 18},
            "Snack": {"Food": "Mixed Fruit Bowl (Banana/Apple) & Peanut Butter", "Calories": 200, "Protein": 8, "Carbs": 25, "Fat": 10},
            "Dinner": {"Food": "Lentil (Dal) Soup with Quinoa & Broccoli", "Calories": 350, "Protein": 18, "Carbs": 50, "Fat": 8}
        },
        "Non-Veg": {
            "Breakfast": {"Food": "4 Whole Boiled Eggs + 2 Egg Whites & Brown Bread", "Calories": 380, "Protein": 32, "Carbs": 30, "Fat": 14},
            "Lunch": {"Food": "Grilled Chicken Breast (200g) with Rice & Asparagus", "Calories": 500, "Protein": 55, "Carbs": 45, "Fat": 10},
            "Snack": {"Food": "Greek Yogurt with Berries", "Calories": 180, "Protein": 15, "Carbs": 20, "Fat": 5},
            "Dinner": {"Food": "Fish Curry (Salmon/Rohu) with 1 Roti & Veggies", "Calories": 420, "Protein": 35, "Carbs": 30, "Fat": 15}
        },
        "Vegan": {
            "Breakfast": {"Food": "Tofu Scramble with Spinach & Avocado Toast", "Calories": 340, "Protein": 22, "Carbs": 35, "Fat": 15},
            "Lunch": {"Food": "Chickpea (Chana) Curry with Brown Rice", "Calories": 430, "Protein": 18, "Carbs": 60, "Fat": 10},
            "Snack": {"Food": "Protein Smoothie (Pea Protein, Banana, Almond Milk)", "Calories": 250, "Protein": 25, "Carbs": 30, "Fat": 5},
            "Dinner": {"Food": "Soya Chunks Stir Fry with Mixed Bell Peppers", "Calories": 360, "Protein": 30, "Carbs": 35, "Fat": 10}
        }
    }
    
    selected_plan = diet_db.get(diet_type, diet_db["Veg"])
    base_cals = sum(meal["Calories"] for meal in selected_plan.values())
    scale = tdee_target / base_cals if base_cals > 0 else 1
    
    scaled_plan = {}
    for meal_name, macros in selected_plan.items():
        scaled_plan[meal_name] = {
            "Food": macros["Food"],
            "Calories": int(macros["Calories"] * scale),
            "Protein": int(macros["Protein"] * scale),
            "Carbs": int(macros["Carbs"] * scale),
            "Fat": int(macros["Fat"] * scale)
        }
        
    final_cals = sum(meal["Calories"] for meal in scaled_plan.values())
    final_pro = sum(meal["Protein"] for meal in scaled_plan.values())
    final_carbs = sum(meal["Carbs"] for meal in scaled_plan.values())
    final_fat = sum(meal["Fat"] for meal in scaled_plan.values())

    return {
        "plan": scaled_plan,
        "macros": {"Calories": final_cals, "Protein": final_pro, "Carbs": final_carbs, "Fat": final_fat},
        "supplements": ["Multivitamin (Daily)", "Omega-3 Fish Oil (1000mg)", "Whey/Plant Protein (1 Scoop Post-Workout)"]
    }

def get_all_workouts(bmi_val):
    recommended = ""
    if bmi_val >= 30: recommended = "Beginner (Full Body)"
    elif bmi_val < 30 and bmi_val > 10: recommended = "Beginner (Upper/Lower)"
    
    workouts = {
        "Beginner (Full Body)": {
            "target": "BMI 30.0+ (Obese Category)",
            "note": "Max 1 Month duration. Focus on form and progressive overload. Then shift to Upper/Lower.",
            "schedule": {
                "Day 1": "Full Body (Squats, Machine Chest Press, Lat Pulldowns) - 3x12",
                "Day 2": "Cardio (20 mins) + Core (Crunches, Planks)",
                "Day 3": "Full Body (Leg Press, DB Shoulder Press, Cable Rows) - 3x12",
                "Day 4": "Cardio (20 mins) + Core (Leg Raises)",
                "Day 5": "Full Body (Goblet Squat, Pushups, Assisted Pullups) - 3x12",
                "Day 6": "Cardio (30 mins steady state)",
                "Day 7": "Complete Rest"
            }
        },
        "Beginner (Upper/Lower)": {
            "target": "BMI < 30.0 (Normal/Overweight)",
            "note": "Max 3 Months duration. Build base strength. Then shift to Intermediate.",
            "schedule": {
                "Day 1": "Upper (Barbell Bench Press, Barbell Rows, Overhead Press) - 3x10",
                "Day 2": "Lower (Barbell Squats, Leg Extensions, Hamstring Curls) - 3x12",
                "Day 3": "Cardio (20 mins) + Core (Ab Wheel Rollouts)",
                "Day 4": "Upper (Incline DB Press, Lat Pulldowns, Lateral Raises) - 3x10",
                "Day 5": "Lower (Leg Press, Romanian Deadlifts, Calf Raises) - 3x12",
                "Day 6": "Cardio (20 mins) + Core (Hanging Leg Raises)",
                "Day 7": "Complete Rest"
            }
        },
        "Intermediate (Double Muscle)": {
            "target": "3+ Months Experience",
            "note": "Long-term sustainable split. Focus on hypertrophy and volume. 10k steps daily.",
            "schedule": {
                "Day 1": "Chest & Triceps: Incline DB (4x8), Flat Bench (3x10), Tricep Pushdowns (4x12)",
                "Day 2": "Back & Biceps: Pull-ups (4xFail), BB Rows (4x8), BB Curls (4x10) + Abs",
                "Day 3": "Legs & Shoulders: Squats (4x8), Leg Press (3x12), Overhead Press (4x8)",
                "Day 4": "Chest & Triceps: DB Bench (4x8), Cable Crossovers (3x15), Skullcrushers (4x10) + Abs",
                "Day 5": "Back & Biceps: T-Bar Rows (4x8), Seated Cable Rows (3x12), Preacher Curls (4x10)",
                "Day 6": "Legs & Shoulders: RDLs (4x10), Hamstring Curls (3x15), DB Shoulder Press (4x8) + Abs",
                "Day 7": "Complete Rest (Strict Recovery)"
            }
        },
        "Advanced (Single Muscle)": {
            "target": "1.5+ Years Experience",
            "note": "Heavy compound focus + Advanced Gym Calisthenics. 10k steps daily.",
            "schedule": {
                "Day 1": "Chest: Heavy Barbell Bench (5x5), Incline DB (4x8), Weighted Dips (4x8)",
                "Day 2": "Back: Weighted Pull-ups (4x6), Heavy Deadlifts (1x5), Barbell Rows (4x8)",
                "Day 3": "Legs: Heavy Squats (5x5), Bulgarian Split Squats (4x10), Leg Press (4x12)",
                "Day 4": "Shoulders: Military Press (5x5), DB Lateral Raises (5x15) + Abs",
                "Day 5": "Arms: BB Curls superset w/ Close-Grip Bench (4x8)",
                "Day 6": "Calisthenics: Muscle-ups (4xFail), Front Lever Holds (4xFail) + Abs",
                "Day 7": "Complete Rest (Strict Recovery)"
            }
        }
    }
    
    return workouts, recommended