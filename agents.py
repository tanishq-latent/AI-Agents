import os
from dotenv import load_dotenv
from database import get_db_schema, execute_query
from sql_validator import is_query
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain_groq import ChatGroq

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL")

# 1. Define Langgraph Tools.
@tool
def fetch_schema() -> str:
    """
    Tool to fetch database schema including table names, columns, and data types.
    """
    return get_db_schema()

@tool
def run_sql_query(query: str) -> str:
    """
    Tool to validate and run a SQL SELECT query against the PostgreSQL database.
    Query must be a SELECT or WITH statement ending with a semicolon.
    """
    if not is_query(query):
        return "SECURITY ERROR: Invalid query format or forbidden keyword detected. Only SELECT or WITH queries ending with a semicolon are allowed."

    res = execute_query(query)
    if "error" in res:
        return f"Database Error: {res['error']}"

    columns = res.get("columns", [])
    rows = res.get("rows", [])

    if not rows:
        return "Query executed successfully, but no rows were returned."

    formatted_rows = [dict(zip(columns, row)) for row in rows]
    return str(formatted_rows)


# 2. List all the tools which agent will use.
tools = [fetch_schema, run_sql_query]

# 3. Function to initialize Langgraph agent.
def create_agent():
    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name=GROQ_MODEL,
        temperature=0.7
    )
    system_prompt = (
        "You are an expert SQL Assistant.\n"
        "1. First, use the fetch_schema tool to understand the table structure.\n"
        "2. Formulate a SELECT or WITH SQL query based on user questions.\n"
        "3. Always run run_sql_query tool to validate and run your query.\n"
        "4. Summarize the results clearly for the user."
    )

    agent = create_react_agent(
        model=llm,
        tools=tools,
        prompt=system_prompt
    )

    return agent

# 4. Wrapper function to run queries.
def ask_agent(user_question: str) -> dict:
    agent = create_agent()
    inputs = {"messages": [("user", user_question)]}
    response = agent.invoke(inputs)

    # Extract messages history.
    messages = response.get('messages', [])
    final_answer = messages[-1].content if messages else "No response generated."

    last_sql = None
    validation_passed = True
    tool_output = ""

    for msg in messages:
        if hasattr(msg, "tool_calls") and msg.tool_calls:
            for tc in msg.tool_calls:  # tc -> tool call
                if isinstance(tc, dict) and tc.get('name') == "run_sql_query":
                    last_sql = tc.get("args", {}).get("query")
                elif hasattr(tc, 'name') and getattr(tc, 'name') == "run_sql_query":
                    last_sql = getattr(tc, 'args', {}).get("query")

        if getattr(msg, "type", None) == "tool":
            tool_output += str(msg.content)
            if "SECURITY ERROR" in str(msg.content):
                validation_passed = False

    return {
        "answer": final_answer,
        "sql": last_sql,
        "validation_passed": validation_passed,
        "tool_output": tool_output
    }


# 5. CLI MODE
def cli():
    print("==========================================")
    print("        SQL AI AGENT CLI INTERFACE        ")
    print("==========================================")
    print("Ask any question about the database. Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_question = input("User Question > ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting CLI. Goodbye!")
            break

        if not user_question:
            continue

        if user_question.lower() in ["exit", "quit"]:
            print("Goodbye!")
            break

        print("\n[Agent Thinking...]")
        res = ask_agent(user_question)

        print("\n--- RESPONSE ---")
        print(res["answer"])

        if res["sql"]:
            print("\n--- GENERATED SQL QUERY ---")
            print(res["sql"])

        if not res["validation_passed"]:
            print("\n[WARNING]: Query validation failed security checks!")


if __name__ == "__main__":
    cli()















