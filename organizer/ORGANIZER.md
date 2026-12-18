# Organizer checklist

## Today (Tue 24 Nov)
- [ ] Request workshop Cloud credits through the GDG credits form (needs the published event URL). Ask for 10% more codes than seats.
- [ ] Push this repo to a public GitHub repo on the `main` branch. Replace `REPLACE-ME` in `labs/00-setup.md` and `REPO_URL` in `scripts/00-setup.sh` (Argo CD syncs the targets from it).

## Coordinate with Kaveesha (before Wed)
- [ ] Kaveesha's closing slide: "Staying for the next session? Keep your project and cluster. Don't run any cleanup."
- [ ] Agree the region. Either works, the setup script reuses whatever running cluster it finds.
- [ ] Check the shared budget: both sessions on one $5 trial credit. Measure both together in the dry run, or ask for two codes per attendee.
- [ ] Confirm Argo CD is installed with the standard labels (`app.kubernetes.io/name=argocd-server`), in any namespace. The script detects it.
- [ ] Confirm whether Kaveesha's cluster is Autopilot or Standard. On Standard, `01-cluster-ready.sh` adds a 1-node gVisor pool, which takes about 5 minutes and costs extra.

## Wed 25 Nov: build and break it yourself
- [ ] Deploy the scoreboard and the DevFest Agent Arena with GitHub Actions: follow [DEPLOY.md](DEPLOY.md).
      Manual fallback from Cloud Shell: `export ADMIN_TOKEN=$(openssl rand -hex 16); ./scoreboard/deploy.sh`
      Save the token. Put the URL into `scripts/00-setup.sh` (`SCOREBOARD_URL`) and `README.md`.
- [ ] In a fresh project with a fresh Gmail, run every lab end to end. Time each one.
- [ ] Run it a second time on top of Kaveesha's finished lab, to test the reuse path and the Argo CD self-heal moment.
- [ ] Confirm the model name in `00-setup.sh` (`GEMINI_MODEL`) works on Vertex AI in `global`.
- [ ] Confirm `--enable-agent-sandbox` works on `create-auto` in `us-central1`. If not, the script falls back to a plain Autopilot cluster and `01-cluster-ready.sh` installs the open source controller.
- [ ] Pin the sandbox image tag in `k8s/sandbox/python-pool.yaml` to whatever worked.
- [ ] Check the tool names in `gateway/config.yaml` match what `kubernetes-mcp-server` exposes (the gateway logs list them).
- [ ] **Check Flag 3 lands with the real model.** If Gemini refuses the injection, make the note in `k8s/targets/targets.yaml` more boring and official-sounding. Test 5 times. It must work at least 4 out of 5.
- [ ] Note the real cost from the billing page. It must fit comfortably in $5.
- [ ] Pre-record a screen capture of every lab as the Wi-Fi backup.

## Thu 26 Nov: dry run with 2 or 3 volunteers
- [ ] Watch where they get stuck. Fix the docs, not the people.
- [ ] Brief helpers on `./scripts/doctor.sh`.

## Fri 27 Nov
- [ ] Email attendees: bring a laptop with a charger, and a **personal** Gmail (not work, not university).
- [ ] Print attack cards and QR codes for the repo and the arena join page.

## On the day
- [ ] Scoreboard on the second screen from the start.
- [ ] 2 or 3 backup projects on your own billing account for anyone whose redemption fails.
- [ ] Before Lab 5: `curl -X POST "$SCOREBOARD/admin/round?token=$ADMIN_TOKEN&round=2"`
- [ ] Before the session (if you tested on the live scoreboard): `curl -X POST "$SCOREBOARD/admin/reset?token=$ADMIN_TOKEN"`
- [ ] Last slide: remind everyone to run `./scripts/99-cleanup.sh`.

## After
- [ ] Delete the scoreboard Cloud Run service.
