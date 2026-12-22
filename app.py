import re
from flask import Flask, render_template, request, redirect, url_for, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from dotenv import load_dotenv
from functools import wraps
import nh3

load_dotenv()
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///poems.db"
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
db = SQLAlchemy(app)

class Poem(db.Model):
    id =db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    body = db.Column(db.Text, nullable=False)
    date_written = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


def make_slug(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")

ALLOWED_TAGS = {"p", "br", "em", "strong", "span"}
ALLOWED_ATTRS = {
    "p": {"class"},
    "span": {"class"},
}
def clean_body(html):
    html = nh3.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS)
    html = re.sub(r"(?:&nbsp;|\s)+</p>", "</p>", html)
    html = re.sub(r"<p>\s*</p>", "<p><br></p>", html)
    return html.strip()
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return wrapper

SECTIONS = [
    {
        "name": "Poetry",
        "description": "Cool poems, last time I checked",
        "endpoint": "poetry_list",
    },
]


@app.route("/")
def home():
    return render_template("home.html", sections=SECTIONS)
@app.route("/poetry/")
def poetry_list():
    poems = Poem.query.order_by(Poem.created_at.desc()).all()
    return render_template("poetry_list.html", poems=poems)
@app.route("/poetry/<slug>/")
def poem_detail(slug):
    poem = Poem.query.filter_by(slug=slug).first_or_404()
    return render_template("poem_detail.html", poem=poem)
@app.route("/admin/add", methods=["GET", "POST"])
@login_required
def add_poem():
    if request.method == "POST":
        title = request.form["title"].strip()
        body = clean_body(request.form["body"])
        slug = make_slug(title)

        if Poem.query.filter_by(slug=slug).first():
            return "A poem with that title already exists.", 400

        poem = Poem(title=title, slug=slug, body=body)
        db.session.add(poem)
        db.session.commit()
        return redirect(url_for("poem_detail", slug=slug))

    return render_template("add_poem.html")
@app.route("/admin/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["password"] == os.environ["ADMIN_PASSWORD"]:
            session["logged_in"] = True
            return redirect(url_for("add_poem"))
        return render_template("login.html", error="Wrong password."), 401

    return render_template("login.html", error=None)
@app.route("/admin/delete/<int:poem_id>", methods=["POST"])
@login_required
def delete_poem(poem_id):
    poem = db.get_or_404(Poem, poem_id)
    db.session.delete(poem)
    db.session.commit()
    return redirect(url_for("admin_poems"))
@app.route("/admin/poems")
@login_required
def admin_poems():
    poems = Poem.query.order_by(Poem.created_at.desc()).all()
    return render_template("admin_poems.html", poems=poems)

if __name__ == "__main__":
    app.run(debug=True)