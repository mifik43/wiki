from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from urllib.parse import urlparse
from app import db
from app.models.user import User
from . import bp

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user is None or not user.check_password(password):
            flash('Неверное имя пользователя или пароль')
            return redirect(url_for('auth.login'))
        login_user(user, remember=request.form.get('remember_me'))
        next_page = request.args.get('next')
        if not next_page or urlparse(next_page).netloc != '':
            next_page = url_for('index')
        return redirect(next_page)
    return render_template('auth/login.html')

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('index'))

@bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Пользователь с таким именем уже существует')
            return redirect(url_for('auth.register'))
        if User.query.filter_by(email=email).first():
            flash('Email уже используется')
            return redirect(url_for('auth.register'))
        user = User(username=username, email=email)
        user.set_password(password)
        # По умолчанию даём роль Reader (id=3 после seed)
        from app.models.user import Role
        reader_role = Role.query.filter_by(name='Reader').first()
        if reader_role:
            user.role = reader_role
        db.session.add(user)
        db.session.commit()
        flash('Регистрация успешна. Теперь вы можете войти.')
        return redirect(url_for('auth.login'))
    return render_template('auth/register.html')