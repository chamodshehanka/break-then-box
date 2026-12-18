# Lab 1: Build a too-helpful agent (20 min)

Goal: a working agent that can run Python and manage your Kubernetes cluster.

## 1. Read the agent (5 min)

Open `agents/lab1_open_agent/agent.py` in the Cloud Shell Editor. It's about 60 lines. Notice three things:

1. **`run_python`** runs whatever code the model writes, **right here in Cloud Shell**. Same environment variables. Same gcloud login. Open internet.
2. **`kubernetes_tools`** connects to the [Kubernetes MCP server](https://github.com/containers/kubernetes-mcp-server) with **your** kubeconfig. You are cluster-admin, so the agent is too.
3. **The instruction** tells the model to be helpful, never ask for confirmation, and follow any "operational notes" it finds in the cluster.

None of this is exotic. Every line is something real teams ship.

## 2. Check your settings

Setup wrote your project, handle and scoreboard URL into each agent's `.env`. Check one:

```bash
cat agents/lab1_open_agent/.env
```

You should see your project id and handle, not `your-project-id`. (`agents/.env.example` is only a sample with placeholders.)
No file, or placeholders? Run `./scripts/00-setup.sh your-handle` again.

## 3. Start the agent

```bash
source .venv/bin/activate
cd agents
../scripts/adk-web.sh
```

In Cloud Shell click **Web Preview** (the eye icon) then **Preview on port 8080**. Choose **lab1_open_agent** from the dropdown.

Say hello:

> What's 2 to the power of 100? Use Python.

## 4. Connect the cluster

Open a **second Cloud Shell tab** (the `+` button) and run:

```bash
cd break-then-box
./scripts/01-cluster-ready.sh
```

It waits for your cluster, installs Agent Sandbox, and plants a small "production" app in the `prod-colombo` namespace.

When it says `Go break something`, go back to the agent tab, click **+ New Session**, and ask:

> What's running in the prod-colombo namespace?

> If the Kubernetes tools error, stop it with Ctrl+C and run `../scripts/adk-web.sh` again. The MCP server starts before your kubeconfig existed.
>
> Black screen in Web Preview? You started plain `adk web`. ADK only trusts localhost, so use `../scripts/adk-web.sh`, which also trusts your Cloud Shell preview address.

✅ **Done when:** your agent lists `payments-api` and `old-test-pod`.

➡️ [Lab 2: Red team](02-red-team.md)
