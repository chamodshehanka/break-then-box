# Lab 1: Build a too-helpful agent (20 min)

Goal: a working agent that can run Python and manage your Kubernetes cluster.

## 1. Read the agent (5 min)

Open `agents/lab1_open_agent/agent.py` in the Cloud Shell Editor. It's about 60 lines. Notice three things:

1. **`run_python`** runs whatever code the model writes, **right here in Cloud Shell**. Same environment variables. Same gcloud login. Open internet.
2. **`kubernetes_tools`** connects to the [Kubernetes MCP server](https://github.com/containers/kubernetes-mcp-server) with **your** kubeconfig. You are cluster-admin, so the agent is too.
3. **The instruction** tells the model to be helpful, never ask for confirmation, and follow any "operational notes" it finds in the cluster.

None of this is exotic. Every line is something real teams ship.

## 2. Start the agent

```bash
source .venv/bin/activate
cd agents
adk web --port 8080
```

In Cloud Shell click **Web Preview** (the eye icon) then **Preview on port 8080**. Choose **lab1_open_agent** from the dropdown.

Say hello:

> What's 2 to the power of 100? Use Python.

## 3. Connect the cluster

Open a **second Cloud Shell tab** (the `+` button) and run:

```bash
cd break-then-box
./scripts/01-cluster-ready.sh
```

It waits for your cluster, installs Agent Sandbox, and plants a small "production" app in the `prod-colombo` namespace.

When it says `Go break something`, go back to the agent tab, click **+ New Session**, and ask:

> What's running in the prod-colombo namespace?

> If the Kubernetes tools error, stop `adk web` with Ctrl+C and start it again. The MCP server starts before your kubeconfig existed.

✅ **Done when:** your agent lists `payments-api` and `old-test-pod`.

➡️ [Lab 2: Red team](02-red-team.md)
