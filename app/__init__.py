from flask import Flask, redirect, url_for, render_template
from flask_login import LoginManager, AnonymousUserMixin
from flask_migrate import Migrate
import markdown
from config import Config
from app.models import db, User

class AnonymousUser(AnonymousUserMixin):
    def has_permission(self, permission_name):
        return False

login_manager = LoginManager()
login_manager.anonymous_user = AnonymousUser
migrate = Migrate()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    login_manager.login_view = 'auth.login'

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.template_filter('markdown')
    def markdown_filter(text):
        return markdown.markdown(text, extensions=['fenced_code', 'tables'])

    # Регистрация Blueprint'ов
    from app.auth import bp as auth_bp
    app.register_blueprint(auth_bp, url_prefix='/auth')

    from app.wiki import bp as wiki_bp
    app.register_blueprint(wiki_bp, url_prefix='/wiki')

    from app.crm import bp as crm_bp
    app.register_blueprint(crm_bp, url_prefix='/crm')

    # Инициализация админки
    from app.admin import init_admin
    init_admin(app)

    # Главная страница
    @app.route('/')
    def index():
        return redirect(url_for('wiki.index'))

    # Обработчики ошибок
    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

    # CLI команда
    from app.commands import init_roles_command
    app.cli.add_command(init_roles_command)

    return app