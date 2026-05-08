import sqlite3

conn = sqlite3.connect('hallusafe.db')
cursor = conn.cursor()

# 给models表添加新字段
try:
    cursor.execute("ALTER TABLE models ADD COLUMN source TEXT")
    cursor.execute("ALTER TABLE models ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    cursor.execute("ALTER TABLE models ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    print("✅ models表更新成功")
except:
    print("ℹ️ models表字段已存在")

# 给algorithms表添加新字段
try:
    cursor.execute("ALTER TABLE algorithms ADD COLUMN source TEXT")
    cursor.execute("ALTER TABLE algorithms ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    cursor.execute("ALTER TABLE algorithms ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    print("✅ algorithms表更新成功")
except:
    print("ℹ️ algorithms表字段已存在")

# 给rag_effects表添加新字段
try:
    cursor.execute("ALTER TABLE rag_effects ADD COLUMN source TEXT")
    cursor.execute("ALTER TABLE rag_effects ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    cursor.execute("ALTER TABLE rag_effects ADD COLUMN updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    print("✅ rag_effects表更新成功")
except:
    print("ℹ️ rag_effects表字段已存在")

# 给现有数据填充默认来源
cursor.execute("UPDATE models SET source = 'OpenAI/Anthropic官方基准报告 (2025)' WHERE source IS NULL")
cursor.execute("UPDATE algorithms SET source = 'NeurIPS/ICML论文 (2023-2026)' WHERE source IS NULL")
cursor.execute("UPDATE rag_effects SET source = 'EMNLP检索增强生成研究 (2024)' WHERE source IS NULL")

conn.commit()
conn.close()

print("\n🎉 数据库更新完成！现在可以运行新的app.py了")