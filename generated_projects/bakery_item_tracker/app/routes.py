from flask import Blueprint, render_template, request, redirect, url_for, flash
from app import db
from app.models import BakeryItem

main = Blueprint('main', __name__)

@main.route('/')
def index():
    items = BakeryItem.query.order_by(BakeryItem.name).all()
    return render_template('index.html', items=items)

@main.route('/records')
def records():
    items = BakeryItem.query.order_by(BakeryItem.type, BakeryItem.name).all()
    return render_template('records.html', items=items)

@main.route('/add', methods=['GET', 'POST'])
def add_record():
    if request.method == 'POST':
        new_item = BakeryItem(
            name=request.form['name'],
            type=request.form['type'],
            quantity=int(request.form['quantity']),
            price=float(request.form['price']),
            description=request.form.get('description', '')
        )
        db.session.add(new_item)
        db.session.commit()
        flash('New bakery item added successfully!', 'success')
        return redirect(url_for('main.index'))

    return render_template('add_record.html')

@main.route('/update/<int:id>', methods=['POST'])
def update_record(id):
    item = BakeryItem.query.get_or_404(id)
    item.quantity = int(request.form['quantity'])
    item.price = float(request.form['price'])
    db.session.commit()
    flash('Item updated successfully!', 'success')
    return redirect(url_for('main.records'))

@main.route('/delete/<int:id>')
def delete_record(id):
    item = BakeryItem.query.get_or_404(id)
    db.session.delete(item)
    db.session.commit()
    flash('Item deleted successfully!', 'warning')
    return redirect(url_for('main.records'))