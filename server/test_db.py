
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'server.settings')
import django
django.setup()
from myapp.models import User
from myapp.utils import md5value

# 打印所有用户
print("=== 数据库用户:")
for user in User.objects.all():
    print(f"用户: {user.username}, 密码hash: {user.password}, 角色: {user.role}")

print(f"\nadmin123的md5: {md5value('admin123')}")

# 测试登录验证
test_pwd = md5value('admin123')
found = User.objects.filter(username='admin123', password=test_pwd).first()
if found:
    print(f"\n用户存在，角色: {found.role}")
else:
    print("\nadmin123用户未找到或密码不匹配")
