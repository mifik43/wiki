# app/crm/routes.py
from flask import render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.crm import Client, Deal
from app.utils.decorators import permission_required
from . import bp

@bp.route('/clients')
@login_required
@permission_required('crm_read')
def clients():
    clients = Client.query.filter_by(owner_id=current_user.id).all()
    return render_template('crm/clients.html', clients=clients)

@bp.route('/clients/create', methods=['GET', 'POST'])
@login_required
@permission_required('crm_create')
def create_client():
    if request.method == 'POST':
        client = Client(
            name=request.form['name'],
            email=request.form['email'],
            phone=request.form['phone'],
            owner=current_user
        )
        db.session.add(client)
        db.session.commit()
        flash('Клиент добавлен')
        return redirect(url_for('crm.clients'))
    return render_template('crm/client_form.html')