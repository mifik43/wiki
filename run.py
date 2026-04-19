from app import create_app, db
from app.models.user import User, Role, Permission
from app.models.page import Page, PageRevision
from app.models.crm import Client, Deal

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Role': Role,
        'Permission': Permission,
        'Page': Page,
        'PageRevision': PageRevision,
        'Client': Client,
        'Deal': Deal
    }

if __name__ == '__main__':
    app.run(debug=True)