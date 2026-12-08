"""advice.py - health advice text for each BMI category."""

# ---------- advice content, one block per BMI category ----------
ADVICE = {
    "Underweight": {
        "headline": "Let's gently build strength and healthy weight 🌱",
        "eat": [
            "Eat 5-6 smaller meals or snacks a day instead of 2-3 big ones.",
            "Add calorie-dense, nutritious foods: nuts, nut butter, avocado, banana shakes, ghee, paneer, curd and whole milk.",
            "Include protein at every meal: eggs, dal, chickpeas, paneer, fish or chicken, sprouts.",
            "Don't fill up on tea, coffee or water right before meals.",
        ],
        "move": [
            "Strength training 3 times a week (body-weight squats, push-ups, light weights) helps weight go on as muscle.",
            "Keep cardio light, such as a 20-30 minute walk, so you don't burn off what you eat.",
            "Do a few minutes of stretching or yoga daily.",
        ],
        "habits": [
            "Sleep 7-9 hours; muscle and weight recovery happen during sleep.",
            "Weigh yourself every 2 weeks (same time, same scale), not daily.",
            "Manage stress with walks, music or breathing exercises; stress can reduce appetite.",
        ],
        "doctor": "See a doctor if you're losing weight without trying, feel tired all the time, "
                  "have missed periods, or your BMI is below 16.",
        "week": [
            ("Mon", "Full-body strength (30 min) + protein-rich dinner"),
            ("Tue", "Easy 30-minute walk + add a banana or nut shake"),
            ("Wed", "Strength training (30 min)"),
            ("Thu", "Yoga / stretching + a new calorie-rich snack"),
            ("Fri", "Strength training (30 min)"),
            ("Sat", "Fun activity (cycling, badminton, dance)"),
            ("Sun", "Rest, meal-prep snacks for the week, weigh-in"),
        ],
    },
    "Healthy": {
        "headline": "You're in the healthy range, let's keep it that way 🌸",
        "eat": [
            "Build balanced plates: half vegetables and fruit, a quarter protein, a quarter whole grains.",
            "Choose whole foods (dal, millets, fruits, nuts) more often than packaged snacks.",
            "Drink water through the day and keep sugary drinks as an occasional treat.",
        ],
        "move": [
            "Aim for about 150 minutes of moderate activity a week (brisk walking, cycling, swimming).",
            "Add 2 short strength sessions a week to protect muscles and bones.",
            "Break up long sitting with a 2-minute walk every hour.",
        ],
        "habits": [
            "Sleep 7-9 hours on a regular schedule.",
            "Check your weight once a month to catch small changes early.",
            "Make time for friends, hobbies and screen-free breaks for mental health.",
        ],
        "doctor": "Keep up with a routine health check-up once a year.",
        "week": [
            ("Mon", "30-minute brisk walk"),
            ("Tue", "Strength session (30 min)"),
            ("Wed", "Yoga or stretching"),
            ("Thu", "30-minute cycle, swim or jog"),
            ("Fri", "Strength session (30 min)"),
            ("Sat", "Fun outdoor activity"),
            ("Sun", "Rest + plan healthy meals"),
        ],
    },
    "Overweight": {
        "headline": "Small steady changes will take you to a healthy range 🍑",
        "eat": [
            "Use the plate method: half vegetables, a quarter protein, a quarter whole grains.",
            "Cut back on sugary drinks, sweets and deep-fried snacks first; that's the easiest win.",
            "Eat protein and fibre (dal, sprouts, salad, fruit) to stay full for longer.",
            "Eat slowly and stop when comfortably full; use smaller plates.",
        ],
        "move": [
            "Walk 30-45 minutes most days; build up gradually.",
            "Add strength training 2 times a week to keep muscle while losing fat.",
            "Take the stairs and stand or move every hour.",
        ],
        "habits": [
            "Aim for slow, steady loss of about 0.25-0.5 kg per week. Avoid crash diets.",
            "Sleep 7-9 hours; poor sleep increases hunger.",
            "Keep a simple food and step diary for 2 weeks to spot habits.",
        ],
        "doctor": "A check-up (blood pressure, blood sugar, cholesterol) is a good idea, "
                  "especially if you have a family history of diabetes or heart disease.",
        "week": [
            ("Mon", "40-minute brisk walk"),
            ("Tue", "Strength session (30 min)"),
            ("Wed", "Yoga or light cycling"),
            ("Thu", "40-minute brisk walk"),
            ("Fri", "Strength session (30 min)"),
            ("Sat", "Active fun: swimming, dance, hiking"),
            ("Sun", "Rest + prep healthy meals, weigh-in"),
        ],
    },
    "Obese": {
        "headline": "Every small step counts, start gently and get support 🍩",
        "eat": [
            "Start by swapping sugary drinks for water and reducing fried and packaged foods.",
            "Fill half your plate with vegetables; add protein and whole grains.",
            "Eat regular meals; skipping meals often leads to overeating later.",
            "Consider a visit to a dietitian for a plan that fits your food habits.",
        ],
        "move": [
            "Begin with 10-15 minute walks, 2-3 times a day, and slowly build up.",
            "Choose joint-friendly activities like swimming, cycling or water walking.",
            "Add light strength exercises (chair squats, wall push-ups) when you're ready.",
        ],
        "habits": [
            "Aim for slow, steady progress, even 5% weight loss improves health.",
            "Sleep 7-9 hours and manage stress; both affect weight and appetite.",
            "Avoid crash diets and 'miracle' supplements.",
        ],
        "doctor": "Please book a check-up soon (blood pressure, blood sugar, thyroid, cholesterol). "
                  "A doctor can build a safe plan with you and check for related conditions.",
        "week": [
            ("Mon", "3 x 10-minute walks"),
            ("Tue", "Chair or wall exercises (15 min) + 1 walk"),
            ("Wed", "Swimming / water walking or gentle cycling"),
            ("Thu", "3 x 10-minute walks"),
            ("Fri", "Chair or wall exercises (15 min) + 1 walk"),
            ("Sat", "Fun gentle activity with family or friends"),
            ("Sun", "Rest + prep healthy meals, weigh-in"),
        ],
    },
}

GENDER_NOTE = {
    "Female": "💗 Iron and calcium matter: include leafy greens, sesame, ragi, curd and pulses.",
    "Male": "💙 Protein and strength work help most: include eggs, dal, paneer or chicken with each meal.",
}

AGE_NOTE = {
    "child": "🧒 You are under 18. For children and teens, BMI is judged with growth charts "
             "(percentiles), not the adult ranges below. Please ask a doctor how to read this number.",
    "senior": "🌼 After 60, keeping muscle and bone strong matters a lot. A slightly higher BMI "
              "can be fine; check with your doctor before changing your diet or exercise.",
}
