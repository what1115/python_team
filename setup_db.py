import pymysql
import sys

# 数据库配置
config = {
    'host': '127.0.0.1',
    'port': 3306,
    'user': 'root',
    'password': '123456',
    'charset': 'utf8mb4'
}

try:
    # 连接 MySQL
    conn = pymysql.connect(**config)
    cursor = conn.cursor()
    
    print("✅ MySQL 连接成功！")
    
    # 创建数据库
    cursor.execute("CREATE DATABASE IF NOT EXISTS python_team DEFAULT CHARSET utf8 COLLATE utf8_general_ci")
    print("✅ 数据库 python_team 创建成功")
    
    # 选择数据库
    cursor.execute("USE python_team")
    
    # 读取并执行 SQL 文件
    sql_file = "python_team.sql"
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # 执行 SQL 语句（按分号分割）
    statements = sql_content.split(';')
    for statement in statements:
        statement = statement.strip()
        if statement and not statement.startswith('--'):
            try:
                cursor.execute(statement)
            except Exception as e:
                print(f"⚠️  执行语句时跳过: {e}")
    
    conn.commit()
    print("✅ 数据库数据导入成功！")
    
    cursor.close()
    conn.close()
    print("\n🎉 数据库配置完成！")
    
except Exception as e:
    print(f"❌ 错误: {e}")
    sys.exit(1)
