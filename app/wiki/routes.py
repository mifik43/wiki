# app/wiki/routes.py
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from slugify import slugify
from app import db
from app.models.page import Page, PageRevision
from app.utils.decorators import permission_required
from . import bp

@bp.route('/')
def index():
    # Список всех страниц
    pages = Page.query.order_by(Page.title).all()
    return render_template('wiki/index.html', pages=pages)

@bp.route('/<path:slug>')
def view(slug):
    page = Page.query.filter_by(slug=slug).first_or_404()
    # Проверка права на чтение (можно реализовать более сложную логику, например,
    # публичные/приватные страницы)
    return render_template('wiki/view.html', page=page)

@bp.route('/create', methods=['GET', 'POST'])
@login_required
@permission_required('wiki_create')
def create():
    if request.method == 'POST':
        title = request.form['title']
        content = request.form['content']
        slug = slugify(title)
        # Убедимся, что slug уникален
        if Page.query.filter_by(slug=slug).first():
            slug = f"{slug}-{Page.query.count()+1}"
        page = Page(title=title, slug=slug, created_by=current_user)
        db.session.add(page)
        db.session.flush()  # получаем page.id
        revision = PageRevision(
            page_id=page.id,
            content=content,
            version=1,
            created_by=current_user,
            comment="Initial version"
        )
        db.session.add(revision)
        page.current_revision = revision
        db.session.commit()
        flash('Страница создана')
        return redirect(url_for('wiki.view', slug=page.slug))
    return render_template('wiki/edit.html', page=None)

@bp.route('/<path:slug>/edit', methods=['GET', 'POST'])
@login_required
@permission_required('wiki_edit')
def edit(slug):
    page = Page.query.filter_by(slug=slug).first_or_404()
    if request.method == 'POST':
        content = request.form['content']
        comment = request.form.get('comment', '')
        new_version = page.current_revision.version + 1
        revision = PageRevision(
            page_id=page.id,
            content=content,
            version=new_version,
            created_by=current_user,
            comment=comment
        )
        db.session.add(revision)
        page.current_revision = revision
        db.session.commit()
        flash('Страница обновлена')
        return redirect(url_for('wiki.view', slug=page.slug))
    return render_template('wiki/edit.html', page=page)

@bp.route('/<path:slug>/history')
def history(slug):
    page = Page.query.filter_by(slug=slug).first_or_404()
    revisions = page.revisions.all()
    return render_template('wiki/history.html', page=page, revisions=revisions)