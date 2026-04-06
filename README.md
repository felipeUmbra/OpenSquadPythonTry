# 🤖 OpenSquad Agent Workflow

OpenSquad is an interactive, web-based orchestration platform for AI agents. Built with **Streamlit** and powered by **Ollama**, it allows users to define a squad of specialized agents, assign them sequential tasks, and watch them collaborate by passing context from one to another.

## ✨ Features

*   **Interactive Web UI:** Manage your entire agent squad through a clean Streamlit interface.
*   **Dynamic Agent Management:** Add, edit, or remove agents on the fly.
*   **Advanced Agent Configuration:** Define specific **Roles**, **Goals**, and **Backstories** for every agent to fine-tune their behavior.
*   **Multi-Model Support:** Assign different local LLMs (via Ollama) to different agents in the same workflow.
*   **Sequential Intelligence:** Each agent implicitly receives the output of the previous agent as context, allowing for complex, multi-step reasoning.
*   **Dependency Protection:** Built-in checks ensure your environment and Ollama server are correctly configured before starting.

## 🚀 Getting Started

### Prerequisites

1.  **Python 3.8+**
2.  **Ollama:** Download and install from [ollama.com](https://ollama.com/).
3.  **Local Models:** Ensure you have at least one model pulled (e.g., `ollama pull gemma4:e2b` or `ollama pull llama3`).

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/ClaudeCode.git
   cd ClaudeCode
   ```

2. Install the required dependencies:
   ```bash
   pip install streamlit requests anthropic
   ```

### Running the Application

Start the Streamlit server by running:

```bash
streamlit run test.py
```

## 🛠️ Usage

1.  **Configure Squad:** Use the sidebar to create new agents or modify the default Research Analyst and Writer.
2.  **Select Participants:** In the main area, select which agents will participate in the current run and in what order.
3.  **Assign Tasks:** Provide specific instructions for each selected agent.
4.  **Execute:** Click "Start Squad Workflow" and monitor the real-time progress of your AI team.

## 📝 License

This project is open-source and available under the MIT License.