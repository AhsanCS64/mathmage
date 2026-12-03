# Math Mage — Your Intelligent Math Assistant

A conversational math app built by **H. M. Ahsan Habib Kushal**. Ask in natural language, see the agent's real tool calls, and continue with follow-up questions.

## What it does

- Addition, sequential subtraction, multiplication, sequential division, powers, and real square roots.
- Multi-step questions can call several tools in one turn.
- A tool trace shows the exact tool names, arguments, and results from the agent execution. If the model skips a tool, the interface says so.
- Conversation history stays in the current browser session. **New conversation** clears it.

## From notebook to app

The completed notebook's final power exercise defines `calculate_power`, wraps it with `@tool` as `power_tool`, and passes it to `create_agent`. Those pieces remain in `tools.py` and `agent.py`. The notebook's decorated addition, sequential subtraction, multiplication, and division functions are also used. For subtraction, the decimal-capable version is used, rather than the later teaching example restricted to positive whole numbers. Square root is an additional tool for the app's example question. The agent returns `AIMessage` tool calls and `ToolMessage` results, which `agent.py` pairs by tool-call ID and `app.py` displays. No arithmetic answer is hardcoded in the UI.

The notebook's hosted model required credentials for a project you do not control. For a safe public deployment, the app uses Gemini 3.5 Flash-Lite on the Gemini Developer API. This changes only the chat model integration: **LangChain's `create_agent`, tool calling, the original math functions, and the agent invocation pattern remain intact**. You need your own API key; the app does not ship the notebook or credentials.

## Local setup

Use Python 3.12 or 3.13. On Windows, select the interpreter explicitly so Git Bash or PowerShell does not create an environment with a newer Python version. From this folder:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Create a free-tier Gemini API key in [Google AI Studio](https://aistudio.google.com/app/apikey). Set `GOOGLE_API_KEY` in `.env`. To ensure the public app cannot generate paid model charges, keep the API project on the **free tier without paid billing**. A free-tier project can still run out of requests; users will then see a quota error. Then:

```powershell
python -m streamlit run app.py
```

For Git Bash on Windows, use `py -3.13 -m venv .venv`, then `.venv/Scripts/python.exe -m pip install -r requirements.txt` and `.venv/Scripts/python.exe -m streamlit run app.py`. For macOS/Linux, use `python3 -m venv .venv`, `source .venv/bin/activate`, `cp .env.example .env`, and `python -m streamlit run app.py`. Keep `.env` private.

## Deploy on Streamlit Community Cloud

1. Create a GitHub repository containing **the files in this `mathmind-ai` folder**. Do not add your `.env` or the course notebook.
2. In Streamlit Community Cloud, create an app from the repository with `app.py` as the entry point and choose Python 3.12.
3. In the app's **Secrets** settings, add:

   ```toml
   GOOGLE_API_KEY = "your_real_api_key"
   APP_ACCESS_CODE = "your_private_showcase_code"
   ```

   `APP_ACCESS_CODE` is optional. Set it if you want only people you give the code to use your model quota. It is a simple showcase gate, not full account security. For a fully open demo, omit it; anyone who visits can consume the free quota. Never place either secret in GitHub.

4. Deploy and try a question. `requirements.txt` pins LangChain and the Gemini integration. Quotas and model availability can change, so verify the model is offered on your project's free tier in AI Studio before sharing the link.

## Notes on input behavior

The arithmetic parsers come from the notebook and expect clean numeric strings. The agent is instructed to convert words to digits, preserve order, and remove thousands separators before calling tools. The original power parser is unchanged: a direct `-2^3` string or very large power may not behave as you expect. The tool trace makes the input and computed output visible, so you can verify each operation. The square root tool supports real, nonnegative numbers only.
