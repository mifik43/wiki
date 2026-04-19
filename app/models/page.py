# app/models/page.py
from datetime import datetime
from app.models.user import db

class Page(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    slug = db.Column(db.String(200), unique=True, nullable=False)  # URL-путь
    current_revision_id = db.Column(db.Integer, db.ForeignKey('page_revision.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_by = db.relationship('User', foreign_keys=[created_by_id])

    # Отношение к текущей ревизии
    current_revision = db.relationship('PageRevision', foreign_keys=[current_revision_id], 
                                       post_update=True, lazy='joined')

    # Дополнительные поля для CRM: можно привязать к клиенту или сделке
    client_id = db.Column(db.Integer, db.ForeignKey('client.id'), nullable=True)

class PageRevision(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    page_id = db.Column(db.Integer, db.ForeignKey('page.id'), nullable=False)
    content = db.Column(db.Text)  # Markdown или HTML
    version = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    created_by = db.relationship('User')
    comment = db.Column(db.String(500))  # комментарий к изменению

    page = db.relationship('Page', backref=db.backref('revisions', lazy='dynamic', order_by='PageRevision.version.desc()'),
                           foreign_keys=[page_id])