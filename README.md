# Sales Data Query Application

A natural language interface for querying sales data using FastMCP, SQLite, and Marimo.

DEPRECATED: Replaced by sales-assistant-2

## State

- [ ] For testing purposes, we currently use SQLite as the DB
- [ ] Includes schema validation (which can be further tested)
- [ ] The presentation of SQL could be suppressed and only the output made visible

![alt text](misc/app_01.png)
![alt text](misc/app_02.png)
![alt text](misc/app_03.png)

## Setup

- Install dependencies
  ```bash
  pip install -r requirements.txt
  ```

-  Create `.env` file with your Gemini API key:
  ```bash
  cp .env.example .env
  # Edit .env and add your GOOGLE_API_KEY
  ```

- Initialize the database:
  ```bash
  python init_db.py
  ```

- Start the MCP server (in one terminal):
  ```bash
  python mcp_server.py
  ```

- Start the Marimo web interface (in terminal 2):
  ```bash
  marimo edit app.py
  ```

- Open your browser and navigate to the URL shown by Marimo (typically http://localhost:2718)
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
