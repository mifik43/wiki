Запуск
bash
export FLASK_APP=run.py
flask db init
flask db migrate -m "initial"
flask db upgrade
flask shell
>>> from app import db; from app.models import *; db.create_all()
>>> from manage import init_roles; init_roles()
flask run




Создание первого администратора
Через Flask shell:

python
flask shell
>>> from app.models.user import User, Role
>>> admin_role = Role.query.filter_by(name='Admin').first()
>>> user = User(username='admin', email='admin@example.com', role=admin_role)
>>> user.set_password('admin123')
>>> db.session.add(user)
>>> db.session.commit()