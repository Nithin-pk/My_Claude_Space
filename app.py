from functools import partial

from flask import Flask, redirect, render_template, request, url_for

from diagrams import DIAGRAMS
from exercises import (
    EXERCISES,
    EXERCISES_BY_ID,
    WORKOUT_PLAN,
    exercises_outside_plan,
    find_exercise,
    plan_entries,
    set_tracker,
    suggest_exercises,
    workout_slug,
)
from front_views import FRONT_VIEWS
from muscles import draw_muscles, muscle_names
from offline import offline_settings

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
        exercises_by_id=EXERCISES_BY_ID,
        workout_plan=WORKOUT_PLAN,
        more_exercises=exercises_outside_plan(),
        diagram=DIAGRAMS.get(exercise["id"]) if exercise else None,
        front=FRONT_VIEWS.get(exercise["id"]) if exercise else None,
        in_plan=plan_entries(exercise["id"]) if exercise else [],
        tracker=set_tracker(exercise, request.args.get("workout", "")) if exercise else None,
        workout_slug=workout_slug,
        muscles=partial(draw_muscles, exercise["id"]) if exercise else None,
        muscle_names=muscle_names(exercise["id"]) if exercise else None,
    )


@app.route("/offline")
def offline_page():
    """Shown by the installed app when a page isn't saved and there is no internet."""
    return render_template("offline.html")


@app.route("/service-worker.js")
def service_worker():
    # Served from the top level because it can only look after pages below its own address.
    script = render_template("service-worker.js", settings=offline_settings())
    return script, {"Content-Type": "text/javascript; charset=utf-8", "Cache-Control": "no-cache"}


@app.route("/gym")
def old_gym_url():
    """Keep links to the guide's previous address working."""
    return redirect(url_for("gym", exercise=request.args.get("exercise")))


if __name__ == "__main__":
    app.run()
