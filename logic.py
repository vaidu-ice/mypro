"""logic.py - BMI maths (no Streamlit here, so it is easy to test)."""
from datetime import date


def calc_bmi(weight_kg, height_cm):
    return round(weight_kg / ((height_cm / 100) ** 2), 1)


def get_category(bmi):
    """Return (category, emoji, colour)."""
    if bmi < 18.5:
        return "Underweight", "🌱", "#74B9FF"
    if bmi < 25:
        return "Healthy", "🌸", "#55C595"
    if bmi < 30:
        return "Overweight", "🍑", "#FFB347"
    return "Obese", "🍩", "#FF6B6B"


def calc_age(birthdate, today=None):
    """Age in whole years from a datetime.date."""
    today = today or date.today()
    return today.year - birthdate.year - ((today.month, today.day) < (birthdate.month, birthdate.day))


def healthy_range(height_cm):
    h = height_cm / 100
    return round(18.5 * h ** 2, 1), round(24.9 * h ** 2, 1)
