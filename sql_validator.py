FORBIDDEN_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "TRUNCATE",
    "CREATE", "GRANT", "REVOKE", "EXEC", "EXECUTE", "PG_SLEEP",
    "VACUUM", "REINDEX", "COPY"
]

def is_query(sql_query: str) -> bool:
    """
    1. Query must start with SELECT or WITH Statement.
    2. Query must not contain any forbidden keywords.
    3. Query must contain semicolon at the end of the statement.
    """
    if not sql_query or not isinstance(sql_query, str):
        return False

    cleaned_query = sql_query.strip()

    if not cleaned_query.upper().startswith(("SELECT", "WITH")):
        return False

    if any(keyword in cleaned_query.upper() for keyword in FORBIDDEN_KEYWORDS):
        return False

    if not cleaned_query.endswith(";"):
        return False

    return True

if __name__ == "__main__":
    user_sql = input("Enter your SQL query: ")
    print(is_query(user_sql))