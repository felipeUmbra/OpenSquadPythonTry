import sys
import subprocess
import time
import os
import json
import re
import shutil

# 1. Basic check for Streamlit (Critical for the Web View itself)
try:
    import streamlit as st
except ImportError:
    print("Fatal Error: Streamlit is not installed. Please run: pip install streamlit")
    sys.exit(1)

# st.set_page_config MUST be the first Streamlit command called
st.set_page_config(page_title="OpenSquad AI Agents", page_icon="🤖")
st.title("🤖 OpenSquad Agent Workflow")
st.markdown("Create, manage, and orchestrate a collaborative squad of AI agents.")

# 2. Verification of other required dependencies
missing_deps = []
try:
    import requests
except ImportError:
    missing_deps.append("requests")

try:
    from anthropic import Anthropic
except ImportError:
    missing_deps.append("anthropic")

if missing_deps:
    st.error("### 📦 Missing Project Dependencies")
    st.write("The following Python libraries are required but missing from your environment:")
    st.code(f"pip install {' '.join(missing_deps)}")
    st.markdown("""
    **How to proceed:**
    1. Open your terminal (CMD, PowerShell, or Bash).
    2. Copy and paste the command above.
    3. Once installed, refresh this page or restart the app using `streamlit run test.py`.
    """)
    st.stop()

# Import validated libraries
import requests
from anthropic import Anthropic
import streamlit.components.v1 as components

# --- Persistence Helpers ---
STORAGE_DIR = "open_squad_storage"
AGENTS_FILE = os.path.join(STORAGE_DIR, "agents_info.json")
PROJECTS_DIR = os.path.join(STORAGE_DIR, "projects")

def get_animation_html(active_idx, is_walking, total):
    """Generates 16-bit style CSS animation for agent workflow."""
    if total <= 1:
        positions = [50]
    else:
        positions = [10 + (i * 80 / (total - 1)) for i in range(total)]
    
    start_left = positions[active_idx]
    end_left = positions[active_idx + 1] if is_walking and active_idx < total - 1 else start_left
    
    # Create desks with stationary agents
    desks_html = ""
    for i, p in enumerate(positions):
        is_active = (i == active_idx and not is_walking)
        monitor_class = "monitor active" if is_active else "monitor"
        working_class = "working" if is_active else ""
        thought_bubble = '<div class="thought">...</div>' if is_active else ""
        
        desks_html += f"""
        <div class="desk" style="left: {p}%;">
            <div class="{monitor_class}"></div>
            <div class="stationary-agent {working_class}">
                {thought_bubble}
                <div class="head"></div>
                <div class="body"></div>
            </div>
        </div>
        """

    # Messenger agent carries the folder during walking state
    messenger_html = ""
    if is_walking:
        messenger_html = f"""
        <div class="agent messenger" style="left: {start_left}%;">
            <div class="folder"></div>
            <div class="head"></div>
            <div class="body"></div>
        </div>
        """

    return f"""
    <div class="office">
        {desks_html}
        {messenger_html}
    </div>
    <style>
        .office {{ width: 100%; height: 100px; background: #1a1a1a; border-bottom: 4px solid #000; position: relative; image-rendering: pixelated; overflow: hidden; border-radius: 8px; }}
        .desk {{ position: absolute; bottom: 5px; width: 40px; height: 20px; background: #5d2e0a; border: 2px solid #000; }}
        .monitor {{ position: absolute; bottom: 20px; left: 10px; width: 18px; height: 12px; background: #333; border: 2px solid #000; }}
        .monitor.active {{ background: #00ff00; box-shadow: 0 0 8px #00ff00; }}
        
        .stationary-agent {{ position: absolute; bottom: 10px; left: 10px; width: 20px; }}
        .agent.messenger {{ position: absolute; bottom: 10px; width: 20px; z-index: 10; }}
        
        .head {{ width: 10px; height: 10px; background: #ffdbac; margin: 0 auto; border: 2px solid #000; }}
        .body {{ width: 14px; height: 16px; background: #3498db; margin: -2px auto; border: 2px solid #000; }}
        
        .working {{ animation: type 0.2s infinite; }}
        .thought {{ position: absolute; top: -25px; left: 50%; transform: translateX(-50%); background: white; border: 2px solid #000; border-radius: 50%; padding: 2px 4px; font-size: 8px; font-family: monospace; animation: float 1s infinite alternate; }}
        
        @keyframes type {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-2px); }} }}
        @keyframes float {{ from {{ transform: translateX(-50%) translateY(0); }} to {{ transform: translateX(-50%) translateY(-5px); }} }}
        
        .messenger {{ animation: move 1.5s steps(15) forwards, bob 0.3s infinite; }}
        @keyframes move {{ from {{ left: {start_left}%; }} to {{ left: {end_left}%; }} }}
        @keyframes bob {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-4px); }} }}
        
        .folder {{ position: absolute; top: 10px; left: 14px; width: 8px; height: 6px; background: #f1c40f; border: 1px solid #000; }}
    </style>
    """

def ensure_dirs():
    if not os.path.exists(STORAGE_DIR): os.makedirs(STORAGE_DIR)
    if not os.path.exists(PROJECTS_DIR): os.makedirs(PROJECTS_DIR)

def save_agents_to_disk(agents):
    ensure_dirs()
    with open(AGENTS_FILE, "w", encoding="utf-8") as f:
        json.dump(agents, f, indent=4)

def load_agents_from_disk():
    if os.path.exists(AGENTS_FILE):
        try:
            with open(AGENTS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception: return None
    return None

def save_project_to_disk(history, final):
    ensure_dirs()
    # Create folder name from first 15 chars of the first task
    raw_desc = history[0]['task'][:15]
    safe_desc = re.sub(r'[^a-zA-Z0-9]', '_', raw_desc).strip('_')
    folder_name = f"{safe_desc}_{time.strftime('%Y%m%d_%H%M%S')}"
    proj_path = os.path.join(PROJECTS_DIR, folder_name)
    os.makedirs(proj_path, exist_ok=True)

    with open(os.path.join(proj_path, "output.MD"), "w", encoding="utf-8") as f:
        f.write(f"# Project Workflow: {history[0]['task'][:50]}...\n\n")
        for step in history:
            f.write(f"## Agent: {step['agent']} ({step['model']})\n")
            f.write(f"**Task:** {step['task']}\n\n")
            f.write(f"{step['output']}\n\n---\n\n")

    with open(os.path.join(proj_path, "conclusion.MD"), "w", encoding="utf-8") as f:
        f.write(f"# Final Conclusion\n\n{final}")

    with open(os.path.join(proj_path, "metadata.json"), "w", encoding="utf-8") as f:
        json.dump({"timestamp": time.strftime("%Y-%m-%d %H:%M:%S"), "history": history, "final": final, "folder": folder_name}, f)

def load_projects_from_disk():
    projects = []
    if os.path.exists(PROJECTS_DIR):
        for folder in sorted(os.listdir(PROJECTS_DIR), reverse=True):
            meta_path = os.path.join(PROJECTS_DIR, folder, "metadata.json")
            if os.path.exists(meta_path):
                with open(meta_path, "r", encoding="utf-8") as f:
                    projects.append(json.load(f))
    return projects

# Initialize the Anthropic client to point to your local Ollama server.
client = Anthropic(
    base_url="http://localhost:11434",
    api_key="ollama" 
)

def get_ollama_models():
    """Fetch installed models from local Ollama instance via API."""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        if response.status_code == 200:
            return [m['name'] for m in response.json().get('models', [])]
    except Exception:
        pass
    return ["gemma4:e2b", "llama3", "mistral"] # Fallback models

class Agent:
    def __init__(self, name, role, goal, backstory, model, verbose=True):
        self.name = name
        self.role = role
        self.goal = goal
        self.backstory = backstory
        self.model = model
        self.verbose = verbose

    def perform_task(self, prompt, input_context=""):
        if self.verbose:
            st.write(f"🤖 **{self.name}** is processing (using `{self.model}`)...")
        
        # Context Handoff: Previous output is implicitly passed as context for the next task
        messages = [{"role": "user", "content": prompt}]
        if input_context:
            messages[0]["content"] = f"Previous Context:\n{input_context}\n\nYour Task:\n{prompt}"

        response = client.messages.create(
            model=self.model,
            max_tokens=1500,
            system=f"Role: {self.role}\nGoal: {self.goal}\nBackstory: {self.backstory}",
            messages=messages
        )
        
        # FIX: Iterate through all content blocks and extract only the 'text' type blocks
        # This safely ignores 'ThinkingBlock' or any other non-text artifacts.
        extracted_text = ""
        for block in response.content:
            if getattr(block, 'type', '') == 'text':
                extracted_text += block.text
                
        return extracted_text.strip()

class OpenSquad:
    def __init__(self, tasks):
        self.tasks = tasks

    def execute(self, animation_placeholder=None):
        st.info("🚀 OpenSquad initialized. Starting workflow...")
        context = ""
        run_history = []
        total = len(self.tasks)
        
        for i, (agent, task) in enumerate(self.tasks):
            if animation_placeholder:
                with animation_placeholder:
                    components.html(get_animation_html(i, False, total), height=110)
                
            with st.status(f"Task for {agent.name}", expanded=True) as status:
                # The result of the current task becomes the 'context' for the next agent
                context = agent.perform_task(task, context)
                status.update(label=f"✅ {agent.name} finished", state="complete", expanded=False)
            
            # Capture metadata and output for history
            run_history.append({
                "agent": agent.name,
                "model": agent.model,
                "task": task,
                "output": context
            })
            
            with st.expander(f"{agent.name} Output"):
                st.write(context)
            
            if i < total - 1:
                if animation_placeholder:
                    with animation_placeholder:
                        components.html(get_animation_html(i, True, total), height=110)
                time.sleep(1.5) # Time for the walk animation
            
        st.balloons()
        return context, run_history

def verify_ollama_connection():
    """Check if local Ollama server is accessible."""
    try:
        requests.get("http://localhost:11434", timeout=2)
        return True
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        return False

if not verify_ollama_connection():
    with st.status("🔌 Ollama not detected. Attempting to start the service...", expanded=True) as status:
        try:
            # Attempt to launch the Ollama server in the background
            if sys.platform == "win32":
                # Use CREATE_NO_WINDOW (0x08000000) to keep the terminal hidden
                subprocess.Popen(["ollama", "serve"], creationflags=0x08000000)
            else:
                subprocess.Popen(["ollama", "serve"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Wait for the service to initialize (usually takes a few seconds)
            time.sleep(5)
            
            if verify_ollama_connection():
                status.update(label="✅ Ollama service started successfully!", state="complete", expanded=False)
            else:
                status.update(label="❌ Failed to start Ollama automatically.", state="error")
                st.error("### 🔌 Ollama Connection Error")
                st.warning("Could not connect to the Ollama server. Please ensure the Ollama service is running manually.")
                st.stop()
        except Exception as e:
            st.error(f"### 🚀 Error launching Ollama: {e}")
            st.stop()

available_models = get_ollama_models()

# Initialize agents in session state if not present
if 'agents' not in st.session_state:
    saved_agents = load_agents_from_disk()
    st.session_state.agents = saved_agents if saved_agents else [
        {"name": "Research Analyst", "role": "Senior Research Analyst", "goal": "Provide highly accurate, data-driven insights.", "backstory": "You are an expert at sifting through academic papers and news to find hidden trends.", "model": "gemma4:e2b", "verbose": True},
        {"name": "Writer", "role": "Expert Tech Content Writer", "goal": "Write engaging, well-structured, and clear blog posts.", "backstory": "You excel at simplifying complex technical jargon for a general audience.", "model": "gemma4:e2b", "verbose": True}
    ]

if 'projects' not in st.session_state:
    st.session_state.projects = load_projects_from_disk()

# 1. Sidebar: Agent Management
with st.sidebar:
    st.header("📂 Menu")
    app_mode = st.selectbox("Select Option", ["Squad Workspace", "Projects History"])
    
    st.divider()
    st.header("️ Agent Management")
    
    # Create New Agent
    with st.expander("➕ Create New Agent"):
        with st.form("new_agent_form", clear_on_submit=True):
            new_name = st.text_input("Agent Name")
            new_backstory = st.text_area("Backstory")
            
            with st.expander("⚙️ Advanced Options"):
                new_role = st.text_input("Role")
                new_goal = st.text_area("Goal")
                new_verbose = st.checkbox("Verbose", value=True)
                new_model = st.selectbox("AI Model", options=available_models)
            
            if st.form_submit_button("Add to Squad"):
                if new_name:
                    st.session_state.agents.append({
                        "name": new_name, 
                        "role": new_role, 
                        "goal": new_goal, 
                        "backstory": new_backstory,
                        "model": new_model,
                        "verbose": new_verbose
                    })
                    save_agents_to_disk(st.session_state.agents)
                    st.rerun()

    st.divider()
    
    # Edit/Delete Agents
    st.subheader("Edit Squad Members")
    for i, agent_data in enumerate(st.session_state.agents):
        with st.expander(f"👤 {agent_data['name']}"):
            st.session_state.agents[i]['name'] = st.text_input("Name", value=agent_data['name'], key=f"edit_name_{i}")
            st.session_state.agents[i]['backstory'] = st.text_area("Backstory", value=agent_data.get('backstory', ''), key=f"edit_backstory_{i}")
            
            with st.expander("⚙️ Advanced Options"):
                st.session_state.agents[i]['role'] = st.text_input("Role", value=agent_data.get('role', ''), key=f"edit_role_{i}")
                st.session_state.agents[i]['goal'] = st.text_area("Goal", value=agent_data.get('goal', ''), key=f"edit_goal_{i}")
                st.session_state.agents[i]['verbose'] = st.checkbox("Verbose", value=agent_data.get('verbose', True), key=f"edit_verbose_{i}")
                
                current_model = agent_data.get('model', 'gemma4:e2b')
                model_options = available_models if current_model in available_models else [current_model] + available_models
                
                st.session_state.agents[i]['model'] = st.selectbox(
                    "AI Model", 
                    options=model_options, 
                    index=model_options.index(current_model),
                    key=f"edit_model_{i}"
                )
            
            # Auto-save changes on interaction
            save_agents_to_disk(st.session_state.agents)

            if st.button("🗑️ Remove Agent", key=f"remove_{i}"):
                st.session_state.agents.pop(i)
                save_agents_to_disk(st.session_state.agents)
                st.rerun()

# 2. Main Area: Selection and Execution
if app_mode == "Squad Workspace":
    st.subheader("🎯 Configure Workflow")
    # Placeholder for the 16-bit animation
    animation_placeholder = st.empty()

    all_agent_names = [ag['name'] for ag in st.session_state.agents]
    selected_names = st.multiselect(
        "Select agents to participate in this run (they will execute in this order):",
        options=all_agent_names,
        default=all_agent_names
    )

    pipeline = []
    if selected_names:
        st.info("Assign tasks to your selected agents. Each agent receives the output of the previous one as context.")
        for name in selected_names:
            agent_data = next(ag for ag in st.session_state.agents if ag['name'] == name)
            with st.container(border=True):
                st.write(f"### 🤖 {name}")
                st.caption(f"**Backstory:** {agent_data.get('backstory', 'N/A')}")
                with st.expander("Agent Settings"):
                    st.write(f"**Role:** {agent_data.get('role', 'N/A')}")
                    st.write(f"**Goal:** {agent_data.get('goal', 'N/A')}")
                    st.caption(f"**AI Model:** `{agent_data['model']}`")
                    st.caption(f"**Verbose:** {agent_data.get('verbose', True)}")
                task_val = st.text_area(f"What should {name} do?", key=f"task_input_{name}", placeholder="Enter task instructions here...")
                pipeline.append((Agent(name, agent_data.get('role', ''), agent_data.get('goal', ''), agent_data.get('backstory', ''), agent_data['model'], agent_data.get('verbose', True)), task_val))

        if st.button("🚀 Start Squad Workflow", type="primary", use_container_width=True):
            if not any(task.strip() for _, task in pipeline):
                st.error("Please provide at least one task instruction.")
            else:
                squad = OpenSquad(pipeline)
                final_result, full_history = squad.execute(animation_placeholder)
                
                # Store in Projects
                project_entry = {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "history": full_history,
                    "final": final_result
                }
                save_project_to_disk(full_history, final_result)
                # Refresh list from disk
                st.session_state.projects = load_projects_from_disk()

                st.divider()
                st.subheader("📝 FINAL WORKFLOW OUTPUT")
                st.markdown(final_result)
    else:
        st.warning("Please select at least one agent to begin, or create a new one in the sidebar.")

elif app_mode == "Projects History":
    st.subheader("📂 Completed Projects")
    if not st.session_state.projects:
        st.info("No projects have been completed in this session yet.")
    else:
        for idx, project in enumerate(st.session_state.projects):
            first_task = project['history'][0]['task'] if project.get('history') else "No Task"
            short_name = (first_task[:30] + '...') if len(first_task) > 30 else first_task
            
            with st.expander(f"{short_name} - {project['timestamp']}", expanded=(idx == 0)):
                st.markdown("### Agent Workflow Steps")
                for step in project['history']:
                    st.markdown(f"**Agent:** {step['agent']} (`{step['model']}`)")
                    st.caption(f"*Task:* {step['task']}")
                    st.info(step['output'])
                
                st.markdown("### Final Conclusion")
                st.success(project['final'])
                
                if st.button(f"🗑️ Delete Project Entry", key=f"del_proj_{idx}"):
                    folder_to_del = project.get('folder')
                    if folder_to_del:
                        path_to_del = os.path.join(PROJECTS_DIR, folder_to_del)
                        if os.path.exists(path_to_del): shutil.rmtree(path_to_del)
                    st.session_state.projects.pop(idx)
                    st.rerun()