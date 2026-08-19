import streamlit as st
import pandas as pd
import os
from dotenv import load_dotenv
from database import get_db_schema, execute_query, check_db, seed_database
from sql_validator import is_query
from agents import ask_agent

load_dotenv()

# Page configuration
st.set_page_config(
    page_title="SQL AI Agent & Database Studio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inject Custom Modern Dark Glassmorphism CSS
st.markdown("""
<style>
    /* Global Styles & Dark Theme Adjustments */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%);
        color: #f8fafc;
        font-family: 'Inter', system-ui, -apple-system, sans-serif;
    }
    
    /* Header Banner */
    .hero-banner {
        background: linear-gradient(90deg, rgba(99, 102, 241, 0.15) 0%, rgba(168, 85, 247, 0.15) 50%, rgba(236, 72, 153, 0.15) 100%);
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(12px);
        padding: 24px 32px;
        border-radius: 16px;
        margin-bottom: 24px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
    }
    .hero-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #818cf8, #c084fc, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .hero-subtitle {
        color: #94a3b8;
        font-size: 1.05rem;
        font-weight: 400;
    }
    
    /* Card Styles */
    .custom-card {
        background: rgba(30, 41, 59, 0.7);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 16px;
        backdrop-filter: blur(8px);
    }
    
    /* Badges */
    .badge-success {
        background-color: rgba(16, 185, 129, 0.2);
        color: #34d399;
        border: 1px solid rgba(16, 185, 129, 0.4);
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
    }
    .badge-warning {
        background-color: rgba(245, 158, 11, 0.2);
        color: #fbbf24;
        border: 1px solid rgba(245, 158, 11, 0.4);
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
    }
    .badge-danger {
        background-color: rgba(239, 68, 68, 0.2);
        color: #f87171;
        border: 1px solid rgba(239, 68, 68, 0.4);
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
    }
    
    /* Chat Message Custom Styling */
    .user-msg {
        background: rgba(99, 102, 241, 0.2);
        border: 1px solid rgba(99, 102, 241, 0.3);
        border-radius: 12px 12px 2px 12px;
        padding: 14px 18px;
        margin: 8px 0;
        color: #e2e8f0;
    }
    .agent-msg {
        background: rgba(30, 41, 59, 0.8);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px 12px 12px 2px;
        padding: 16px 20px;
        margin: 8px 0;
        color: #f1f5f9;
    }
    
    /* Button & Input Styling */
    .stButton>button {
        background: linear-gradient(90deg, #6366f1, #8b5cf6);
        color: white;
        font-weight: 600;
        border: none;
        border-radius: 8px;
        padding: 8px 20px;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background: linear-gradient(90deg, #4f46e5, #7c3aed);
        box-shadow: 0 4px 12px rgba(99, 102, 241, 0.4);
        transform: translateY(-1px);
    }
</style>
""", unsafe_allow_html=True)


# Initialize Session State
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "sample_prompt" not in st.session_state:
    st.session_state.sample_prompt = ""

# Sidebar Section
with st.sidebar:
    st.image("https://img.icons8.com/isometric-line/96/000000/sql.png", width=64)
    st.title("SQL AI Agent Studio")
    st.caption("Powered by LangChain, LangGraph & Groq")
    
    st.divider()
    
    # DB Status Check
    db_connected = check_db()
    if db_connected:
        st.markdown('<span class="badge-success">🟢 Connected to PostgreSQL</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="badge-danger">🔴 DB Connection Failed</span>', unsafe_allow_html=True)
        st.error("Please verify your DATABASE_URL in .env")

    st.divider()
    
    # Sample Quick Prompts
    st.subheader("💡 Quick Questions")
    sample_queries = [
        "Show me top 5 highest paid employees",
        "Which department has the largest budget?",
        "List all products with stock quantity less than 30",
        "Show total sales amount grouped by user",
        "List students with marks greater than 90"
    ]
    
    for q in sample_queries:
        if st.button(q, use_container_width=True):
            st.session_state.sample_prompt = q
            
    st.divider()
    
    # Schema Explorer in Sidebar
    st.subheader("🗄️ Database Schema")
    with st.expander("View Tables & Structure", expanded=True):
        schema_text = get_db_schema()
        st.code(schema_text, language="markdown")
        
    if st.button("🔄 Re-Seed Sample Database", use_container_width=True):
        with st.spinner("Seeding database tables..."):
            seed_database()
            st.success("Database successfully re-seeded!")
            st.rerun()

# Main Workspace Header
st.markdown("""
<div class="hero-banner">
    <div class="hero-title">⚡ Autonomous SQL AI Assistant</div>
    <div class="hero-subtitle">Ask questions in natural language. The AI agent analyzes your schema, constructs validated SQL queries, executes them securely, and summarizes the insights.</div>
</div>
""", unsafe_allow_html=True)

# Tabs
tab_chat, tab_studio, tab_schema = st.tabs(["💬 AI Chat Assistant", "💻 Direct SQL Studio", "📊 Schema & Table Inspector"])

# TAB 1: AI CHAT ASSISTANT
with tab_chat:
    # Display Chat History
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            st.markdown(f'<div class="user-msg"><b>👤 You:</b><br>{message["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="agent-msg"><b>🤖 SQL Agent:</b><br>{message["content"]}</div>', unsafe_allow_html=True)
            if message.get("sql"):
                st.caption("Generated SQL Query:")
                st.code(message["sql"], language="sql")
                if message.get("df") is not None and not message["df"].empty:
                    with st.expander("🔍 View Results Data Table", expanded=False):
                        st.dataframe(message["df"], use_container_width=True)

    # Chat Input Box
    input_default = st.session_state.sample_prompt
    st.session_state.sample_prompt = "" # reset after consuming
    
    user_query = st.chat_input("Ask a question about your database (e.g. 'Show top 5 employees by salary')...")
    
    # Handle sample query click or user input
    active_prompt = user_query if user_query else (input_default if input_default else None)
    
    if active_prompt:
        # Add User Message to History
        st.session_state.chat_history.append({"role": "user", "content": active_prompt})
        st.markdown(f'<div class="user-msg"><b>👤 You:</b><br>{active_prompt}</div>', unsafe_allow_html=True)
        
        with st.spinner("🤖 Agent analyzing schema and generating SQL query..."):
            try:
                res = ask_agent(active_prompt)
                
                answer = res["answer"]
                generated_sql = res["sql"]
                val_passed = res["validation_passed"]
                
                # If SQL query was generated, let's fetch dataframe for rich table UI
                df_result = None
                if generated_sql and val_passed:
                    query_res = execute_query(generated_sql)
                    if "columns" in query_res and "rows" in query_res:
                        df_result = pd.DataFrame(query_res["rows"], columns=query_res["columns"])
                
                # Display Agent Response
                st.markdown(f'<div class="agent-msg"><b>🤖 SQL Agent:</b><br>{answer}</div>', unsafe_allow_html=True)
                
                if generated_sql:
                    st.caption("Generated SQL Query:")
                    st.code(generated_sql, language="sql")
                    if val_passed:
                        st.markdown('<span class="badge-success">✅ SQL Safety Validated</span>', unsafe_allow_html=True)
                    else:
                        st.markdown('<span class="badge-danger">⚠️ Security Policy Violation</span>', unsafe_allow_html=True)
                        
                if df_result is not None and not df_result.empty:
                    with st.expander("🔍 View Raw Query Results", expanded=True):
                        st.dataframe(df_result, use_container_width=True)
                
                # Append to Session State
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": answer,
                    "sql": generated_sql,
                    "df": df_result
                })
                
            except Exception as err:
                st.error(f"An error occurred while processing query: {err}")

# TAB 2: DIRECT SQL STUDIO
with tab_studio:
    st.subheader("💻 SQL Query Playground")
    st.caption("Write and execute custom SELECT / WITH SQL queries directly with real-time security validation.")
    
    default_sql = "SELECT e.name, e.salary, d.name AS department, d.location\nFROM employees e\nJOIN departments d ON e.department_id = d.id\nORDER BY e.salary DESC;"
    custom_sql = st.text_area("Write SQL Query:", value=default_sql, height=140)
    
    col_btn, col_val = st.columns([1, 4])
    with col_btn:
        run_btn = st.button("🚀 Run Query", use_container_width=True)
        
    with col_val:
        if custom_sql:
            if is_query(custom_sql):
                st.markdown('<span class="badge-success">✅ Validated Read-Only Query</span>', unsafe_allow_html=True)
            else:
                st.markdown('<span class="badge-danger">⚠️ Invalid Query format or contains forbidden keyword (INSERT, UPDATE, DROP, etc.)</span>', unsafe_allow_html=True)

    if run_btn:
        if not is_query(custom_sql):
            st.error("SECURITY ERROR: Query rejected! Only read-only SELECT or WITH statements ending with a semicolon are allowed.")
        else:
            with st.spinner("Executing query..."):
                res = execute_query(custom_sql)
                if "error" in res:
                    st.error(f"Execution Failed: {res['error']}")
                else:
                    columns = res.get("columns", [])
                    rows = res.get("rows", [])
                    if not rows:
                        st.info("Query executed successfully. 0 rows returned.")
                    else:
                        df = pd.DataFrame(rows, columns=columns)
                        st.success(f"Successfully retrieved {len(df)} row(s).")
                        st.dataframe(df, use_container_width=True)
                        
                        # Download CSV
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name="query_results.csv",
                            mime="text/csv"
                        )

# TAB 3: SCHEMA & TABLE INSPECTOR
with tab_schema:
    st.subheader("📊 Database Tables Overview")
    
    tables = ["departments", "employees", "orders", "products", "students", "users"]
    selected_table = st.selectbox("Select Table to Inspect:", tables)
    
    if selected_table:
        query = f"SELECT * FROM {selected_table} LIMIT 50;"
        res = execute_query(query)
        if "columns" in res and "rows" in res:
            df = pd.DataFrame(res["rows"], columns=res["columns"])
            
            m1, m2 = st.columns(2)
            with m1:
                st.metric(label="Total Columns", value=len(res["columns"]))
            with m2:
                st.metric(label="Rows Previewed", value=len(df))
                
            st.dataframe(df, use_container_width=True)
        else:
            st.error(f"Could not load table {selected_table}")
