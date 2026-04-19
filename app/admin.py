from flask import redirect, url_for, request
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from flask_login import current_user
from werkzeug.security import generate_password_hash
from wtforms import PasswordField

from app import db
from app.models.user import User, Role, Permission
from app.models.page import Page, PageRevision
from app.models.crm import Client, Deal


class AdminMixin:
    def is_accessible(self):
        return current_user.is_authenticated and current_user.has_permission('admin')

    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('auth.login', next=request.url))


class MyAdminIndexView(AdminMixin, AdminIndexView):
    @expose('/')
    def index(self):
        user_count = User.query.count()
        page_count = Page.query.count()
        client_count = Client.query.count()
        return self.render('admin/index.html',
                           user_count=user_count,
                           page_count=page_count,
                           client_count=client_count)


class UserAdmin(AdminMixin, ModelView):
    column_list = ('id', 'username', 'email', 'role', 'created_at')
    column_searchable_list = ('username', 'email')
    column_filters = ('role',)
    form_columns = ('username', 'email', 'role', 'password')
    form_extra_fields = {
        'password': PasswordField('Пароль')
    }
    column_exclude_list = ('password_hash',)

    def on_model_change(self, form, model, is_created):
        if form.password.data:
            model.password_hash = generate_password_hash(form.password.data)


class RoleAdmin(AdminMixin, ModelView):
    column_list = ('id', 'name', 'permissions')
    form_columns = ('name', 'permissions')


class PermissionAdmin(AdminMixin, ModelView):
    column_list = ('id', 'name')


class PageAdmin(AdminMixin, ModelView):
    column_list = ('id', 'title', 'slug', 'created_by', 'updated_at')
    column_searchable_list = ('title', 'slug')
    column_filters = ('created_by',)
    form_columns = ('title', 'slug', 'created_by', 'current_revision')


class PageRevisionAdmin(AdminMixin, ModelView):
    column_list = ('id', 'page', 'version', 'created_by', 'created_at')
    column_filters = ('page', 'created_by')


class ClientAdmin(AdminMixin, ModelView):
    column_list = ('id', 'name', 'email', 'phone', 'owner', 'created_at')
    column_searchable_list = ('name', 'email')
    column_filters = ('owner',)
    form_columns = ('name', 'email', 'phone', 'owner')


class DealAdmin(AdminMixin, ModelView):
    column_list = ('id', 'title', 'amount', 'stage', 'client', 'created_by')
    column_filters = ('stage', 'client')
    form_columns = ('title', 'amount', 'stage', 'client', 'created_by')


def init_admin(app):
    # Убираем template_mode, используем стандартный Bootstrap 3
    admin = Admin(
        app,
        name='WikiCRM Admin',
        index_view=MyAdminIndexView(name='Панель управления', url='/admin')
        # base_template можно не указывать, если не нужно переопределять
    )

    admin.add_view(UserAdmin(User, db.session, name='Пользователи', category='Аутентификация'))
    admin.add_view(RoleAdmin(Role, db.session, name='Роли', category='Аутентификация'))
    admin.add_view(PermissionAdmin(Permission, db.session, name='Разрешения', category='Аутентификация'))

    admin.add_view(PageAdmin(Page, db.session, name='Страницы Wiki', category='Wiki'))
    admin.add_view(PageRevisionAdmin(PageRevision, db.session, name='Ревизии страниц', category='Wiki'))

    admin.add_view(ClientAdmin(Client, db.session, name='Клиенты', category='CRM'))
    admin.add_view(DealAdmin(Deal, db.session, name='Сделки', category='CRM'))

    return admin