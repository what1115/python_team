
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'server.settings')
import django
django.setup()
from myapp.models import User
from myapp.utils import md5value

# 创建测试用户
pwd = md5value('123456')
try:
    user, created = User.objects.get_or_create(
        username='testuser',
        defaults={
            'password': pwd,
            'role': '2',  # 普通用户
            'status': '0'
        }
    )
    if created:
        print(f"✅ 测试用户创建成功: testuser / 123456")
    else:
        print(f"✅ 测试用户已存在: testuser / 123456")
except Exception as e:
    print(f"❌ 错误: {e}")

# 打印所有用户
print("\n=== 数据库所有用户:")
for u in User.objects.all():
    print(f"ID: {u.id}, 用户: {u.username}, 角色: {u.role}, 状态: {u.status}")
