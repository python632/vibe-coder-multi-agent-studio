from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import Routine
from datetime import datetime

main = Blueprint('main', __name__)

@main.route('/')
def index():
    return render_template('index.html')

@main.route('/records')
def records():
    routines = Routine.query.order_by(Routine.date.desc()).all()
    return render_template('records.html', routines=routines)

@main.route('/add_record', methods=['GET', 'POST'])
def add_record():
    if request.method == 'POST':
        activity = request.form['activity']
        start_time = datetime.strptime(request.form['start_time'], '%H:%M').time()
        end_time = datetime.strptime(request.form['end_time'], '%H:%M').time()
        date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        notes = request.form['notes']

        new_routine = Routine(
            activity=activity,
            start_time=start_time,
            end_time=end_time,
            date=date,
            notes=notes
        )

        db.session.add(new_routine)
        db.session.commit()
        flash('Routine added successfully!', 'success')
        return redirect(url_for('main.records'))

    return render_template('add_record.html')

@main.route('/delete/<int:id>')
def delete(id):
    routine = Routine.query.get_or_404(id)
    db.session.delete(routine)
    db.session.commit()
    flash('Routine deleted successfully!', 'success')
    return redirect(url_for('main.records'))