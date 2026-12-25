from flask import Flask, redirect, render_template, request, url_for

from exercises import EXERCISES, find_exercise, suggest_exercises

app = Flask(__name__)


@app.route("/weather")
def weather_page():
    # The weather lookup runs in the visitor's browser: see static/weather.js.
    return render_template("weather.html")


@app.route("/", methods=["GET", "POST"])
def gym():
    query = (
        request.form.get("exercise", "")
        if request.method == "POST"
        else request.args.get("exercise", "")
    )
    query = query.strip()
    exercise = None
    suggestions = []
    error = None

    if query:
        if len(query) > 100:
            error = "Exercise names must be 100 characters or fewer."
        else:
            exercise = find_exercise(query)
            if exercise is None:
                error = f"“{query}” isn’t in the guide yet."
                suggestions = suggest_exercises(query)
                if not suggestions:
                    error += " Try one of the supported exercises."
    elif request.method == "POST":
        error = "Enter an exercise name to see its guide."

    return render_template(
        "gym.html",
        query=query,
        exercise=exercise,
        error=error,
        suggestions=suggestions,
        exercises=EXERCISES,
    )


@app.route("/gym")
def old_gym_url():
    """Keep links to the guide's previous address working."""
    return redirect(url_for("gym", exercise=request.args.get("exercise")))


if __name__ == "__main__":
    app.run()
