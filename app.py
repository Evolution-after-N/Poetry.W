from flask import Flask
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

if __name__ == "__main__":
    app.run(debug=True)