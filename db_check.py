import pymysql

# 连接数据库
conn = pymysql.connect(
    host='127.0.0.1',
    user='root',
    password='123456',
    database='python_team',
    charset='utf8mb4'
)

cursor = conn.cursor()

print("=== 检查用户表 ===")
cursor.execute("SHOW TABLES")
tables = cursor.fetchall()
print("表列表:", [t[0] for t in tables])

print("\n=== 用户表结构:")
cursor.execute("DESCRIBE b_user")
columns = cursor.fetchall()
for col in columns:
    print(col)

print("\n=== 用户数据:")
cursor.execute("SELECT id, username, password, role, status FROM b_user")
users = cursor.fetchall()
for user in users:
    print(f"ID: {user[0]}, 用户: {user[1]}, 密码: {user[2]}, 角色: {user[3]}, 状态: {user[4]}")

cursor.close()
conn.close()
