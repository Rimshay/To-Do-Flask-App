from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from app.models import Task, db
from datetime import datetime

todo = Blueprint('todo', __name__)

@todo.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    if request.method == 'POST':
        content = request.form['content']
        if content.strip() == '':
            flash("Task cannot be empty!", "danger")
        else:
            task = Task(content=content, user_id=session['user_id'])
            db.session.add(task)
            db.session.commit()
            flash("Task added!", "success")
        return redirect(url_for('todo.dashboard'))

    tasks = Task.query.filter_by(user_id=session['user_id']).order_by(Task.date_created.desc()).all()
    return render_template('dashboard.html', tasks=tasks)

@todo.route('/complete/<int:id>')
def complete_task(id):
    task = Task.query.get_or_404(id)
    task.completed = not task.completed
    db.session.commit()
    return redirect(url_for('todo.dashboard'))

@todo.route('/delete/<int:id>')
def delete_task(id):
    task = Task.query.get_or_404(id)
    db.session.delete(task)
    db.session.commit()
    return redirect(url_for('todo.dashboard'))

@todo.route('/add', methods=['POST'])
def add_task():
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login'))

    content = request.form['content']
    if content:
        task = Task(content=content, user_id=user_id, date_created=datetime.utcnow(), completed=False)
        db.session.add(task)
        db.session.commit()
        flash("Task added!", "success")
    else:
        flash("Task content is required.", "danger")

    return redirect(url_for('todo.dashboard'))


@todo.route('/edit/<int:task_id>', methods=['GET', 'POST'])
def edit_task(task_id):
    user_id = session.get('user_id')
    if not user_id:
        return redirect(url_for('auth.login'))

    task = Task.query.filter_by(id=task_id, user_id=user_id).first()

    if not task:
        flash("Task not found or you don't have permission.", "danger")
        return redirect(url_for('todo.dashboard'))

    if request.method == 'POST':
        new_content = request.form.get('content')
        task.completed = 'completed' in request.form  # Checkbox
        if new_content:
            task.content = new_content
            db.session.commit()
            flash("Task updated successfully.", "success")
        else:
            flash("Content cannot be empty.", "danger")

        return redirect(url_for('todo.dashboard'))

    return render_template('edit_task.html', task=task)
