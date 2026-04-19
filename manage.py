import click
from flask.cli import with_appcontext
from app import create_app, db
from app.models.user import Role, Permission

app = create_app()

@click.command('init-roles')
@with_appcontext
def init_roles_command():
    """Инициализация ролей и разрешений в БД."""
    # Список разрешений
    permissions_data = {
        'wiki_create': 'Создание wiki-страниц',
        'wiki_edit': 'Редактирование wiki-страниц',
        'wiki_delete': 'Удаление wiki-страниц',
        'crm_read': 'Просмотр CRM',
        'crm_create': 'Создание записей CRM',
        'crm_edit': 'Редактирование записей CRM',
        'admin': 'Полный доступ'
    }

    # Создаём разрешения, если их нет
    for name in permissions_data:
        if not Permission.query.filter_by(name=name).first():
            db.session.add(Permission(name=name))

    # Роль Admin (все разрешения)
    admin_role = Role.query.filter_by(name='Admin').first()
    if not admin_role:
        admin_role = Role(name='Admin')
        admin_role.permissions = Permission.query.all()
        db.session.add(admin_role)

    # Роль Editor (создание/редактирование wiki, чтение CRM)
    editor_role = Role.query.filter_by(name='Editor').first()
    if not editor_role:
        editor_role = Role(name='Editor')
        editor_role.permissions = Permission.query.filter(
            Permission.name.in_(['wiki_create', 'wiki_edit', 'crm_read'])
        ).all()
        db.session.add(editor_role)

    # Роль Reader (только чтение CRM)
    reader_role = Role.query.filter_by(name='Reader').first()
    if not reader_role:
        reader_role = Role(name='Reader')
        reader_role.permissions = Permission.query.filter_by(name='crm_read').all()
        db.session.add(reader_role)

    db.session.commit()
    click.echo('Инициализация ролей завершена.')

# Регистрируем команду в приложении
app.cli.add_command(init_roles_command)

if __name__ == '__main__':
    app.run()