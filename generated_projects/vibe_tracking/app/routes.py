from flask import Blueprint, render_template, request, redirect, url_for
from app import db
from app.models import Vibe

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    vibes = Vibe.query.order_by(Vibe.created_at.desc()).limit(3).all()
    return render_template('index.html', vibes=vibes)

@main_bp.route('/records')
def records():
    vibes = Vibe.query.order_by(Vibe.created_at.desc()).all()
    return render_template('records.html', vibes=vibes)

@main_bp.route('/add-record', methods=['GET', 'POST'])
def add_record():
    if request.method == 'POST':
        mood = request.form['mood']
        notes = request.form['notes']
        intensity = int(request.form['intensity'])

        new_vibe = Vibe(mood=mood, notes=notes, intensity=intensity)
        db.session.add(new_vibe)
        db.session.commit()

        return redirect(url_for('main.records'))

    return render_template('add_record.html')