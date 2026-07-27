import os
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
from agents import run_architect_agent, run_coder_agent, run_debugger_agent, save_generated_project

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*")

@app.route('/')
def index():
    return render_template('index.html')

# WebSocket event to trigger the multi-agent workflow
@socketio.on('start_workflow')
def handle_workflow(data):
    user_prompt = data.get('prompt')
    
    if not user_prompt:
        emit('workflow_log', {'agent': 'System', 'message': 'Error: Prompt cannot be empty.'})
        return

    def send_log(agent_name, message):
        socketio.emit('workflow_log', {'agent': agent_name, 'message': message})

    try:
        # Step 1: Architect Agent
        blueprint = run_architect_agent(user_prompt, send_log)
        
        # Step 2: Coder Agent
        code = run_coder_agent(blueprint, send_log)
        
        # Step 3: Debugger Agent
        final_review = run_debugger_agent(code, send_log)
        
        # Step 4: Automatically Save Generated Files
        folder_path, saved_files = save_generated_project(user_prompt, code)
        if saved_files:
            send_log('System', f'Project files successfully saved in: {folder_path} (Files: {", ".join(saved_files)})')
        else:
            send_log('System', f'Project folder created at {folder_path}')

        # Final Output Emit
        socketio.emit('workflow_complete', {
            'blueprint': blueprint,
            'code': code,
            'review': final_review
        })
        
    except Exception as e:
        socketio.emit('workflow_log', {'agent': 'System', 'message': f'Error: {str(e)}'})

if __name__ == '__main__':
    socketio.run(app, debug=True, port=5000)