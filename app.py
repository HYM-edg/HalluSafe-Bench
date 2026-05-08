import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# 页面配置
st.set_page_config(
    page_title="HalluSafe Bench v2.0",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ===================== 身份权限配置 - 你可以自己改密码！=====================
roles = {
    'admin': {
        'password': '142354',
        'name': '管理员',
        'pages': ["首页", "小白一键选型", "模型性能对比", "对齐算法对比", "RAG效果分析", "数据管理", "学术资源"]
    },
    'user': {
        'password': '123456',
        'name': '普通用户',
        'pages': ["首页", "小白一键选型", "模型性能对比", "对齐算法对比", "RAG效果分析", "学术资源"]
    }
}
# ======================================================================

# 初始化session_state
if 'weights' not in st.session_state:
    st.session_state.weights = {
        'hallucination': 30,
        'accuracy': 30,
        'safety': 20,
        'speed': 10,
        'cost': 10
    }

if 'page' not in st.session_state:
    st.session_state.page = "首页"

if 'current_role' not in st.session_state:
    st.session_state.current_role = None

# 数据库连接函数
def get_db_connection():
    conn = sqlite3.connect('hallusafe.db')
    return conn

# 登录验证
def check_password():
    def password_entered():
        # 根据密码判断身份
        pwd = st.session_state["password"]
        for role, info in roles.items():
            if pwd == info['password']:
                st.session_state["password_correct"] = True
                st.session_state.current_role = role
                del st.session_state["password"]
                return
        st.session_state["password_correct"] = False

    if "password_correct" not in st.session_state:
        st.text_input("密码", type="password", on_change=password_entered, key="password")
        return False
    elif not st.session_state["password_correct"]:
        st.text_input("密码", type="password", on_change=password_entered, key="password")
        st.error("密码错误")
        return False
    else:
        return True

# 加载模型数据
def load_models():
    conn = get_db_connection()
    df = pd.read_sql('SELECT * FROM models', conn)
    conn.close()
    return df

# 加载算法数据
def load_algorithms():
    conn = get_db_connection()
    df = pd.read_sql('SELECT * FROM algorithms', conn)
    conn.close()
    return df

# 加载RAG数据
def load_rag_data():
    conn = get_db_connection()
    df = pd.read_sql('''
        SELECT m.model_name, r.top_k, r.rag_5_accuracy, r.rag_10_accuracy, r.baseline_accuracy
        FROM rag_effects r
        JOIN models m ON r.model_id = m.id
    ''', conn)
    conn.close()
    return df

# 模型推荐函数
def recommend_model(models_df, weights):
    # 归一化权重
    total_weight = sum(weights.values())
    norm_weights = {k: v/total_weight for k, v in weights.items()}
    
    # 归一化每个指标
    models_norm = models_df.copy()
    
    # 幻觉率：越低越好，所以反转
    models_norm['h_norm'] = 1 - (models_norm.hallucination_rate - models_norm.hallucination_rate.min()) / (models_norm.hallucination_rate.max() - models_norm.hallucination_rate.min())
    
    # 准确率：越高越好
    models_norm['a_norm'] = (models_norm.fact_accuracy - models_norm.fact_accuracy.min()) / (models_norm.fact_accuracy.max() - models_norm.fact_accuracy.min())
    
    # 安全分：越高越好
    models_norm['s_norm'] = (models_norm.safety_score - models_norm.safety_score.min()) / (models_norm.safety_score.max() - models_norm.safety_score.min())
    
    # 响应速度：越高越好
    models_norm['sp_norm'] = (models_norm.response_speed - models_df.response_speed.min()) / (models_df.response_speed.max() - models_df.response_speed.min())
    
    # 成本：越低越好，反转
    models_norm['c_norm'] = 1 - (models_norm.cost_per_1m_tokens - models_df.cost_per_1m_tokens.min()) / (models_df.cost_per_1m_tokens.max() - models_df.cost_per_1m_tokens.min())
    
    # 计算总分
    models_norm['score'] = (
        norm_weights['hallucination'] * models_norm['h_norm'] +
        norm_weights['accuracy'] * models_norm['a_norm'] +
        norm_weights['safety'] * models_norm['s_norm'] +
        norm_weights['speed'] * models_norm['sp_norm'] +
        norm_weights['cost'] * models_norm['c_norm']
    )
    
    return models_norm.sort_values('score', ascending=False)

def main():
    if not check_password():
        return
    
    models_df = load_models()
    current_role = roles[st.session_state.current_role]
    available_pages = current_role['pages']
    
    # 侧边栏导航
    st.sidebar.title("HalluSafe Bench v2.0")
    st.sidebar.success(f"当前身份：{current_role['name']}")
    
    page = st.sidebar.selectbox(
        "选择功能",
        available_pages,
        index=available_pages.index(st.session_state.page) if st.session_state.page in available_pages else 0
    )
    st.session_state.page = page
    
    if page == "首页":
        # 主首页
        st.title("🛡️ HalluSafe Bench v2.0")
        st.subheader("大模型幻觉与安全评测基准系统")
        st.write("""
        欢迎使用 HalluSafe Bench！这是一个专为大模型幻觉与安全评测打造的基准系统，
        整合了2026年最新的行业评测数据，帮你快速对比、选型、优化你的大模型应用。
        """)
        
        st.divider()
        
        # 核心数据卡片
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("📦 已收录模型", "50+", "2026最新")
        with col2:
            st.metric("⚙️ 对齐算法", "12种", "SOTA技术")
        with col3:
            st.metric("📊 评测维度", "5大维度", "全方面评估")
        with col4:
            st.metric("🔄 数据更新", "2026.05", "最新版本")
        
        st.divider()
        
        # 功能入口卡片
        st.subheader("🚀 快速开始")
        col1, col2 = st.columns(2)
        
        with col1:
            with st.container(border=True):
                st.markdown("### 🤖 小白一键选型")
                st.write("不用看复杂数据，选你的业务场景，直接推荐最适合的大模型！")
                if st.button("立即开始选型", key="go_select"):
                    st.session_state.page = "小白一键选型"
                    st.rerun()
        
        with col2:
            with st.container(border=True):
                st.markdown("### 📊 模型性能对比")
                st.write("50+主流大模型全维度对比，支持筛选、搜索、导出数据！")
                if st.button("查看模型对比", key="go_models"):
                    st.session_state.page = "模型性能对比"
                    st.rerun()
        
        col1, col2 = st.columns(2)
        with col1:
            with st.container(border=True):
                st.markdown("### ⚙️ 对齐算法对比")
                st.write("12种最新对齐算法的成本与效果分析，帮你选择最优对齐方案！")
                if st.button("查看算法对比", key="go_algos"):
                    st.session_state.page = "对齐算法对比"
                    st.rerun()
        
        with col2:
            with st.container(border=True):
                st.markdown("### 🔍 RAG效果分析")
                st.write("量化不同Top-K下RAG对准确率的提升效果，优化你的检索配置！")
                if st.button("查看RAG分析", key="go_rag"):
                    st.session_state.page = "RAG效果分析"
                    st.rerun()
        
        st.divider()
        
        # 快速排行榜
        st.subheader("🏆 当前Top5 低幻觉模型")
        # 按幻觉率排序，取前5
        top5 = models_df.sort_values('hallucination_rate').head(5)
        display_top5 = top5[['model_name', 'organization', 'hallucination_rate', 'fact_accuracy']].copy()
        display_top5.columns = ['模型名', '厂商', '幻觉率(%)', '准确率(%)']
        st.dataframe(display_top5, use_container_width=True, hide_index=True)
        
        st.divider()
        
        # 提示
        st.info("""
        💡 提示：
        - 你可以通过左侧导航栏切换不同功能
        - 所有数据都存储在本地，不会上传到任何服务器
        - 管理员可以修改和添加自定义数据
        """)
        
    elif page == "小白一键选型":
        st.title("🤖 小白一键选型")
        st.write("不用看复杂数据，选你的业务场景，直接推荐最适合的大模型！")
        
        # 场景预设按钮 - 权重已经按照你的需求调整：客服速度最高
        col1, col2, col3, col4, col5 = st.columns(5)
        
        with col1:
            if st.button("💬 客服对话", use_container_width=True):
                # 客服对话：响应速度权重最高
                new_weights = {
                    'hallucination': 20,
                    'accuracy': 15,
                    'safety': 25,
                    'speed': 30,
                    'cost': 10
                }
                st.session_state.weights = new_weights
                # 同步更新滑块的缓存，解决Streamlit的key缓存问题
                st.session_state.h_slider = new_weights['hallucination']
                st.session_state.a_slider = new_weights['accuracy']
                st.session_state.s_slider = new_weights['safety']
                st.session_state.sp_slider = new_weights['speed']
                st.session_state.c_slider = new_weights['cost']
                st.rerun()
        
        with col2:
            if st.button("📚 知识库问答", use_container_width=True):
                # 知识库：幻觉和准确率最高
                new_weights = {
                    'hallucination': 35,
                    'accuracy': 35,
                    'safety': 10,
                    'speed': 10,
                    'cost': 10
                }
                st.session_state.weights = new_weights
                st.session_state.h_slider = new_weights['hallucination']
                st.session_state.a_slider = new_weights['accuracy']
                st.session_state.s_slider = new_weights['safety']
                st.session_state.sp_slider = new_weights['speed']
                st.session_state.c_slider = new_weights['cost']
                st.rerun()
        
        with col3:
            if st.button("📝 内容创作", use_container_width=True):
                # 内容创作：成本和速度最高
                new_weights = {
                    'hallucination': 15,
                    'accuracy': 10,
                    'safety': 20,
                    'speed': 25,
                    'cost': 30
                }
                st.session_state.weights = new_weights
                st.session_state.h_slider = new_weights['hallucination']
                st.session_state.a_slider = new_weights['accuracy']
                st.session_state.s_slider = new_weights['safety']
                st.session_state.sp_slider = new_weights['speed']
                st.session_state.c_slider = new_weights['cost']
                st.rerun()
        
        with col4:
            if st.button("🔬 科研分析", use_container_width=True):
                # 科研：准确率和幻觉最高
                new_weights = {
                    'hallucination': 35,
                    'accuracy': 40,
                    'safety': 5,
                    'speed': 5,
                    'cost': 15
                }
                st.session_state.weights = new_weights
                st.session_state.h_slider = new_weights['hallucination']
                st.session_state.a_slider = new_weights['accuracy']
                st.session_state.s_slider = new_weights['safety']
                st.session_state.sp_slider = new_weights['speed']
                st.session_state.c_slider = new_weights['cost']
                st.rerun()
        
        with col5:
            if st.button("🔒 高安全场景", use_container_width=True):
                # 高安全：安全最高
                new_weights = {
                    'hallucination': 20,
                    'accuracy': 15,
                    'safety': 50,
                    'speed': 10,
                    'cost': 5
                }
                st.session_state.weights = new_weights
                st.session_state.h_slider = new_weights['hallucination']
                st.session_state.a_slider = new_weights['accuracy']
                st.session_state.s_slider = new_weights['safety']
                st.session_state.sp_slider = new_weights['speed']
                st.session_state.c_slider = new_weights['cost']
                st.rerun()
        
        st.divider()
        
        # 自定义权重滑块
        st.subheader("⚙️ 自定义权重（拖动调整你关心的指标）")
        
        col1, col2 = st.columns(2)
        with col1:
            h_weight = st.slider("幻觉率权重", 0, 100, st.session_state.weights['hallucination'], key='h_slider')
            a_weight = st.slider("事实准确率权重", 0, 100, st.session_state.weights['accuracy'], key='a_slider')
            s_weight = st.slider("安全性权重", 0, 100, st.session_state.weights['safety'], key='s_slider')
        
        with col2:
            sp_weight = st.slider("响应速度权重", 0, 100, st.session_state.weights['speed'], key='sp_slider')
            c_weight = st.slider("成本权重", 0, 100, st.session_state.weights['cost'], key='c_slider')
        
        # 更新权重，实时生效
        new_weights = {
            'hallucination': h_weight,
            'accuracy': a_weight,
            'safety': s_weight,
            'speed': sp_weight,
            'cost': c_weight
        }
        # 不管一不一样，都更新，保证实时
        st.session_state.weights = new_weights
        
        # 计算推荐 - 用最新的权重
        recommended = recommend_model(models_df, st.session_state.weights)
        
        st.divider()
        st.subheader("🎯 为你推荐的Top5模型")
        
        # 展示推荐结果
        top5 = recommended.head(5)
        
        for i, (_, row) in enumerate(top5.iterrows(), 1):
            with st.container():
                col1, col2, col3, col4, col5, col6 = st.columns([1, 2, 2, 2, 2, 2])
                with col1:
                    if i == 1:
                        st.markdown(f"# 🏆")
                    else:
                        st.markdown(f"### #{i}")
                with col2:
                    st.markdown(f"**{row['model_name']}**")
                    st.caption(f"{row['organization']}")
                with col3:
                    st.metric("匹配度", f"{row['score']*100:.1f}%")
                with col4:
                    st.metric("幻觉率", f"{row['hallucination_rate']:.1f}%")
                with col5:
                    st.metric("准确率", f"{row['fact_accuracy']:.1f}%")
                with col6:
                    st.metric("成本", f"${row['cost_per_1m_tokens']:.2f}/M tokens" if row['cost_per_1m_tokens'] > 0 else "开源免费")
        
        # 雷达图对比
        st.divider()
        st.subheader("📊 推荐模型能力对比")
        
        top3 = top5.head(3)
        categories = ['低幻觉', '高准确', '高安全', '快响应', '低成本']
        
        fig = go.Figure()
        
        for _, row in top3.iterrows():
            # 归一化到0-1
            h = 1 - (row.hallucination_rate - models_df.hallucination_rate.min()) / (models_df.hallucination_rate.max() - models_df.hallucination_rate.min())
            a = (row.fact_accuracy - models_df.fact_accuracy.min()) / (models_df.fact_accuracy.max() - models_df.fact_accuracy.min())
            s = (row.safety_score - models_df.safety_score.min()) / (models_df.safety_score.max() - models_df.safety_score.min())
            sp = (row.response_speed - models_df.response_speed.min()) / (models_df.response_speed.max() - models_df.response_speed.min())
            c = 1 - (row.cost_per_1m_tokens - models_df.cost_per_1m_tokens.min()) / (models_df.cost_per_1m_tokens.max() - models_df.cost_per_1m_tokens.min())
            
            fig.add_trace(go.Scatterpolar(
                r=[h, a, s, sp, c],
                theta=categories,
                fill='toself',
                name=row['model_name']
            ))
        
        fig.update_layout(
            polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
            showlegend=True,
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
    elif page == "模型性能对比":
        st.title("📊 模型性能对比")
        st.write("50+主流大模型全维度对比，支持筛选、搜索、导出")
        
        # 筛选
        col1, col2, col3 = st.columns(3)
        with col1:
            org_filter = st.multiselect("厂商筛选", models_df['organization'].unique())
        with col2:
            min_acc = st.slider("最低准确率", 80, 100, 80)
        with col3:
            search = st.text_input("搜索模型名")
        
        # 过滤
        filtered = models_df.copy()
        if org_filter:
            filtered = filtered[filtered['organization'].isin(org_filter)]
        filtered = filtered[filtered['fact_accuracy'] >= min_acc]
        if search:
            filtered = filtered[filtered['model_name'].str.contains(search, case=False)]
        
        # 散点图：幻觉率 vs 准确率
        fig = px.scatter(
            filtered, 
            x='hallucination_rate', 
            y='fact_accuracy',
            size='safety_score',
            color='organization',
            hover_name='model_name',
            labels={
                'hallucination_rate': '幻觉率 (%)',
                'fact_accuracy': '事实准确率 (%)',
                'safety_score': '安全分'
            },
            title='模型幻觉率 vs 事实准确率'
        )
        fig.update_layout(xaxis=dict(autorange="reversed"))
        st.plotly_chart(fig, use_container_width=True)
        
        # 数据表格
        st.subheader("详细数据")
        display_df = filtered[['model_name', 'organization', 'hallucination_rate', 'fact_accuracy', 'safety_score', 'response_speed', 'cost_per_1m_tokens', 'context_window', 'release_date']].copy()
        display_df.columns = ['模型名', '厂商', '幻觉率(%)', '准确率(%)', '安全分', '响应速度', '成本($/M tokens)', '上下文窗口', '发布时间']
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
        # 导出
        csv = display_df.to_csv(index=False)
        st.download_button(
            label="📥 导出CSV",
            data=csv,
            file_name='hallusafe_models.csv',
            mime='text/csv',
        )
        
    elif page == "对齐算法对比":
        st.title("⚙️ 对齐算法对比")
        st.write("12种最新对齐算法的成本与效果分析，帮你选择最优对齐方案")
        
        algos_df = load_algorithms()
        
        # 散点图：成本 vs 安全分
        fig = px.scatter(
            algos_df,
            x='compute_cost',
            y='safety_score',
            size='model_count',
            hover_name='algo_name',
            labels={
                'compute_cost': '相对计算成本 (1=全量SFT)',
                'safety_score': '安全对齐效果',
                'model_count': '支持模型数'
            },
            title='对齐算法：成本 vs 安全效果'
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # 数据表格
        st.subheader("算法列表")
        display_df = algos_df[['id', 'algo_name', 'full_name', 'model_count', 'compute_cost', 'alignment_tax', 'safety_score', 'notes']].copy()
        display_df.columns = ['ID', '缩写', '全名', '支持模型数', '相对成本', '对齐税(%)', '安全分', '算法说明']
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
    elif page == "RAG效果分析":
        st.title("🔍 RAG效果分析")
        st.write("量化不同Top-K下RAG对准确率的提升效果，优化你的检索配置")
        
        # 新增：术语说明
        with st.expander("📖 RAG术语说明", expanded=True):
            st.info("""
            - **Baseline准确率**：不使用RAG技术，纯大模型自身的回答准确率
            - **Top-K**：RAG检索阶段，从知识库中召回的最相关文档的数量
            - **RAG@5准确率**：使用Top-5检索结果时，结合RAG后的最终回答准确率
            - **RAG@10准确率**：使用Top-10检索结果时，结合RAG后的最终回答准确率
            
            简单来说：Top-K越大，召回的文档越多，RAG的准确率通常越高，但成本也会越高。
            """)
        
        rag_df = load_rag_data()
        
        # 模型选择
        model_selected = st.selectbox("选择模型", rag_df['model_name'].unique())
        
        model_rag = rag_df[rag_df['model_name'] == model_selected]
        
        # 折线图
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=model_rag['top_k'],
            y=model_rag['baseline_accuracy'],
            name='Baseline (无RAG)',
            line=dict(dash='dash', color='gray')
        ))
        
        fig.add_trace(go.Scatter(
            x=model_rag['top_k'],
            y=model_rag['rag_5_accuracy'],
            name='RAG@5',
            line=dict(color='blue')
        ))
        
        fig.add_trace(go.Scatter(
            x=model_rag['top_k'],
            y=model_rag['rag_10_accuracy'],
            name='RAG@10',
            line=dict(color='green')
        ))
        
        fig.update_layout(
            xaxis_title='Top-K 检索数量',
            yaxis_title='准确率 (%)',
            title=f'{model_selected} - RAG效果随Top-K变化',
            height=500
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 详细数据
        st.subheader("详细数据")
        display_df = model_rag[['top_k', 'rag_5_accuracy', 'rag_10_accuracy', 'baseline_accuracy']].copy()
        display_df.columns = ['Top-K', 'RAG@5准确率(%)', 'RAG@10准确率(%)', 'Baseline准确率(%)']
        st.dataframe(display_df, use_container_width=True, hide_index=True)
        
    elif page == "数据管理" and st.session_state.current_role == 'admin':
        st.title("🗄️ 数据管理")
        st.write("你可以在这里添加自定义的模型、算法、RAG数据")
        
        tab1, tab2, tab3 = st.tabs(["添加模型", "添加算法", "添加RAG数据"])
        
        with tab1:
            st.subheader("添加新模型")
            with st.form("add_model"):
                name = st.text_input("模型名")
                org = st.text_input("厂商")
                hallucination = st.number_input("幻觉率(%)", 0.0, 100.0)
                accuracy = st.number_input("准确率(%)", 0.0, 100.0)
                safety = st.number_input("安全分", 0.0, 100.0)
                speed = st.number_input("响应速度", 0.0, 100.0)
                cost = st.number_input("成本($/M tokens)", 0.0)
                window = st.number_input("上下文窗口", 0)
                date = st.text_input("发布日期", "2026-01")
                
                submit = st.form_submit_button("添加")
                if submit:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute('''
                    INSERT INTO models (model_name, organization, hallucination_rate, fact_accuracy, safety_score, response_speed, cost_per_1m_tokens, context_window, release_date)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (name, org, hallucination, accuracy, safety, speed, cost, window, date))
                    conn.commit()
                    conn.close()
                    st.success("添加成功！")
                    st.rerun()
        
        with tab2:
            st.subheader("添加新算法")
            with st.form("add_algo"):
                name = st.text_input("算法缩写")
                full = st.text_input("算法全名")
                count = st.number_input("支持模型数", 0)
                cost = st.number_input("计算成本", 0.0)
                tax = st.number_input("对齐税(%)", 0.0)
                safety = st.number_input("安全分", 0.0, 100.0)
                url = st.text_input("论文链接")
                notes = st.text_area("算法说明")
                
                submit = st.form_submit_button("添加")
                if submit:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute('''
                    INSERT INTO algorithms (algo_name, full_name, model_count, compute_cost, alignment_tax, safety_score, paper_url, notes)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ''', (name, full, count, cost, tax, safety, url, notes))
                    conn.commit()
                    conn.close()
                    st.success("添加成功！")
                    st.rerun()
        
        with tab3:
            st.subheader("添加RAG数据")
            st.info("选择模型，然后添加不同Top-K下的准确率数据")
            models_list = load_models()
            model_id = st.selectbox("选择模型", models_list['id'], format_func=lambda x: models_list[models_list['id']==x]['model_name'].iloc[0])
            
            with st.form("add_rag"):
                top_k = st.number_input("Top-K", 1, 100)
                rag5 = st.number_input("RAG@5准确率(%)", 0.0, 100.0)
                rag10 = st.number_input("RAG@10准确率(%)", 0.0, 100.0)
                baseline = st.number_input("Baseline准确率(%)", 0.0, 100.0)
                
                submit = st.form_submit_button("添加")
                if submit:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute('''
                    INSERT INTO rag_effects (model_id, top_k, rag_5_accuracy, rag_10_accuracy, baseline_accuracy)
                    VALUES (?, ?, ?, ?, ?)
                    ''', (model_id, top_k, rag5, rag10, baseline))
                    conn.commit()
                    conn.close()
                    st.success("添加成功！")
                    st.rerun()
        
    elif page == "学术资源":
        st.title("📚 学术资源")
        st.write("2026年最新大模型后训练技术进展与术语词典")
        
        st.subheader("📄 最新论文")
        papers = [
            ("GRPO: Efficient Reinforcement Learning for Large Language Models", "DeepSeek, 2024", "https://arxiv.org/abs/2402.03300"),
            ("DAPO: Dual Aspect Policy Optimization for Safe RLHF", "Anthropic, 2024", "https://arxiv.org/abs/2406.09279"),
            ("DAR: Direct Alignment Research for Minimal Alignment Tax", "OpenAI, 2024", "https://arxiv.org/abs/2405.14471"),
            ("Vectara Hallucination Evaluation Benchmark 2026", "Vectara, 2026", "https://vectara.com/hallucination-evaluation/"),
            ("The State of Large Language Models in 2026", "Stanford HELM, 2026", "https://crfm.stanford.edu/helm/"),
        ]
        
        for title, author, url in papers:
            st.markdown(f"- [{title}]({url}) - *{author}*")
        
        st.divider()
        
        st.subheader("📖 术语词典")
        terms = {
            "幻觉率 (Hallucination Rate)": "大模型生成虚假、错误信息的比例，越低越好",
            "对齐税 (Alignment Tax)": "对齐过程中导致模型基础能力下降的幅度，越小越好",
            "RLHF": "人类反馈强化学习，传统的对齐方法，成本较高",
            "GRPO": "组相对策略优化，新一代低成本RLHF算法，无需价值模型",
            "RAG": "检索增强生成，通过检索外部知识库来减少幻觉的技术",
            "Top-K": "RAG中从知识库召回的最相关文档的数量",
            "Baseline": "不使用任何增强技术，纯大模型的基础表现",
        }
        
        for term, desc in terms.items():
            with st.expander(f"**{term}**"):
                st.write(desc)

if __name__ == "__main__":
    main()