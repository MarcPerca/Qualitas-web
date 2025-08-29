from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
import bcrypt
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Database configuration
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database", "datos.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

# ----------------------------
# MODELS
# ----------------------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Food(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    calories = db.Column(db.Integer, nullable=False)
    protein = db.Column(db.Float, nullable=False)
    carbs = db.Column(db.Float, nullable=False)
    fat = db.Column(db.Float, nullable=False)

# ----------------------------
# SEED FUNCTION
# ----------------------------
def seed_foods():
    if Food.query.first():
        return

    foods = [
    {"name": "Apple", "calories": 52, "protein": 0.3, "carbs": 14, "fat": 0.2},
    {"name": "Banana", "calories": 96, "protein": 1.3, "carbs": 27, "fat": 0.3},
    {"name": "Orange", "calories": 47, "protein": 0.9, "carbs": 12, "fat": 0.1},
    {"name": "Strawberry", "calories": 33, "protein": 0.7, "carbs": 8, "fat": 0.3},
    {"name": "Blueberry", "calories": 57, "protein": 0.7, "carbs": 14, "fat": 0.3},
    {"name": "Chicken Breast", "calories": 165, "protein": 31, "carbs": 0, "fat": 3.6},
    {"name": "Beef Steak", "calories": 271, "protein": 25, "carbs": 0, "fat": 19},
    {"name": "Salmon", "calories": 208, "protein": 20, "carbs": 0, "fat": 13},
    {"name": "Rice (cooked)", "calories": 130, "protein": 2.7, "carbs": 28, "fat": 0.3},
    {"name": "Pasta (cooked)", "calories": 131, "protein": 5, "carbs": 25, "fat": 1.1},
    {"name": "Broccoli", "calories": 55, "protein": 3.7, "carbs": 11, "fat": 0.6},
    {"name": "Spinach", "calories": 23, "protein": 2.9, "carbs": 3.6, "fat": 0.4},
    {"name": "Carrot", "calories": 41, "protein": 0.9, "carbs": 10, "fat": 0.2},
    {"name": "Potato", "calories": 77, "protein": 2, "carbs": 17, "fat": 0.1},
    {"name": "Egg", "calories": 78, "protein": 6.3, "carbs": 0.6, "fat": 5.3},
    {"name": "Milk (whole)", "calories": 60, "protein": 3.2, "carbs": 5, "fat": 3.3},
    {"name": "Cheddar Cheese", "calories": 403, "protein": 25, "carbs": 1.3, "fat": 33},
    {"name": "Almonds", "calories": 579, "protein": 21, "carbs": 22, "fat": 50},
    {"name": "Yogurt (plain)", "calories": 59, "protein": 10, "carbs": 3.6, "fat": 0.4},
    {"name": "Avocado", "calories": 160, "protein": 2, "carbs": 9, "fat": 15}
]


    for f in foods:
        food = Food(
            name=f["name"],
            calories=f["calories"],
            protein=f["protein"],
            carbs=f["carbs"],
            fat=f["fat"]
        )
        db.session.add(food)
    db.session.commit()

# ----------------------------
# CREATE TABLES AND SEED DATA
# ----------------------------
with app.app_context():
    db.create_all()
    seed_foods()

# ----------------------------
# ROUTES
# ----------------------------
@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        if len(username) < 3 or len(password) < 6:
            flash("Username must be at least 3 characters and password at least 6 characters.", "error")
            return redirect(url_for("register"))

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash("Username already exists. Please choose another.", "error")
            return redirect(url_for("register"))

        hashed_password = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        new_user = User(username=username, password=hashed_password)
        db.session.add(new_user)
        db.session.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"].strip()
        password = request.form["password"].strip()

        user = User.query.filter_by(username=username).first()
        if user and bcrypt.checkpw(password.encode("utf-8"), user.password.encode("utf-8")):
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect(url_for("foods"))
        else:
            flash("Invalid username or password.", "error")
            return redirect(url_for("login"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

@app.route("/foods")
def foods():
    if "user_id" not in session:
        return redirect(url_for("login"))
    all_foods = Food.query.all()
    return render_template("foods.html", foods=all_foods, username=session["username"])

@app.route("/add_food", methods=["GET", "POST"])
def add_food():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if request.method == "POST":
        name = request.form["name"]
        calories = int(request.form["calories"])
        protein = float(request.form["protein"])
        carbs = float(request.form["carbs"])
        fat = float(request.form["fat"])

        new_food = Food(name=name, calories=calories, protein=protein, carbs=carbs, fat=fat)
        db.session.add(new_food)
        db.session.commit()
        flash("Food added successfully!", "success")
        return redirect(url_for("foods"))

    return render_template("add_food.html")

@app.route("/edit_food/<int:food_id>", methods=["GET", "POST"])
def edit_food(food_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    food = Food.query.get_or_404(food_id)

    if request.method == "POST":
        food.name = request.form["name"]
        food.calories = int(request.form["calories"])
        food.protein = float(request.form["protein"])
        food.carbs = float(request.form["carbs"])
        food.fat = float(request.form["fat"])

        db.session.commit()
        flash("Food updated successfully!", "success")
        return redirect(url_for("foods"))

    return render_template("edit_food.html", food=food)

@app.route("/delete_food/<int:food_id>")
def delete_food(food_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    food = Food.query.get_or_404(food_id)
    db.session.delete(food)
    db.session.commit()
    flash("Food deleted successfully!", "success")
    return redirect(url_for("foods"))

# ----------------------------
# MAIN
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)
