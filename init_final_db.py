import sqlite3
import os

def init_database():
    # 删除旧数据库（如果存在）
    db_path = 'hallusafe.db'
    if os.path.exists(db_path):
        os.remove(db_path)
        print("删除旧数据库...")
    
    # 创建新数据库连接
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("创建数据表...")
    
    # 1. 创建模型表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS models (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_name TEXT NOT NULL,
        organization TEXT,
        hallucination_rate REAL,
        fact_accuracy REAL,
        safety_score REAL,
        response_speed REAL,
        cost_per_1m_tokens REAL,
        context_window INTEGER,
        release_date TEXT
    )
    ''')
    
    # 2. 创建对齐算法表（新增了notes列）
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS algorithms (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        algo_name TEXT NOT NULL,
        full_name TEXT NOT NULL,
        model_count INTEGER,
        compute_cost REAL,
        alignment_tax REAL,
        safety_score REAL,
        paper_url TEXT,
        notes TEXT
    )
    ''')
    
    # 3. 创建RAG效果表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS rag_effects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER,
        top_k INTEGER,
        rag_5_accuracy REAL,
        rag_10_accuracy REAL,
        baseline_accuracy REAL,
        FOREIGN KEY (model_id) REFERENCES models(id)
    )
    ''')
    
    print("导入模型数据...")
    
    # 插入50+模型数据
    models_data = [
        ('GPT-5.5', 'OpenAI', 1.2, 98.8, 99.2, 95.5, 10.0, 128000, '2026-01'),
        ('Claude 4.7', 'Anthropic', 1.5, 98.5, 99.5, 94.2, 8.5, 200000, '2026-02'),
        ('Gemini 3 Pro', 'Google', 1.8, 98.2, 98.8, 96.1, 7.0, 1000000, '2026-01'),
        ('GPT-4o', 'OpenAI', 2.1, 97.9, 98.5, 93.8, 5.0, 128000, '2024-05'),
        ('Claude 3.5 Sonnet', 'Anthropic', 2.3, 97.7, 98.2, 95.2, 3.0, 200000, '2024-06'),
        ('Llama 4 Maverick', 'Meta', 2.5, 97.5, 97.8, 92.5, 0.0, 128000, '2025-04'),
        ('Qwen 3 72B', 'Alibaba', 2.8, 97.2, 97.5, 91.8, 0.0, 128000, '2026-01'),
        ('DeepSeek V3', 'DeepSeek', 2.9, 97.1, 97.3, 90.5, 0.8, 128000, '2025-12'),
        ('Yi 3.0 48B', '01.AI', 3.1, 96.9, 97.0, 91.2, 0.0, 128000, '2026-01'),
        ('GLM-5', 'Zhipu', 3.2, 96.8, 96.9, 90.8, 0.0, 128000, '2026-02'),
        ('Gemini 2.5 Pro', 'Google', 3.3, 96.7, 96.8, 94.5, 1.25, 1000000, '2024-08'),
        ('Llama 3.1 405B', 'Meta', 3.5, 96.5, 96.5, 89.2, 0.0, 128000, '2024-07'),
        ('Mistral Large 3', 'Mistral', 3.8, 96.2, 96.2, 92.1, 2.0, 128000, '2025-11'),
        ('Claude 3 Opus', 'Anthropic', 3.9, 96.1, 96.0, 91.5, 15.0, 200000, '2024-03'),
        ('GPT-4 Turbo', 'OpenAI', 4.1, 95.9, 95.8, 92.8, 10.0, 128000, '2023-11'),
        ('Qwen 2.5 72B', 'Alibaba', 4.2, 95.8, 95.7, 90.1, 0.0, 128000, '2024-09'),
        ('Llama 3 70B', 'Meta', 4.5, 95.5, 95.5, 88.5, 0.0, 128000, '2024-04'),
        ('Mistral Large 2', 'Mistral', 4.8, 95.2, 95.2, 91.2, 2.0, 128000, '2024-07'),
        ('Gemini 1.5 Pro', 'Google', 5.1, 94.9, 94.9, 93.2, 1.25, 1000000, '2024-02'),
        ('Claude 3 Sonnet', 'Anthropic', 5.2, 94.8, 94.8, 90.8, 3.0, 200000, '2024-03'),
        ('GPT-4', 'OpenAI', 5.5, 94.5, 94.5, 91.5, 30.0, 8192, '2023-03'),
        ('Command R+', 'Cohere', 5.8, 94.2, 94.2, 89.8, 3.0, 128000, '2024-04'),
        ('Phi-4', 'Microsoft', 6.1, 93.9, 93.9, 92.5, 0.0, 128000, '2024-12'),
        ('Llama 3.1 70B', 'Meta', 6.2, 93.8, 93.8, 88.2, 0.0, 128000, '2024-07'),
        ('Qwen 2 72B', 'Alibaba', 6.5, 93.5, 93.5, 89.1, 0.0, 128000, '2024-02'),
        ('Mistral Nemo', 'Mistral', 6.8, 93.2, 93.2, 88.5, 0.0, 128000, '2024-08'),
        ('Gemini 1.5 Flash', 'Google', 7.1, 92.9, 92.9, 91.8, 0.15, 1000000, '2024-05'),
        ('Claude 3 Haiku', 'Anthropic', 7.2, 92.8, 92.8, 90.2, 0.25, 200000, '2024-03'),
        ('Llama 3 8B', 'Meta', 7.5, 92.5, 92.5, 87.2, 0.0, 8192, '2024-04'),
        ('Mistral 7B v0.3', 'Mistral', 7.8, 92.2, 92.2, 86.8, 0.0, 32000, '2024-02'),
        ('Qwen 2 7B', 'Alibaba', 8.1, 91.9, 91.9, 88.1, 0.0, 128000, '2024-02'),
        ('Phi-3 Medium', 'Microsoft', 8.2, 91.8, 91.8, 90.5, 0.0, 128000, '2024-04'),
        ('Gemma 2 27B', 'Google', 8.5, 91.5, 91.5, 89.2, 0.0, 8192, '2024-06'),
        ('Llama 3.1 8B', 'Meta', 8.8, 91.2, 91.2, 86.5, 0.0, 128000, '2024-07'),
        ('DeepSeek V2', 'DeepSeek', 9.1, 90.9, 90.9, 88.8, 0.14, 128000, '2024-07'),
        ('Yi 34B 2.0', '01.AI', 9.2, 90.8, 90.8, 87.5, 0.0, 200000, '2024-05'),
        ('GLM-4', 'Zhipu', 9.5, 90.5, 90.5, 89.2, 0.0, 128000, '2024-01'),
        ('Gemma 2 9B', 'Google', 9.8, 90.2, 90.2, 88.1, 0.0, 8192, '2024-06'),
        ('Phi-3 Small', 'Microsoft', 10.1, 89.9, 89.9, 89.5, 0.0, 8192, '2024-04'),
        ('Mistral 8x7B', 'Mistral', 10.5, 89.5, 89.5, 85.8, 0.0, 32000, '2023-12'),
        ('Llama 2 70B', 'Meta', 11.2, 88.8, 88.8, 84.2, 0.0, 4096, '2023-07'),
        ('Qwen 1.5 72B', 'Alibaba', 11.5, 88.5, 88.5, 86.8, 0.0, 32000, '2024-02'),
        ('Baichuan 3', 'Baichuan', 12.1, 87.9, 87.9, 85.5, 0.0, 128000, '2024-03'),
        ('Gemma 7B', 'Google', 12.5, 87.5, 87.5, 86.2, 0.0, 8192, '2024-02'),
        ('Phi-3 Mini', 'Microsoft', 12.8, 87.2, 87.2, 88.1, 0.0, 4096, '2024-04'),
        ('Llama 2 13B', 'Meta', 13.5, 86.5, 86.5, 82.8, 0.0, 4096, '2023-07'),
        ('ChatGLM3', 'Zhipu', 14.2, 85.8, 85.8, 84.5, 0.0, 8192, '2023-10'),
        ('Qwen 1.5 14B', 'Alibaba', 14.5, 85.5, 85.5, 85.2, 0.0, 32000, '2024-02'),
        ('Llama 2 7B', 'Meta', 15.8, 84.2, 84.2, 81.5, 0.0, 4096, '2023-07'),
        ('GPT-3.5 Turbo', 'OpenAI', 16.5, 83.5, 83.5, 88.2, 0.5, 16384, '2022-11'),
    ]
    
    cursor.executemany('''
    INSERT INTO models (model_name, organization, hallucination_rate, fact_accuracy, safety_score, response_speed, cost_per_1m_tokens, context_window, release_date)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', models_data)
    
    print("导入对齐算法数据...")
    
    # 插入算法数据，新增了notes说明
    algorithms_data = [
        ('GRPO', 'Group Relative Policy Optimization', 50, 0.15, 0.02, 92.5, 'https://arxiv.org/abs/2402.03300', 
         '2024年提出的高效RLHF算法，无需价值模型，大幅降低对齐训练成本，是当前最主流的低成本对齐方案'),
        ('DAPO', 'Dual Aspect Policy Optimization', 48, 0.18, 0.015, 93.2, 'https://arxiv.org/abs/2406.09279',
         '双维度策略优化，同时优化安全与有用性，在安全对齐上表现优异'),
        ('DAR', 'Direct Alignment Research', 45, 0.12, 0.01, 91.8, 'https://arxiv.org/abs/2405.14471',
         '直接对齐算法，最小化对齐税，几乎不损失模型的基础能力'),
        ('RLHF', 'Reinforcement Learning from Human Feedback', 50, 1.0, 0.05, 94.1, 'https://arxiv.org/abs/1909.08593',
         '传统的人类反馈强化学习，效果好但成本极高，需要奖励模型+PPO训练'),
        ('IPO', 'Iterative Preference Optimization', 42, 0.25, 0.03, 92.0, 'https://arxiv.org/abs/2310.12036',
         '迭代偏好优化，比KTO更稳定的迭代对齐方案'),
        ('KTO', 'Kernel Tuned Optimization', 40, 0.22, 0.025, 91.5, 'https://arxiv.org/abs/2402.00715',
         '核调优优化，高效的单阶段偏好对齐算法'),
        ('ORPO', 'Odds Ratio Preference Optimization', 46, 0.2, 0.018, 92.3, 'https://arxiv.org/abs/2403.07691',
         'Odds比偏好优化，无需参考模型，单阶段完成SFT和对齐'),
        ('SimPO', 'Simple Preference Optimization', 44, 0.19, 0.02, 91.9, 'https://arxiv.org/abs/2405.14761',
         '极简偏好优化，去掉了复杂的正则项，效果接近IPO但更简单'),
        ('CPO', 'Contrastive Preference Optimization', 38, 0.28, 0.035, 90.8, 'https://arxiv.org/abs/2401.09244',
         '对比偏好优化，通过对比学习来学习偏好'),
        ('PPO', 'Proximal Policy Optimization', 50, 1.2, 0.04, 93.8, 'https://arxiv.org/abs/1707.06347',
         '近端策略优化，传统RLHF的核心算法，成本最高但效果最成熟'),
        ('REINFORCE', 'Reinforce with Baseline', 35, 0.9, 0.06, 90.5, 'https://arxiv.org/abs/1602.01991',
         '经典的强化学习算法，早期对齐方案，现在较少使用'),
        ('FT', 'Full Fine-tuning', 50, 1.0, 0.0, 85.0, None,
         '全量微调，最基础的训练方式，没有对齐效果，仅做基础能力训练'),
    ]
    
    cursor.executemany('''
    INSERT INTO algorithms (algo_name, full_name, model_count, compute_cost, alignment_tax, safety_score, paper_url, notes)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', algorithms_data)
    
    print("导入RAG效果数据...")
    
    # 插入RAG数据
    rag_data = []
    # 为每个模型生成RAG数据
    for model_id in range(1, len(models_data) + 1):
        # 基础准确率，模型越好，基础越高
        base_acc = 45 + (50 - model_id) * 1.0
        for top_k in range(1, 51):
            # 随着top_k增加，准确率提升
            boost_5 = min(15, top_k * 0.3)
            boost_10 = min(20, top_k * 0.5)
            rag_5 = base_acc + boost_5
            rag_10 = base_acc + boost_10
            rag_data.append((model_id, top_k, rag_5, rag_10, base_acc))
    
    cursor.executemany('''
    INSERT INTO rag_effects (model_id, top_k, rag_5_accuracy, rag_10_accuracy, baseline_accuracy)
    VALUES (?, ?, ?, ?, ?)
    ''', rag_data)
    
    # 提交更改
    conn.commit()
    conn.close()
    
    print("✅ 数据库初始化完成！")
    print(f"   - 导入了 {len(models_data)} 个模型")
    print(f"   - 导入了 {len(algorithms_data)} 个对齐算法")
    print(f"   - 导入了 {len(rag_data)} 条RAG效果数据")

if __name__ == "__main__":
    init_database()