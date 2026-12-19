from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///poems.db"

db = SQLAlchemy(app)

class Poem(db.Model):
    id =db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)
    body = db.Column(db.Text, nullable=False)
    date_written = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)









@app.route("/")
def home():
    return "Homepage works"
@app.route("/poetry/")
def poetry_list():
    poems = Poem.query.order_by(Poem.created_at.desc()).all()
    return render_template("poetry_list.html", poems=poems)
@app.route("/poetry/<slug>/")
def poem_detail(slug):
    poem = Poem.query.filter_by(slug=slug).first_or_404()
    return render_template("poem_detail.html", poem=poem)

if __name__ == "__main__":
    app.run(debug=True)