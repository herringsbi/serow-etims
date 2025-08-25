from etims.celery import app
from etims_auth.models import Role, Permission


@app.task(priority=3)
def update_admin_permissions_task():
    admin_roles = Role.objects.filter(
        name="Admin"
    )
    for admin_role in admin_roles:
        admin_role.permissions.clear()
        permissions = Permission.objects.all()
        admin_role.permissions.set([permission for permission in permissions])

        role_permissions = admin_role.permissions.all()
        admin_role.permission_list = [str(p.content_type.app_label) + "." + str(p.codename) for p in role_permissions]
        admin_role.save()
