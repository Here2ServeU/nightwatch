# Runbook: install on OpenShift

1. `oc new-project nightwatch`
2. Falco needs kernel access: `oc adm policy add-scc-to-user privileged -z nightwatch-falco -n nightwatch`
   (this is the only privileged component; NightWatch's own pods run under restricted-v2).
3. `./scripts/secrets-dev.sh`
4. `make deploy PLATFORM=openshift` (uses `values-openshift.yaml`: the platform picks the UID).
5. Expose the dashboard with an OpenShift Route behind your SSO, never publicly without authentication.
