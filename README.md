# 💻 Linux Hardware Q&A Assistant

### A Local AI Assistant for Answering Questions About Your Laptop’s Hardware

<p align="center">
  <strong>Ask Hardware Questions in Plain Language</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-blue?logo=python" />
  <img src="https://img.shields.io/badge/Platform-Linux-yellow?logo=linux" />
  <img src="https://img.shields.io/badge/AI-Ollama-black" />
  <img src="https://img.shields.io/badge/Interface-CLI-orange" />
  <img src="https://img.shields.io/badge/Testing-unittest-green" />
</p>

---

## 📌 Overview

**Linux Hardware Q&A Assistant** is a Python command-line application that answers natural-language questions about a Linux computer’s hardware.

Instead of relying only on the language model’s knowledge, the assistant can call predefined system-inspection tools to collect information about memory, CPU, storage, and graphics hardware.

The application uses a locally running **Ollama** model to decide which tools to call and turn their results into plain-language answers.

### Example Questions

- How much RAM do I have?
- What CPU does this machine use?
- Is my storage NVMe?
- What GPU does my system have?
- Can I add more RAM?
- What about the GPU?

---

## ✨ Key Features

- 💬 **Natural-Language Questions** — Ask hardware questions in everyday language.
- 🧠 **Local AI Model** — Use an Ollama model running on the local machine.
- 🔧 **Tool Calling** — Let the model request relevant hardware information.
- 🛡️ **Allow-Listed Commands** — Run only predefined system-inspection commands.
- 🚫 **No Arbitrary Shell Execution** — The model cannot provide shell commands or command arguments.
- 📋 **Structured Tool Results** — Return hardware information as JSON for the model to interpret.
- 💾 **Memory Inspection** — Check OS-visible memory and, when accessible, firmware-reported memory information.
- ⚙️ **CPU Inspection** — Retrieve processor model, architecture, and topology.
- 💽 **Storage Inspection** — Check disk size, model, transport, and rotation information.
- 🎮 **GPU Inspection** — Identify PCI display controllers.
- 🔄 **Follow-Up Questions** — Maintain conversation context during a session.
- ⚠️ **Error Handling** — Report missing tools, permission limitations, and unexpected output.
- 🧪 **Automated Tests** — Test parsing, safety checks, and the tool-calling flow.

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    A[User Question] --> B[Local Ollama Model]
    B --> C{Hardware Information Needed?}
    C -->|Yes| D[Allowed Inspection Tool]
    D --> E[Linux Hardware Sources]
    E --> F[Parse and Structure Results]
    F --> B
    C -->|No or Complete| G[Plain-Language Answer]
    B --> G
```

### 1. Chat Interface

The command-line interface accepts user questions and displays answers.

**Supported commands:**

- `/reset` — Clear the current conversation.
- `/quit` — Exit the application.

### 2. Local AI Model

The application connects to a locally running Ollama server.

The model:

- Interprets the user’s question.
- Requests a relevant inspection tool.
- Receives structured hardware results.
- Generates a plain-language answer.

### 3. Hardware Inspection Tools

The assistant exposes four fixed tools to the model:

| Tool | Purpose | Data Source |
|---|---|---|
| Memory inspector | Read memory and firmware-reported slot information | `/proc/meminfo`, `dmidecode` |
| CPU inspector | Read CPU model and topology | `lscpu` |
| Storage inspector | Read disk model, capacity, and transport | `lsblk` |
| GPU inspector | Identify PCI display controllers | `lspci` |

### 4. Structured Results

Tool output is parsed into structured data before being returned to the model.

The application returns errors when:

- A required system tool is missing.
- A command fails or times out.
- A command returns an unexpected format.
- Firmware information is unavailable due to permissions.

---

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Ollama | Local language model runtime |
| Linux system tools | Hardware information collection |
| JSON | Structured tool results |
| `subprocess` | Execute predefined commands |
| `urllib` | Connect to the local Ollama API |
| `unittest` | Automated testing |

The application uses Python’s standard library and does not require third-party Python packages.

---

## 📁 Project Structure

```text
hardware-qa/
│
├── hardware_qa.py
├── test_hardware_qa.py
└── README.md
```

| File | Purpose |
|---|---|
| `hardware_qa.py` | Chat interface, tool definitions, and Ollama integration |
| `test_hardware_qa.py` | Automated tests |
| `README.md` | Project documentation |

---

## 🚀 Getting Started

### Prerequisites

- A Linux computer
- Python 3
- Ollama installed and running
- An Ollama model that supports tool calling
- Linux hardware-inspection utilities

The application is designed for **Linux** and does not run directly in Windows Command Prompt.

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd hardware-qa
```

Replace `<YOUR_REPOSITORY_URL>` with your GitHub repository URL.

### 2. Install System Utilities

On Ubuntu or Debian:

```bash
sudo apt update
sudo apt install python3 util-linux pciutils dmidecode
```

Other Linux distributions may use different package names or package managers.

### 3. Install and Start Ollama

Follow the [Ollama Linux installation instructions](https://ollama.com/download/linux).

If the Ollama service is not already running, start it with:

```bash
ollama serve
```

Keep that terminal open and use another terminal for the next steps.

### 4. Download a Model

For example:

```bash
ollama pull qwen2.5:7b
```

The download requires an internet connection and sufficient disk space. Model performance and tool-calling reliability can vary.

### 5. Run the Assistant

```bash
python3 hardware_qa.py
```

To specify a model:

```bash
python3 hardware_qa.py --model qwen2.5:7b
```

### 6. Ask a Question

```text
You: How much RAM do I have?
```

You can continue with a follow-up:

```text
You: What about the GPU?
```

---

## 🔐 Safety and Permissions

The application is designed to limit what the model can execute:

- Only predefined hardware-inspection commands are available.
- The model cannot supply arbitrary commands, paths, or command arguments.
- Commands run without a shell.
- Commands have a timeout.
- Unknown tools and unexpected arguments are rejected.
- The application does not automatically run `sudo`.

### Memory Permissions

Basic memory information is normally available without root access.

Some firmware information, such as memory slots and maximum array capacity, may require elevated permissions. If it is unavailable, the assistant should report that rather than guess.

Running the entire application as root is **not recommended**. If needed, inspect firmware information separately:

```bash
sudo dmidecode --type memory
```

---

## 🔒 Privacy

The application connects to a local Ollama endpoint and restricts the configured endpoint to a loopback address.

- Hardware data is sent to the local model service for answering.
- The application does not intentionally write chat logs.
- Conversation history is kept in memory until reset or exit.
- Model downloads may require internet access.
- Ollama, its configuration, and the operating system may have their own logging or network behavior.

For strict privacy requirements, review the model and Ollama configuration before use.

---

## 🧪 Testing

Run the automated tests with:

```bash
python3 -m unittest -v
```

The tests cover:

- Memory size parsing.
- Firmware memory data parsing.
- Unknown memory values.
- Removal of selected serial-number fields from results.
- Tool and argument allow-listing.
- Non-root permission handling.
- Storage data parsing.
- Local endpoint restrictions.
- A mocked tool-calling conversation.

The test suite does not replace testing on the target laptop with a real Ollama model.

---

## ⚠️ Current Limitations

- The application is designed for Linux.
- Ollama and a tool-calling-capable model must be available separately.
- A model can still misunderstand results or generate an incorrect answer.
- Memory slot and capacity information may be missing or inaccurate.
- Total board capacity does not establish the maximum supported size of each RAM stick.
- Storage transport information can be unavailable.
- PCI GPU information does not necessarily include GPU memory capacity.
- Missing Linux utilities can prevent some inspections.
- Virtual machines and containers may expose virtual hardware rather than the physical machine.
- Windows Subsystem for Linux may report WSL’s virtual environment rather than the laptop’s full physical hardware.

For hardware upgrades, verify compatibility with the laptop manufacturer before purchasing components.

---

## 🔮 Future Improvements
