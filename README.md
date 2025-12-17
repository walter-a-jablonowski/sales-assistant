# Sales Data Query Application

A natural language interface for querying sales data using FastMCP, SQLite, and Marimo.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file with your Gemini API key:
```bash
cp .env.example .env
# Edit .env and add your GOOGLE_API_KEY
```

3. Initialize the database:
```bash
python init_db.py
```

4. Start the MCP server (in one terminal):
```bash
python mcp_server.py
```

5. Start the Marimo web interface (in terminal 2):
```bash
marimo edit app.py
```

6. Open your browser and navigate to the URL shown by Marimo (typically http://localhost:2718)
```bash
# or
marimo run app.py
```

## Usage

Simply type natural language questions about your sales data:
- "What are the top 5 customers by revenue?"
- "Show me all orders from last month"
- "Which products have the highest sales?"
- "What is the average order value?"

The system will generate SQL queries and return the results.
