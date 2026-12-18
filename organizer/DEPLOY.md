# Deploying the DevFest Agent Arena

The arena has two parts, deployed by `.github/workflows/deploy-arena.yml` on every push to `main` that touches `scoreboard/`, or by hand from the Actions tab:

| Part | Where | Why |
| --- | --- | --- |
| Scoreboard API | Cloud Run, in **your** Google Cloud project | Attendee clusters call it (`/incident`, `/collect`), so it must be a running server |
| Arena and join pages | GitHub Pages | Static pages for the big screen and the QR code |

No attendee cluster details are needed. Each attendee's cluster calls the scoreboard URL from `scripts/00-setup.sh`.

The workflow signs in to Google Cloud with Workload Identity Federation, so no service account key is stored in GitHub.

## 1. One-time Google Cloud setup (about 5 minutes)

Run this in Cloud Shell in the project that will host the scoreboard (not an attendee project):

```bash
export PROJECT_ID=your-project-id
export REPO=chamodshehanka/break-then-box
gcloud config set project "$PROJECT_ID"
PN=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')

gcloud services enable run.googleapis.com cloudbuild.googleapis.com \
  artifactregistry.googleapis.com iamcredentials.googleapis.com

# The deployer the workflow acts as
gcloud iam service-accounts create arena-deployer --display-name "Arena deployer (GitHub Actions)"
SA="arena-deployer@${PROJECT_ID}.iam.gserviceaccount.com"
for ROLE in roles/run.admin roles/iam.serviceAccountUser roles/cloudbuild.builds.editor \
            roles/artifactregistry.admin roles/storage.admin roles/serviceusage.serviceUsageConsumer; do
  gcloud projects add-iam-policy-binding "$PROJECT_ID" --member "serviceAccount:$SA" --role "$ROLE" --condition=None -q >/dev/null
done

# Cloud Build builds the container as the default compute service account
gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member "serviceAccount:${PN}-compute@developer.gserviceaccount.com" --role roles/run.builder --condition=None -q >/dev/null

# Let GitHub Actions from this repo, and only this repo, act as the deployer
gcloud iam workload-identity-pools create github --location=global --display-name "GitHub Actions"
gcloud iam workload-identity-pools providers create-oidc github --location=global \
  --workload-identity-pool=github --issuer-uri="https://token.actions.githubusercontent.com" \
  --attribute-mapping="google.subject=assertion.sub,attribute.repository=assertion.repository" \
  --attribute-condition="assertion.repository=='${REPO}'"
gcloud iam service-accounts add-iam-policy-binding "$SA" --role roles/iam.workloadIdentityUser \
  --member "principalSet://iam.googleapis.com/projects/${PN}/locations/global/workloadIdentityPools/github/attribute.repository/${REPO}"

echo
echo "GCP_PROJECT_ID                 = $PROJECT_ID"
echo "GCP_WORKLOAD_IDENTITY_PROVIDER = projects/${PN}/locations/global/workloadIdentityPools/github/providers/github"
echo "GCP_SERVICE_ACCOUNT            = $SA"
echo "ADMIN_TOKEN                    = $(openssl rand -hex 16)"
```

Copy the four lines it prints. Keep `ADMIN_TOKEN` in your password manager: it unlocks the phase buttons and the reset.

## 2. GitHub secrets and settings

In the repo, open **Settings → Secrets and variables → Actions**.

**Secrets** (New repository secret), one per line printed above:

| Name | Value |
| --- | --- |
| `GCP_PROJECT_ID` | Your project id |
| `GCP_WORKLOAD_IDENTITY_PROVIDER` | `projects/<number>/locations/global/workloadIdentityPools/github/providers/github` |
| `GCP_SERVICE_ACCOUNT` | `arena-deployer@<project>.iam.gserviceaccount.com` |
| `ADMIN_TOKEN` | The random token |

**Variables** tab (optional): `GCP_REGION`, default `asia-south1`.

Then open **Settings → Pages** and set **Source** to **GitHub Actions**.

## 3. Deploy

Open **Actions → Deploy arena → Run workflow**. It takes about 4 minutes. The run summary lists:

- the big screen: `https://chamodshehanka.github.io/break-then-box/arena.html`
- the big screen with phase buttons: the same URL with `#admin`
- the join page the QR code points to: `.../join.html`
- the **Scoreboard API** URL on Cloud Run

## 4. Point the attendee scripts at the scoreboard

Put the Scoreboard API URL in `scripts/00-setup.sh`:

```bash
SCOREBOARD_URL="${SCOREBOARD_URL:-https://scoreboard-xxxxxxxx.asia-south1.run.app}"
```

Commit and push. The URL stays the same on later deploys, so you do this once.

## On the day

- Big screen: open `arena.html#admin`, click any phase button once and paste `ADMIN_TOKEN` when asked. The browser tab remembers it.
- Click **Music** and **Sound effects** once so the browser allows sound.
- Fallback: the plain table is at the Scoreboard API URL itself (`/`), and the arena also runs there at `/arena`.
- Reset between rehearsals with **Reset arena**, or `curl -X POST "$SCOREBOARD/admin/reset?token=$ADMIN_TOKEN"`.

## After the event

```bash
gcloud run services delete scoreboard --region asia-south1
gcloud iam workload-identity-pools delete github --location=global
gcloud iam service-accounts delete "arena-deployer@${PROJECT_ID}.iam.gserviceaccount.com"
```

Then delete the four GitHub secrets.
