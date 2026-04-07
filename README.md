# 🤖 OpenSquad Agent Workflow

OpenSquad is a powerful, web-based orchestration platform for local AI agents. Built with **Streamlit** and powered by **Ollama**, it enables you to define specialized agent squads, assign sequential tasks, and manage long-term project history with automatic local storage.

## ✨ Features

*   **Interactive Web UI:** Manage your entire agent squad through a clean Streamlit interface.
*   **Dynamic & Persistent Agents:** Add, edit, or remove agents. Definitions are automatically saved to `agents_info.json` so they persist across restarts.
*   **Advanced Agent Configuration:** Define specific **Roles**, **Goals**, and **Backstories** for every agent to fine-tune their behavior.
*   **Multi-Model Support:** Assign different local LLMs (via Ollama) to different agents in the same workflow.
*   **Sequential Intelligence:** Each agent implicitly receives the output of the previous agent as context, allowing for complex, multi-step reasoning.
*   **Automated Ollama Management:** The system checks for the Ollama service on startup and attempts to launch it automatically if it isn't running.
*   **Project History & Archiving:** Completed workflows are stored in organized folders with dedicated Markdown exports for intermediate outputs and final conclusions.

## 📂 Project Structure

The application maintains a local storage directory (`open_squad_storage`) to keep your data safe:

```text
open_squad_storage/
├── agents_info.json          # Your custom agent squad definitions
└── projects/                 # History of completed runs
    └── [Project_Name]_[TS]/  # Individual project folder
        ├── metadata.json     # Technical execution data
        ├── output.MD         # Detailed step-by-step agent logs
        └── conclusion.MD     # The final result of the workflow
```

## � Getting Started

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
5.  **Review History:** Use the "Projects History" menu to browse, review, or delete past work.

## 📦 Dependencies

* `streamlit`
* `requests`
* `anthropic` (used as a client bridge for Ollama)

## 📝 License

This project is open-source and available under the MIT License.