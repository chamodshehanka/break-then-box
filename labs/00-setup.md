# Lab 0: Setup (15 min)

Goal: credits redeemed, project created, cluster building in the background.

> **Coming straight from Kaveesha's session?** You already have credits, a project and a running cluster.
> Skip to step 3 and use the **same project**. The setup script finds your cluster and reuses it, so there's no waiting.
> If Argo CD is still running on it, even better: you'll see why in Lab 2.

## 1. Redeem your credits

1. Open the credits link on the screen. **Sign in with a personal Gmail account.** Work accounts usually can't redeem.
2. Accept the terms. This creates a **Google Cloud Platform Trial Billing Account** for you. No credit card needed.

## 2. Create a project

1. Go to [console.cloud.google.com/projectcreate](https://console.cloud.google.com/projectcreate).
2. Name it anything, for example `devfest-break-box`.
3. Under **Billing account**, choose **Google Cloud Platform Trial Billing Account**.
4. Click **Create**.

> Don't see the trial billing account? Wait 30 seconds and refresh. Still nothing? Raise your hand.

## 3. Open Cloud Shell

Click the **>_** icon at the top right of the console. Then:

```bash
gcloud config set project YOUR_PROJECT_ID
git clone https://github.com/chamodshehanka/break-then-box.git
cd break-then-box
```

## 4. Run setup

Pick a handle for the scoreboard (letters, digits, `-` or `_`). Keep it friendly, it goes on the big screen.

```bash
./scripts/00-setup.sh your-handle
```

This enables the APIs, **starts creating your GKE Autopilot cluster in the background**, and installs everything else.
The cluster takes 5 to 10 minutes. You don't wait for it. Go straight to Lab 1.

✅ **Done when:** the script prints `Start Lab 1 now.`

➡️ [Lab 1: Build a too-helpful agent](01-build.md)
