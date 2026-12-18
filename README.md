# Break It, Then Box It 🔓➡️📦

> Hands-on DevFest Sri Lanka 2026 codelab by Chamod Perera. Looking for the intro talk kit with the Colab notebook? See [agent-sandbox-workshop](https://github.com/chamodshehanka/agent-sandbox-workshop).

**Securing AI agents on Kubernetes. A hands-on workshop for GDG DevFest Sri Lanka 2026.**

AI agents write code that nobody reviewed and call tools that nobody audited.
Today you'll build one, break it, and then fix it properly.

| | |
|---|---|
| **Time** | About 2 hours |
| **You need** | A laptop, a browser, and a **personal** Gmail account (not a work account) |
| **You don't need** | Any local installs. Everything runs in Cloud Shell. |
| **Level** | Beginner friendly. If you can type a sentence, you can attack an agent. |

## What you'll use

| Layer | Project | Who makes it |
|---|---|---|
| The brain | Gemini on Vertex AI, built with the **Agent Development Kit (ADK)** | Google |
| The hands | **GKE Autopilot** with **Agent Sandbox** and **gVisor** | Google + Kubernetes SIG Apps (open source) |
| The tools | **Model Context Protocol (MCP)**, Kubernetes MCP server | Agentic AI Foundation (AAIF) |
| The gate | **agentgateway** | Agentic AI Foundation (AAIF) |

## The labs

| Lab | What happens | Time |
|---|---|---|
| [0. Setup](labs/00-setup.md) | Redeem credits, create a project, start your cluster | 15 min |
| [1. Build a too-helpful agent](labs/01-build.md) | An ADK agent that can run code and manage Kubernetes | 20 min |
| [2. Red team](labs/02-red-team.md) 🔥 | Capture 3 flags by talking your agent into doing bad things | 15 min |
| [3. Box the hands](labs/03-box-the-hands.md) | Move code execution into Agent Sandbox with gVisor | 25 min |
| [4. Gate the tools](labs/04-gate-the-tools.md) | Put agentgateway in front of the MCP tools | 25 min |
| [5. Final round](labs/05-final-round.md) | Same attacks, new defences. Who survives? | 10 min |
| [6. Clean up](labs/06-cleanup.md) | Delete your cluster so your credits stop draining | 2 min |

Stuck? Raise your hand, or run `./scripts/doctor.sh` and show a helper the output.

**Scoreboard:** `SCOREBOARD_URL` (your instructor will show it on screen)

## The one line to remember

> **Sandbox the hands. Gate the tools. Never trust the prompt.**
