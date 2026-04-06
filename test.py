import sys

# 1. Basic check for Streamlit (Critical for the Web View itself)
try:
    import streamlit as st
except ImportError:
    print("Fatal Error: Streamlit is not installed. Please run: pip install streamlit")
    sys.exit(1)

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
    st.set_page_config(page_title="Setup Required", page_icon="📦")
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

    def execute(self):
        st.info("🚀 OpenSquad initialized. Starting workflow...")
        context = ""
        
        for agent, task in self.tasks:
            with st.status(f"Task for {agent.name}", expanded=True) as status:
                # The result of the current task becomes the 'context' for the next agent
                context = agent.perform_task(task, context)
                status.update(label=f"✅ {agent.name} finished", state="complete", expanded=False)
            
            with st.expander(f"{agent.name} Output"):
                st.write(context)
            
        st.balloons()
        return context

if __name__ == "__main__":
    st.set_page_config(page_title="OpenSquad AI Agents", page_icon="🤖")
    st.title("🤖 OpenSquad Agent Workflow")
    st.markdown("Create, manage, and orchestrate a collaborative squad of AI agents.")

    # 3. Connection Verification: Check if local Ollama server is accessible
    try:
        requests.get("http://localhost:11434", timeout=2)
    except (requests.exceptions.ConnectionError, requests.exceptions.Timeout):
        st.error("### 🔌 Ollama Connection Error")
        st.warning("Could not connect to the Ollama server at `http://localhost:11434`. Please ensure the Ollama service is running.")

    available_models = get_ollama_models()

    # Initialize agents in session state if not present
    if 'agents' not in st.session_state:
        st.session_state.agents = [
            {"name": "Research Analyst", "role": "Senior Research Analyst", "goal": "Provide highly accurate, data-driven insights.", "backstory": "You are an expert at sifting through academic papers and news to find hidden trends.", "model": "gemma4:e2b", "verbose": True},
            {"name": "Writer", "role": "Expert Tech Content Writer", "goal": "Write engaging, well-structured, and clear blog posts.", "backstory": "You excel at simplifying complex technical jargon for a general audience.", "model": "gemma4:e2b", "verbose": True}
        ]

    # 1. Sidebar: Agent Management
    with st.sidebar:
        st.header("🕵️ Agent Management")
        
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
                    # Ensure current model is in the options list to prevent errors
                    model_options = available_models if current_model in available_models else [current_model] + available_models
                    
                    st.session_state.agents[i]['model'] = st.selectbox(
                        "AI Model", 
                        options=model_options, 
                        index=model_options.index(current_model),
                        key=f"edit_model_{i}"
                    )

                if st.button("🗑️ Remove Agent", key=f"remove_{i}"):
                    st.session_state.agents.pop(i)
                    st.rerun()

    # 2. Main Area: Selection and Execution
    st.subheader("🎯 Configure Workflow")
    
    all_agent_names = [ag['name'] for ag in st.session_state.agents]
    selected_names = st.multiselect(
        "Select agents to participate in this run (they will execute in this order):",
        options=all_agent_names,
        default=all_agent_names
    )

    # Build the task list for selected agents
    pipeline = []
    if selected_names:
        st.info("Assign tasks to your selected agents. Each agent receives the output of the previous one as context.")
        
        for name in selected_names:
            # Find the agent data from the list
            agent_data = next(ag for ag in st.session_state.agents if ag['name'] == name)
            
            # Display "Div" (container) for the agent task
            with st.container(border=True):
                st.write(f"### 🤖 {name}")
                st.caption(f"**Backstory:** {agent_data.get('backstory', 'N/A')}")
                
                with st.expander("Agent Settings"):
                    st.write(f"**Role:** {agent_data.get('role', 'N/A')}")
                    st.write(f"**Goal:** {agent_data.get('goal', 'N/A')}")
                    st.caption(f"**AI Model:** `{agent_data['model']}`")
                    st.caption(f"**Verbose:** {agent_data.get('verbose', True)}")
                
                task_val = st.text_area(
                    f"What should {name} do?",
                    key=f"task_input_{name}",
                    placeholder="Enter task instructions here..."
                )
                pipeline.append((
                    Agent(
                        name, 
                        agent_data.get('role', ''), 
                        agent_data.get('goal', ''), 
                        agent_data.get('backstory', ''),
                        agent_data['model'], 
                        agent_data.get('verbose', True)
                    ), 
                    task_val
                ))

        # Start Button
        if st.button("🚀 Start Squad Workflow", type="primary", use_container_width=True):
            if not any(task.strip() for _, task in pipeline):
                st.error("Please provide at least one task instruction.")
            else:
                squad = OpenSquad(pipeline)
                final_result = squad.execute()
                
                st.divider()
                st.subheader("📝 FINAL WORKFLOW OUTPUT")
                st.markdown(final_result)
    else:
        st.warning("Please select at least one agent to begin, or create a new one in the sidebar.")