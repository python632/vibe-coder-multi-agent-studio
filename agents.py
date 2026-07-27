import os
from openai import OpenAI
from dotenv import load_dotenv
import re

load_dotenv()

api_key = os.environ.get("MISTRAL_API_KEY") or "9uuYaEjjarPx2Fz8p8PqcaLv6i0tt9E2"
client = OpenAI(
    api_key=api_key,
    base_url="https://api.mistral.ai/v1"
)

MODEL_NAME = "mistral-small-latest"

def run_architect_agent(user_prompt, emit_callback):
    emit_callback("architect", f"Analyzing project '{user_prompt}' and designing clean domain architecture...")
    
    system_prompt = (
        "You are an expert Principal Software Architect. Given any project name or idea, design a complete, "
        "production-ready modular Flask application file structure using ONLY the 10 core files:\n"
        "1. app/__init__.py\n2. app/models.py\n3. app/routes.py\n4. app/static/style.css\n"
        "5. app/templates/base.html\n6. app/templates/index.html\n7. app/templates/records.html\n"
        "8. app/templates/add_record.html\n9. run.py\n10. requirements.txt\n\n"
        "CRITICAL ARCHITECTURE RULE FOR __init__.py: You MUST explicitly instruct in the blueprint that `app/__init__.py` "
        "must import models inside the app context BEFORE calling `db.create_all()`. Example:\n"
        "with app.app_context():\n    from app import models\n    db.create_all()"
    )
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        blueprint = response.choices[0].message.content
    except Exception as e:
        blueprint = f"Error generating blueprint: {str(e)}"
        
    emit_callback("architect", "Architecture blueprint generated successfully.")
    return blueprint


def run_coder_agent(blueprint, emit_callback):
    emit_callback("coder", "Writing fully custom code with mandatory model imports for database creation...")

    system_prompt = (
        "You are an expert Full-Stack Coder. Based on the software blueprint provided, write complete, "
        "production-ready code restricted STRICTLY to these 10 files using markdown headers **filepath** ```lang ... ```:\n"
        "- app/__init__.py\n- app/models.py\n- app/routes.py\n- app/static/style.css\n"
        "- app/templates/base.html\n- app/templates/index.html\n- app/templates/records.html\n- app/templates/add_record.html\n"
        "- run.py\n- requirements.txt\n\n"
        "MANDATORY DATABASE CODE IN `app/__init__.py`:\n"
        "You MUST include the model import inside the app context before creating tables, exactly like this:\n"
        "```python\n"
        "with app.app_context():\n"
        "    from app import models\n"
        "    db.create_all()\n"
        "```\n"
        "If you forget to import models before `db.create_all()`, SQLite will throw a 'no such table' operational error. "
        "Also ensure form input names match database attributes precisely, and use {{ url_for(...) }} for all Jinja2 links."
    )
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Blueprint:\n{blueprint}"}
            ],
            temperature=0.7
        )
        code_output = response.choices[0].message.content
    except Exception as e:
        code_output = f"Error generating code: {str(e)}"
        
    emit_callback("coder", "Custom domain code generation completed.")
    return code_output


def run_debugger_agent(code_output, emit_callback):
    emit_callback("debugger", "Verifying model imports and database table initialization in code...")
    
    system_prompt = (
        "You are a strict Code Reviewer and Debugger. Review the generated Flask code. "
        "Verify that `app/__init__.py` imports models inside `with app.app_context():` before `db.create_all()`. "
        "Ensure ONLY the exact 10 core files are present and all templates use {{ url_for(...) }}."
    )
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Code to review:\n{code_output}"}
            ],
            temperature=0.2
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error during debugging: {str(e)}"


def save_generated_project(project_name, code_text):
    safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', project_name.lower())
    safe_name = re.sub(r'_+', '_', safe_name).strip('_')[:30]
    
    if not safe_name:
        safe_name = "my_flask_project"
        
    folder_path = os.path.join("generated_projects", safe_name)
    os.makedirs(folder_path, exist_ok=True)
    
    allowed_files = {
        "app/__init__.py",
        "app/models.py",
        "app/routes.py",
        "app/static/style.css",
        "app/templates/base.html",
        "app/templates/index.html",
        "app/templates/records.html",
        "app/templates/add_record.html",
        "run.py",
        "requirements.txt"
    }
    
    saved_files = []
    files = re.findall(r'\*\*([a-zA-Z0-9_\-\./]+\.[a-zA-Z0-9]+)\*\*\s*```[a-zA-Z]*\n(.*?)\n```', code_text, re.DOTALL)
    
    if files:
        for filename, content in files:
            clean_filename = filename.strip()
            if clean_filename in allowed_files:
                file_path = os.path.join(folder_path, clean_filename)
                os.makedirs(os.path.dirname(file_path), exist_ok=True)
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                saved_files.append(clean_filename)
    
    run_py_path = os.path.join(folder_path, "run.py")
    if "run.py" not in saved_files:
        with open(run_py_path, 'w', encoding='utf-8') as f:
            f.write("from app import create_app\n\napp = create_app()\n\nif __name__ == '__main__':\n    app.run(debug=True)")
        saved_files.append("run.py")

    req_path = os.path.join(folder_path, "requirements.txt")
    if "requirements.txt" not in saved_files:
        with open(req_path, 'w', encoding='utf-8') as f:
            f.write("Flask==3.0.2\nFlask-SQLAlchemy==3.1.1\nFlask-Migrate==4.0.5\npython-dotenv==1.0.1")
        saved_files.append("requirements.txt")
        
    return folder_path, saved_files