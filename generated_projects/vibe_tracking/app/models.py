from datetime import datetime
from app import db

class Vibe(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    mood = db.Column(db.String(50), nullable=False)
    notes = db.Column(db.Text)
    intensity = db.Column(db.Integer, nullable=False)  # Scale 1-10
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Vibe {self.id} - {self.mood}>'