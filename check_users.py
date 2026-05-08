import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'server.settings')
django.setup()

from myapp.models import User

print("=== 数据库中的用户 ===\n")
users = User.objects.all()
for user in users:
    print(f"ID: {user.id}")
    print(f"用户名: {user.username}")
    print(f"密码: {user.password}")
    print(f"角色: {user.role}")
    print(f"状态: {user.status}")
    print(f"创建时间: {user.create_time}")
    print("-" * 40)
