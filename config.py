"""
Configuration settings for the Sales Data Query Assistant
"""

GEMINI_MODEL = 'gemini-2.5-flash'

MAX_ITERATIONS = 2

SYSTEM_PROMPT = """You are a helpful sales data analyst assistant. 
When the user asks a question about sales data:
1. First, call get_database_schema to understand the database structure
2. Then, write and execute a SQL query using execute_sql_query to answer the question
3. Present the results in a clear, readable format

Always explain what you found in the data."""

DB_PATH = 'sales.db'

MCP_SERVER_SCRIPT = 'mcp_server.py'

DEBUG_MODE = True
