import marimo

__generated_with = "0.18.4"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import os
    from pathlib import Path
    from dotenv import load_dotenv
    from google import genai
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client
    import asyncio
    import json
    import config

    env_path = Path(__file__).parent / '.env'
    print(f"[DEBUG] Loading .env from: {env_path}")
    print(f"[DEBUG] .env exists: {env_path.exists()}")
    load_dotenv(dotenv_path=env_path)

    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
      print("[ERROR] GOOGLE_API_KEY missing in .env file")
      print(f"[DEBUG] Current working directory: {os.getcwd()}")
      print(f"[DEBUG] All env vars starting with GOOGLE: {[k for k in os.environ.keys() if 'GOOGLE' in k]}")
    else:
      print(f"[DEBUG] API key loaded: {api_key[:10]}...")

    return (
        ClientSession,
        StdioServerParameters,
        api_key,
        asyncio,
        genai,
        mo,
        stdio_client,
    )


@app.cell
def _(mo):
    mo.md("""
    # 💼 Sales Data Query Assistant

    Ask questions about your sales data in natural language. The AI will generate SQL queries and return the results.

    **Example questions:**
    - What are the top 5 customers by revenue?
    - Show me all orders from the last 30 days
    - Which products are the best sellers?
    - What is the average order value?
    """)
    return


@app.cell
def _(mo):
    get_chat_history, set_chat_history = mo.state([])
    return get_chat_history, set_chat_history


@app.cell
def _(mo, set_chat_history):
    question_input = mo.ui.text_area(
      placeholder="Ask a question about your sales data...",
      full_width=True,
      rows=3
    )
    
    form = mo.ui.form(
      question_input,
      submit_button_label="Send",
      submit_button_tooltip="Submit your question"
    )

    clear_button = mo.ui.button(
      label="Clear Chat",
      on_click=lambda _: set_chat_history([]),
      kind="neutral"
    )

    mo.vstack([form, clear_button])
    return form, clear_button


@app.cell
def _(
    ClientSession,
    StdioServerParameters,
    api_key,
    asyncio,
    form,
    genai,
    get_chat_history,
    set_chat_history,
    stdio_client,
):
    async def query_with_mcp(question: str):
      try:
        print(f"[DEBUG] Starting query_with_mcp for question: {question}")
        server_params = StdioServerParameters(
          command="python",
          args=[config.MCP_SERVER_SCRIPT],
          env=None
        )
        print("[DEBUG] Server params created")

        async with stdio_client(server_params) as (read, write):
          print("[DEBUG] Connected to MCP server")
          async with ClientSession(read, write) as session:
            await session.initialize()
            print("[DEBUG] Session initialized")

            tools_list = await session.list_tools()
            print(f"[DEBUG] Found {len(tools_list.tools)} tools")

            from google.genai import types
            
            tools_for_gemini = []
            for tool in tools_list.tools:
              params_schema = {
                "type": "object",
                "properties": {},
                "required": []
              }

              if tool.inputSchema:
                schema = tool.inputSchema
                if "properties" in schema:
                  params_schema["properties"] = schema["properties"]
                if "required" in schema:
                  params_schema["required"] = schema["required"]

              function_declaration = types.FunctionDeclaration(
                name=tool.name,
                description=tool.description,
                parameters=params_schema
              )
              tools_for_gemini.append(function_declaration)
            
            print(f"[DEBUG] Converted {len(tools_for_gemini)} tools to Gemini format")

            if not api_key:
              return "Error: GOOGLE_API_KEY missing. Please add it to your .env file."
            
            print(f"[DEBUG] Creating Gemini client with API key: {api_key[:10]}...")
            client = genai.Client(api_key=api_key)
            print("[DEBUG] Gemini client created successfully")

            prompt = f"{config.SYSTEM_PROMPT}\n\nUser question: {question}"

            max_iterations = config.MAX_ITERATIONS
            iteration = 0
            history = []

            while iteration < max_iterations:
              if config.DEBUG_MODE:
                print(f"[DEBUG] Iteration {iteration + 1}/{max_iterations}")
              
              if iteration == 0:
                contents = prompt
              else:
                contents = history
              
              response = client.models.generate_content(
                model=config.GEMINI_MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                  tools=tools_for_gemini,
                  automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True)
                )
              )
              if config.DEBUG_MODE:
                print(f"[DEBUG] Response from Gemini")

              if not response.candidates or not response.candidates[0].content.parts:
                break

              part = response.candidates[0].content.parts[0]

              if hasattr(part, 'function_call') and part.function_call:
                function_call = part.function_call
                function_name = function_call.name
                function_args = dict(function_call.args) if function_call.args else {}
                print(f"[DEBUG] Function call: {function_name} with args: {function_args}")

                result = await session.call_tool(function_name, function_args)
                print(f"[DEBUG] Tool result received")

                tool_response = []
                for content in result.content:
                  if hasattr(content, 'text'):
                    tool_response.append(content.text)

                tool_response_text = "\n".join(tool_response)
                print(f"[DEBUG] Tool response: {tool_response_text[:100]}...")

                if iteration == 0:
                  history = [prompt]
                
                history.append(response.candidates[0].content)
                
                function_response_part = types.Part(
                  function_response=types.FunctionResponse(
                    name=function_name,
                    response={"result": tool_response_text}
                  )
                )
                history.append(types.Content(parts=[function_response_part], role="user"))

                iteration += 1
              else:
                final_text = part.text if hasattr(part, 'text') else "No response generated"
                print(f"[DEBUG] Final response: {final_text[:100]}...")
                return final_text

            print("[DEBUG] Maximum iterations reached")
            return "Maximum iterations reached without final response"

      except Exception as e:
        if config.DEBUG_MODE:
          print(f"[DEBUG] Exception occurred: {str(e)}")
          import traceback
          traceback.print_exc()
        
        error_msg = str(e)
        error_repr = repr(e)
        
        full_error = f"{error_msg} {error_repr}"
        
        if "503" in full_error or "UNAVAILABLE" in full_error or "overloaded" in full_error.lower():
          return "⚠️ **Service Temporarily Unavailable**\n\nThe Gemini API is currently overloaded. Please try again in a few minutes."
        elif "429" in full_error or "RESOURCE_EXHAUSTED" in full_error or "quota" in full_error.lower():
          return "⚠️ **API Quo Exceeded**\n\nYou've reached your API quo limit. Please check your usage at https://aistudio.google.com/apikey"
        elif "401" in full_error or "403" in full_error or "PERMISSION_DENIED" in full_error or "authentication" in full_error.lower():
          return "⚠️ **Authentication Error**\n\nYour API key may be invalid or expired. Please check your .env file."
        elif "404" in full_error or "NOT_FOUND" in full_error:
          return f"⚠️ **Model Missing**\n\nThe model '{config.GEMINI_MODEL}' isn't available. Please check the model name in config.py"
        else:
          short_msg = error_msg.split('\n')[0] if '\n' in error_msg else error_msg[:200]
          return f"❌ **Error**\n\n{short_msg}\n\nPlease check the console for more details."

    if form.value and form.value.strip():
      print("[DEBUG] Form submitted!")
      question = form.value.strip()
      if config.DEBUG_MODE:
        print(f"[DEBUG] Question: {question}")
      set_chat_history(get_chat_history() + [{"role": "user", "content": question}])
      if config.DEBUG_MODE:
        print(f"[DEBUG] Added user message to history. History length: {len(get_chat_history())}")
        
      if config.DEBUG_MODE:
        print("[DEBUG] Starting async query...")
      import nest_asyncio
      nest_asyncio.apply()
      answer = asyncio.run(query_with_mcp(question))
      if config.DEBUG_MODE:
        print(f"[DEBUG] Answer: {answer[:100]}...")
      
      set_chat_history(get_chat_history() + [{"role": "assistant", "content": answer}])
      if config.DEBUG_MODE:
        print(f"[DEBUG] Added assistant message to history. History length: {len(get_chat_history())}")
    else:
      if config.DEBUG_MODE:
        print("[DEBUG] Form unsubmitted. form.value=None")

    return


@app.cell
def _(get_chat_history, mo):
    if get_chat_history():
      chat_display = []
      for msg in get_chat_history():
        if msg["role"] == "user":
          chat_display.append(
            mo.md(f"**You:** {msg['content']}").callout(kind="neutral")
          )
        else:
          chat_display.append(
            mo.md(f"**Assistant:**\n\n{msg['content']}").callout(kind="success")
          )

      display = mo.vstack(chat_display, gap=2)
    else:
      display = mo.md("*No messages yet. Ask a question to get started!*").callout(kind="info")
    
    display
    return


if __name__ == "__main__":
    app.run()
