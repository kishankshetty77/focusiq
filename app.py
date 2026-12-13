import os
from datetime import timedelta
from flask import Flask, render_template, request, redirect, url_for, session
from tasks import add_task, list_tasks, delete_task, edit_task
from storage import load_tasks, save_tasks
from ai_advisor import get_ai_advice

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-only-change-me")
app.permanent_session_lifetime = timedelta(days=365)

BOT_WORDS = ("bot", "whatsapp", "go-http-client", "facebookexternalhit", "preview")

@app.after_request
def log_usage(response):
    try:
        ua = request.headers.get("User-Agent", "").lower()
        if request.method != "HEAD" and not any(w in ua for w in BOT_WORDS):
            if request.endpoint in ("index", "add", "advise", "edit", "mark_done", "delete"):
                uid = session.get("uid", "none")[:6]
                print(f"USAGE uid={uid} action={request.endpoint}", flush=True)
    except Exception as e:
        print(f"usage logging failed: {e}", flush=True)
    return response

@app.route("/")
def index():
    tasks = list_tasks()
    edit_id = request.args.get("edit", type=int)
    return render_template("index.html", tasks=tasks, edit_id=edit_id)

@app.route("/edit/<int:number>", methods=["POST"])
def edit(number):
    name = request.form.get("task")
    if name:
        edit_task(number, name, request.form.get("deadline"),
                  request.form.get("estimate"), request.form.get("tags"))
    return redirect(url_for("index"))

@app.route("/add", methods=["POST"])
def add():
    task_name = request.form.get("task")
    deadline = request.form.get("deadline")
    estimate = request.form.get("estimate")
    tags = request.form.get("tags")
    if task_name:
        add_task(task_name, deadline, estimate, tags)
    return redirect(url_for("index"))

@app.route("/delete/<int:number>")
def delete(number):
    delete_task(number)
    return redirect(url_for("index"))

@app.route("/done/<int:number>")
def mark_done(number):
    tasks = load_tasks()
    if 1 <= number <= len(tasks):
        tasks[number - 1].done = True
        save_tasks(tasks)
    return redirect(url_for("index"))   

@app.route("/advise")
def advise():
    energy = request.args.get("energy", "medium")
    if energy not in ("low", "medium", "high"):
        energy = "medium"
    advice = get_ai_advice(energy)
    tasks = list_tasks()
    return render_template("index.html", tasks=tasks, advice=advice, energy=energy)

if __name__ == "__main__":
    app.run(debug=True)

 