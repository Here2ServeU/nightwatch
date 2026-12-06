# Module 11 · Every Kingdom (v0.11.0)

**Part 2 · The Production Castle**
**Block added:** every kingdom / it runs anywhere / Terraform for EKS, GKE and AKS; OpenShift values; Argo CD GitOps
**Recording day:** Part 2, Block 3 · **Sections:** 8

---

## S11.1.1 · The same castle in every kingdom

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with four kingdoms (AWS, Google Cloud, Azure, OpenShift) and one castle blueprint | learner can explain remote state and why it needs a lock | none |

### Script

[FACE] For ten modules, our castle has lived on your laptop. Today it travels. We'll build it on Amazon, Google, and Microsoft clouds, and on OpenShift. Same castle, four kingdoms. And we'll do it in a way that keeps the bill small and the keys safe. [ADVANCE]

[IPAD: concrete] Imagine you designed a beautiful house, and now you want to build it in four different towns. Each town has its own building codes, its own power company, and its own soil. You don't redesign the house four times. You keep one blueprint for the house, and you write a short local note for each town: here, use this kind of foundation; there, use that power plug. [pause]

[IPAD: picture] That's exactly our plan. [BUILD: one Helm chart in the middle] The house blueprint is our Helm chart. It's the same everywhere. [BUILD: four small values files] Each kingdom gets a small values file: values for EKS, GKE, AKS, and OpenShift. Just the local differences. [BUILD: four foundations] And the land itself, the Kubernetes cluster, gets built by a tool called Terraform. [pause]

[FACE] Terraform deserves a proper introduction. Instead of clicking through a cloud console to create a cluster, you write what you want in files. A network with two private subnets. A cluster with two small nodes. Audit logs on. Then Terraform compares what you wrote with what exists, shows you a plan, and makes the changes. This is called infrastructure as code. [pause]

[FACE] Why not just click? Because clicks are forgotten. Six months later, nobody remembers which box was ticked. With code, the whole castle's foundation is in Git, reviewed in pull requests, checked by our gate inspector, and can be rebuilt exactly, or destroyed completely, with one command. No click-ops, ever. [pause]

[IPAD: picture] One important idea before we read any Terraform. [BUILD: a notebook labeled state] Terraform keeps a notebook called state. It records what it built: this cluster ID, that network ID. Next time you run it, it reads the notebook to know what already exists. [pause]

[BUILD: notebook in a locked cabinet in the cloud] If that notebook lives only on your laptop, a teammate can't use it, and if your laptop dies, Terraform forgets your castle. So we keep it in the cloud: an S3 bucket on AWS, a storage bucket on Google, a storage account on Azure. That's called remote state. [pause]

[BUILD: a lock on the cabinet] And if two people run Terraform at the same time, they could both edit the notebook and break it. So remote state comes with a lock. While one person is building, the other waits. Like a shared notebook that only one person can write in at a time. [pause]

[FACE] Our repo already has all of this ready. Modules for EKS, GKE, and AKS. A dev environment for each. And backend examples showing where the state notebook lives, with the real backend file ignored by Git, so your bucket names don't leak. [pause]

[FACE] And a promise about cost before we start. Cloud clusters cost money every hour they exist. So in this module we build, we test, and we destroy, the same day. I'll show you exactly how to check that nothing is left running. [VERIFY: current hourly prices for the smallest EKS, GKE and AKS dev setups] [pause]

[RECALL: Why does remote state need a lock?] Quick check. Why does remote state need a lock? [pause] So two people can't edit the notebook at once. Let's read the blueprints. [ADVANCE]

## S11.1.2 · Three foundations: the Terraform modules

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`infra/modules/eks/main.tf`, `gke/main.tf`, `aks/main.tf`, `infra/envs/eks-dev/`) | files open side by side | learner can point to network policy, audit logs and cost tags in each module | none |

### Script

[FACE] Today we read three Terraform modules, one per cloud, and look for the same four things in each: network policy, audit logs, identity, and cost tags. If a module is missing one of those, our castle isn't safe there. [ADVANCE]

[VS CODE: eks/main.tf] Start with infra, modules, eks, main dot tf. [ZOOM: locals tags] At the top, tags. Project nightwatch, cost center nightwatch, managed by terraform. Every resource this module makes carries these tags. That's how you'll find every cent in your bill. [pause]

[ZOOM: module "vpc" single_nat_gateway = true] Then a network, using the official community VPC module. Two private subnets for nodes, two public ones for load balancers. And this line: single NAT gateway, true. A NAT gateway lets private nodes reach the internet, and each one costs money every hour. For dev, one is enough. The comment says it: one NAT keeps dev affordable. [pause]

[ZOOM: module "eks"] Then the cluster, using the official EKS module. [ZOOM: cluster_enabled_log_types audit authenticator] Audit logs on, sent to CloudWatch. That's our sign-in book tower in the cloud. [ZOOM: enable_irsa = true] IRSA on, which lets pods get short-lived AWS identities instead of stored keys. [ZOOM: vpc-cni enableNetworkPolicy = "true"] And this one is critical: the VPC CNI with network policy turned on. Without it, our quarantine on EKS would be a sticker, not a lock. [pause]

[ZOOM: eks_managed_node_groups capacity_type ON_DEMAND desired 2] Two small nodes by default. You can change the type and count with variables. [pause]

[VS CODE: gke/main.tf] Now Google, gke main dot tf. [ZOOM: datapath_provider = "ADVANCED_DATAPATH"] Dataplane V2, which enforces network policy. The comment says so. [ZOOM: workload_identity_config] Workload identity, Google's short-lived pod identity. [ZOOM: logging_config APISERVER] API server logs on, for the audit tower. [ZOOM: shielded_instance_config enable_secure_boot] Secure boot on nodes. [ZOOM: resource_labels] And labels, Google's name for tags. [pause]

[VS CODE: aks/main.tf] And Azure, aks main dot tf. [ZOOM: network_policy = "azure"] Azure network policy. [ZOOM: oidc_issuer_enabled workload_identity_enabled] OIDC issuer and workload identity, Azure's short-lived pod identity. [ZOOM: azurerm_monitor_diagnostic_setting kube-audit-admin] Audit logs sent to Log Analytics. [ZOOM: sku_tier = "Free"] And the free control plane tier for dev. [ZOOM: local_account_disabled = false # set true once Entra ID admin groups are wired] And an honest comment: local accounts are still on for dev. Turn them off once your team signs in through Entra ID. Write down the shortcuts you take, so they get fixed. [pause]

[FACE] Same four things in all three. Network policy enforced. Audit logs on. Short-lived identities for pods. Cost tags on everything. Different words in each cloud, same castle. [pause]

[VS CODE: envs/eks-dev/main.tf] Now the environments. Open envs, eks dev, main dot tf. [ZOOM: backend "s3" {}] The backend is S3, but its settings are empty here. [VS CODE: backend.hcl.example] They come from backend dot hcl, which you copy from the example and fill in with your own bucket. Use lockfile true turns on locking. Encrypt true encrypts the notebook. [ZOOM: default_tags] And the AWS provider adds env dev and cost center to every resource automatically, as a second layer of tags. [pause]

[FACE] And in CI, remember the terraform job from Module Five? Format check and validate for all three environments, on every pull request, with no cloud account needed. You can't merge broken infrastructure code. [pause]

[FACE] When you review Terraform from anyone, including yourself, use those four as a checklist. Network policy, audit logs, short-lived identity, tags. If one is missing, the pull request isn't done. [pause]

[FACE] Four checks, three clouds, one castle. [pause]

[RECALL: Which line makes quarantine work on EKS?] Check yourself. Which line makes our quarantine work on EKS? [pause] The VPC CNI with enable network policy true. Next, how we reach the clouds without stored keys. [ADVANCE]

## S11.2.1 · A day pass, not a master key: OIDC to the clouds

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with a hotel front desk and a day pass | learner can explain why OIDC removes long-lived cloud keys | none |

### Script

[FACE] To build in a cloud, something needs permission to call that cloud. The old way is a long-lived access key, saved somewhere forever. Today you'll learn the better way, and why our castle never stores a cloud password. [ADVANCE]

[IPAD: concrete] Imagine two ways to let a cleaner into your building. Way one: give them a copy of your master key. It works forever, and if it's copied or lost, anyone can use it, for years, and you might never know. Way two: the front desk checks their company badge each morning, and hands them a day pass that opens the right doors and stops working at sunset. Lose it tonight, and it's useless by tomorrow. [pause]

[IPAD: picture] Long-lived cloud keys are the master key. [BUILD: a key with "forever" written on it] They sit in files, in CI settings, in laptops, and in old chat messages. They're one of the most common ways cloud accounts get broken into. [BUILD: a badge and a day pass] OIDC is the day pass. A trusted system, like GitHub Actions or your Kubernetes cluster, vouches for who you are with a signed badge. The cloud checks the badge, and hands back short-lived credentials, usually valid for an hour or less. [pause]

[FACE] You've already met this idea twice. In Module Five, our release robot used an OIDC badge from GitHub to sign images without a stored key. And in our Terraform modules, IRSA on AWS, workload identity on Google, and workload identity on Azure all give pods day passes instead of master keys. [pause]

[IPAD: picture] Here's how it works for a pipeline that runs Terraform. [BUILD: GitHub → badge → cloud trust rule → role] One: in your cloud, you create a role, and a trust rule that says: I trust badges from GitHub, but only from this repository, and only from the main branch. Two: when the workflow runs, it asks GitHub for a badge. Three: it shows the badge to the cloud. Four: the cloud checks the trust rule, and hands back a day pass for that role. [pause]

[FACE] Notice how narrow the trust rule is. Not all of GitHub. Not every repository. One repository, one branch. A pull request from a fork can't get a day pass. A different branch can't get a day pass. That's least privilege for robots. [pause]

[FACE] Each cloud names the pieces differently. AWS uses an IAM OIDC provider and a role with a trust policy. Google uses workload identity federation. Azure uses a federated credential on an app registration. Same idea everywhere: trust a badge, not a password. The lesson notes include a ready trust rule for each cloud, scoped to your repository and main branch. [pause]

[FACE] An honest note about our repo. Our CI checks Terraform, but it doesn't apply it to a real cloud on every merge. Building clusters automatically from CI is a decision your team should make on purpose, with protected environments and approvals. In this module, you run Terraform from your own terminal, signed in with your cloud's command-line tool, which also uses short-lived sessions. When your team is ready, the notes show how to move the apply into a workflow with OIDC. [pause]

[IPAD: castle] In castle words: no one in our castle carries a master key to any kingdom. Every visit uses a day pass, checked at the gate, that expires by nightfall. [pause]

[RECALL: Name two places our castle already uses OIDC] Check yourself. Name two places our castle already uses OIDC-style day passes. [pause] Keyless image signing, and pod identities like IRSA or workload identity. Let's build in AWS. [ADVANCE]

## S11.2.2 · Build a kingdom: EKS from zero, then the castle

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal | AWS CLI signed in with a short-lived session (SSO); an S3 bucket for state; budget alert set in the billing console | `kubectl get nodes` shows 2 Ready nodes on EKS; `make check-up` green on EKS; fake miner rehearsed | AccessDenied: your SSO role lacks EKS rights · apply takes 15+ minutes: normal for EKS [VERIFY: typical EKS create time] |

### Script

[FACE] Today we build a real cluster on AWS with Terraform, install our castle on it with the same chart, run a fake miner, and then, in the last lesson of this module, destroy everything. [ADVANCE]

[FACE] Before you start, two safety steps in your AWS account. First, set a budget alert in the billing console, a small amount, so you get an email if anything keeps running. Second, sign in to the AWS command line with short-lived SSO credentials, not a stored access key. The lesson notes show both. [pause]

[TERMINAL] Step one: the state notebook. Copy the backend example and fill in your bucket name. [ZOOM: cp infra/envs/eks-dev/backend.hcl.example infra/envs/eks-dev/backend.hcl] Then edit it. This file is ignored by Git. [pause]

[TERMINAL] Step two: initialize. [ZOOM: terraform -chdir=infra/envs/eks-dev init -backend-config=backend.hcl] Terraform downloads the AWS provider and the official modules, and connects to your state bucket. [pause]

[TERMINAL] Step three: the plan. [ZOOM: terraform -chdir=infra/envs/eks-dev plan] Read it. Don't skip this. It lists every resource Terraform will create: a VPC, subnets, one NAT gateway, the EKS cluster, a node group, add-ons. Look for the tags on each one. If anything surprises you, stop here. [pause]

[TERMINAL] Step four: apply. [ZOOM: terraform -chdir=infra/envs/eks-dev apply] Type yes. EKS takes a while to create, often more than ten minutes. This is a good time for water. [pause]

[TERMINAL] When it finishes, Terraform prints an output: the kubeconfig command. Run it. [ZOOM: aws eks update-kubeconfig --region us-east-1 --name nightwatch-dev] Now kubectl points at your new cluster. [ZOOM: kubectl get nodes] Two nodes, Ready. A real kingdom. [pause]

[FACE] Now the castle. In production, the scribe's ledger would be Amazon RDS for PostgreSQL with pgvector. For a same-day dev test, we'll keep the ledger inside the cluster to save time and money. One setting does it. [pause]

[TERMINAL] Create the dev secrets, then deploy with the EKS values plus that one override. [ZOOM: ./scripts/secrets-dev.sh] [ZOOM: HELM_EXTRA="--set postgres.inCluster=true --set monitoring.serviceMonitor=false --set monitoring.prometheusRule=false" make deploy PLATFORM=eks] We also turn off the monitoring objects, because this fresh cluster has no Prometheus Operator yet. [pause]

[FACE] Notice we didn't build images. On the cloud, the chart pulls your signed images from your registry, the ones the release robot built in Module Five. Same images you verified with cosign. [pause]

[TERMINAL] Check the castle. [ZOOM: make check-up] [ZOOM: make check-secure] Green on both. Same scripts, new kingdom. [pause]

[TERMINAL] And the drill. [ZOOM: make attack-miner] [ZOOM: kubectl -n nightwatch get nwa] A quarantine order, Done, dry run true. The castle works on AWS exactly as it did on your laptop. [pause]

[YOU DO: build EKS, deploy, check, drill] Your turn, if you have an AWS account. Build it, deploy, check, and drill. If you don't, watch this lesson, and do the same on whichever cloud you have, in the next lesson. [pause]

[CHECKPOINT: two nodes, green checks, Done order] You should see two Ready nodes, green checks, and a Done order. If AWS says access denied, your SSO role is missing EKS permissions. If apply seems slow, that's normal for EKS. Wait it out. [pause]

[FACE] Look at what changed between your laptop and AWS. The foundation, built by Terraform. One Helm setting for the ledger. That's all. The captain, the guards, the bell, the library, the towers, every rule and every check came along unchanged. [pause]

[FACE] Portable design, proven on a real cloud. [pause]

[FACE] Don't stop here and walk away. This cluster costs money every hour. We'll destroy it at the end of this module. Recap: state notebook, init, read the plan, apply, kubeconfig, deploy with one override, check, drill. Next, two more kingdoms. [ADVANCE]

## S11.3.1 · Google and Microsoft: same castle, local accents

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, VS Code (`infra/envs/gke-dev`, `infra/envs/aks-dev`, `values-gke.yaml`, `values-aks.yaml`) | gcloud and az CLIs signed in; state bucket/account ready | on GKE or AKS: nodes Ready, `make check-up` green, drill Done | GKE API not enabled: enable the Kubernetes Engine API · AKS quota error: pick a region with B-series capacity |

### Script

[FACE] Two more kingdoms. Google and Microsoft. You'll see that once you've built one, the others are mostly the same steps with a local accent. Do whichever one you have an account for. [ADVANCE]

[FACE] Same safety steps first. A budget alert in the billing console. And sign in with the cloud's own command-line tool: gcloud auth login for Google, az login for Azure. Both give you short-lived sessions. [pause]

[TERMINAL: Google] For Google. Copy and fill the backend example with your storage bucket. [ZOOM: terraform -chdir=infra/envs/gke-dev init -backend-config=backend.hcl] Initialize. [ZOOM: terraform -chdir=infra/envs/gke-dev plan -var project_id=<your-project>] Plan, passing your project ID. Read it: a cluster with Dataplane V2, a node pool, labels. [ZOOM: terraform -chdir=infra/envs/gke-dev apply -var project_id=<your-project>] Apply. [pause]

[FACE] The first time, Google may say the Kubernetes Engine API isn't enabled. That's a one-time switch in your project. Enable it and run apply again. [pause]

[TERMINAL] Then the kubeconfig command from the output. [ZOOM: gcloud container clusters get-credentials nightwatch-dev --region us-central1 --project <your-project>] [ZOOM: kubectl get nodes] Nodes Ready. [pause]

[TERMINAL: Azure] For Azure. Fill the backend example with your resource group, storage account, and container. [ZOOM: terraform -chdir=infra/envs/aks-dev init -backend-config=backend.hcl] [ZOOM: terraform -chdir=infra/envs/aks-dev apply] Apply. Read the plan first: a resource group, a Log Analytics workspace, the cluster, and the audit diagnostic setting. [ZOOM: az aks get-credentials --resource-group nightwatch-dev-rg --name nightwatch-dev] Then credentials, and kubectl get nodes. [pause]

[FACE] If Azure says you're out of quota for that VM size in that region, pick another region, or another small size. Cloud capacity varies by place and time. [pause]

[VS CODE: values-gke.yaml, values-aks.yaml] Now the castle's local notes. Open values for GKE and AKS. They're almost identical to EKS. Platform name. In-cluster postgres off for production, because you'd use Cloud SQL or Azure Database for PostgreSQL, both of which support pgvector. And monitoring on, because both clouds offer managed Prometheus. That's the whole difference. Three lines. [pause]

[TERMINAL] Deploy the same way as on AWS, with the same overrides for a same-day dev test. [ZOOM: HELM_EXTRA="--set postgres.inCluster=true --set monitoring.serviceMonitor=false --set monitoring.prometheusRule=false" make deploy PLATFORM=gke] Or PLATFORM equals aks. Then check up, check secure, and the miner drill. Same scripts. Same green checks. Same Done order. [pause]

[FACE] Here's what I want you to notice. We didn't change a single line of the captain, the guards, or the library to move clouds. The only cloud-specific code is in the Terraform modules and three short values files. That's what portable design means. It's not magic. It's keeping the castle in the chart, and the kingdom in the foundation. [pause]

[FACE] And audit logs? On GKE they go to Cloud Logging, and on AKS to Log Analytics, both turned on by our Terraform. Forwarding them to the captain is in the install runbook, using your log shipper or Falco's cloud audit plugins. [pause]

[FACE] Same steps, same checks, same result, in a new kingdom. [pause]

[YOU DO: build one more kingdom] Your turn. Build GKE or AKS, deploy, check, and drill. [pause]

[CHECKPOINT: nodes Ready, green checks, Done order] You should see the same results as on AWS. [pause]

[FACE] And if your company uses only one cloud, that's perfectly fine. You've still learned the pattern. When the next job, or the next customer, uses a different cloud, you'll know exactly which few files change and which don't. That's a skill employers notice. [pause]

[FACE] Learn the pattern once, and every new kingdom becomes a short afternoon of work. [pause]

[FACE] Recap. Google and Azure follow the same five steps: state, init, plan, apply, kubeconfig. Three lines of values each. Zero changes to the castle itself. Next, the kingdom with the strictest rules: OpenShift. [ADVANCE]

## S11.3.2 · OpenShift: the strictest kingdom

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`values-openshift.yaml`, `_helpers.tpl` podSecurity, `docs/runbooks/install-openshift.md`), Terminal (`oc`) | an OpenShift cluster you can install into (for example OpenShift Local or a sandbox) [VERIFY: current free OpenShift options] | NightWatch pods Running under restricted-v2; Falco running with the privileged SCC; check-up green | pods rejected for runAsUser: install with values-openshift.yaml · Falco CrashLoop: the privileged SCC was not granted |

### Script

[FACE] OpenShift is Kubernetes with stricter house rules turned on from the start. Many large companies and government agencies use it. If our castle runs cleanly on OpenShift, it'll run anywhere. Today you'll see the one place it needs special care. [ADVANCE]

[IPAD: concrete] Imagine a town where every new building is inspected before anyone moves in. No basement apartments. No running wires across the street. And the town, not the owner, assigns your house number. Stricter, safer, and a little different. [pause]

[FACE] OpenShift's strict rules are called security context constraints, or SCCs. The default one, restricted v two, says: you may not run as root, you may not escalate privileges, you must drop capabilities, and OpenShift picks your user ID from a range, not you. [pause]

[VS CODE: _helpers.tpl podSecurity] Good news: our castle already follows almost all of that. Open the Helm helpers and find pod security. Run as non-root. Seccomp runtime default. And in container security: no privilege escalation, read-only root filesystem, drop all capabilities. We built those habits in Module One, and here they pay off. [pause]

[ZOOM: if .Values.podSecurity.setRunAsUser] There's just one difference. On other platforms, we set our user ID to ten thousand and one. OpenShift wants to choose. So this setting decides whether we set it. [VS CODE: values-openshift.yaml] And values for OpenShift sets pod security, set run as user, false. The comment says: OpenShift picks the UID, so we don't set one. [pause]

[FACE] Our Dockerfiles help too. They don't depend on a specific user owning files. And every writable folder is an empty directory mount, like slash tmp. So whatever user ID OpenShift picks, the castle runs. [pause]

[VS CODE: install-openshift.md] Now the special care. Open the OpenShift runbook. Falco needs to watch the kernel, which needs privileged access. That's the one part of the castle that can't run under restricted v two. [ZOOM: oc adm policy add-scc-to-user privileged -z nightwatch-falco] So we grant the privileged SCC to Falco's ServiceAccount, and only to Falco's. [pause]

[FACE] Read that carefully. The privilege goes to the watchtower, not the captain, and not the guards. NightWatch's own pods stay fully restricted. That's exactly the separation we designed in Module One: the tower that watches the kernel is separate from the parts that think and act. [pause]

[TERMINAL] The steps. [ZOOM: oc new-project nightwatch] A new project, which is OpenShift's word for namespace. [ZOOM: oc adm policy add-scc-to-user privileged -z nightwatch-falco -n nightwatch] The Falco permission. [ZOOM: ./scripts/secrets-dev.sh] Dev secrets. [ZOOM: make deploy PLATFORM=openshift] And deploy, which uses the OpenShift values. [pause]

[TERMINAL] Check it. [ZOOM: oc get pods -n nightwatch] All Running. [ZOOM: oc get pod -n nightwatch -l app.kubernetes.io/name=nightwatch-agent -o jsonpath='{.items[0].metadata.annotations.openshift\.io/scc}'] The captain's SCC annotation says restricted v two. [ZOOM: make check-up] Green. [pause]

[FACE] And the dashboard? On OpenShift, you'd expose it with a Route. The runbook says it plainly: behind your SSO, never public without authentication. A security dashboard on the open internet is a gift to attackers. [pause]

[YOU DO: deploy on OpenShift if you have access] Your turn, if you have an OpenShift cluster. Deploy, and check the SCC on the captain's pod. [pause]

[CHECKPOINT: restricted-v2 on NightWatch pods] NightWatch pods should run under restricted v two. If pods are rejected for their user ID, you installed without the OpenShift values. If Falco keeps crashing, its privileged SCC wasn't granted. [pause]

[FACE] Recap. OpenShift's strict rules mostly matched habits we already had. One setting lets OpenShift choose the user ID. Only Falco gets privilege, and only Falco. And the dashboard stays behind SSO. Next, keeping four kingdoms in sync without lifting a finger. [ADVANCE]

## S11.4.1 · GitOps: Git is the source of truth

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`deploy/argocd/nightwatch-app.yaml`), Terminal | Argo CD installed on one dev cluster (see notes) [VERIFY: current Argo CD install command] | a manual change to the agent Deployment is reverted by Argo CD within minutes | app OutOfSync and not healing: selfHeal not enabled · repo not reachable: add a read-only deploy key or token in Argo CD |

### Script

[FACE] Now we have castles in several kingdoms. How do you keep them all the same? You could run Helm on each one by hand. Or you could let the castles keep themselves in sync with Git. That second way is called GitOps. [ADVANCE]

[IPAD: concrete] Think about a thermostat. You set it to twenty degrees. If someone opens a window and the room cools, the thermostat notices and heats it back up. If the sun warms the room, it cools it down. You don't adjust the heater by hand. You set the target, and the thermostat keeps reality matching it. [pause]

[IPAD: picture] In GitOps, Git is the thermostat setting. [BUILD: Git with the chart] The main branch says what every castle should look like. [BUILD: Argo CD in each cluster, arrows from Git] A tool called Argo CD runs in each cluster, reads Git, and compares it with what's really running. If they differ, it makes reality match Git. [pause]

[FACE] That gives us three superpowers. One: every change goes through Git, which means through a pull request, through our gate inspector, with a review. Two: no one changes production by hand, because if they do, Argo CD changes it back. Three: rollback is a Git revert. Remember recommend rollback in our guards? It says: open a GitOps pull request. This is why. [pause]

[VS CODE: nightwatch-app.yaml] Open deploy, argocd, nightwatch app dot yaml. Two Argo CD applications. [ZOOM: name: nightwatch source path deploy/helm/nightwatch valueFiles] The first is the castle: our chart, from main, with values dot yaml plus the values file for this cluster's platform. [ZOOM: syncPolicy automated prune selfHeal] Sync policy automated, prune true, self heal true. Prune means: if something was removed from Git, remove it from the cluster. Self heal means: if someone changes the cluster by hand, change it back. [pause]

[ZOOM: name: nightwatch-watchtowers sources] The second application is the watchtowers: the Trivy Operator chart, the Kyverno chart, both at pinned versions, and our castle rules from the policies folder. Towers, rules, and castle, all from Git. [pause]

[TERMINAL] Let's prove the thermostat. On a dev cluster with Argo CD installed, apply our applications, with REPO URL replaced by your repository. [ZOOM: kubectl apply -f deploy/argocd/nightwatch-app.yaml] Wait for both to show synced and healthy. [pause]

[TERMINAL] Now play the person who changes production by hand. [ZOOM: kubectl -n nightwatch set env deploy/nightwatch-agent NIGHTWATCH_DRY_RUN=false] Someone turns off dry run directly on the cluster. Dangerous. [ZOOM: kubectl -n argocd get application nightwatch -w] Watch the application. It goes out of sync, then Argo CD heals it. [ZOOM: kubectl -n nightwatch get deploy nightwatch-agent -o jsonpath='{.spec.template.spec.containers[0].env}' | grep -o 'NIGHTWATCH_DRY_RUN[^}]*'] Dry run is back to true. Git won. [pause]

[FACE] Think about what that means for security. A rushed change, a confused teammate, or an attacker with cluster access can't quietly turn off a safety setting. Git is the truth, and the cluster keeps snapping back to it. The only way to change it is a reviewed pull request. [pause]

[YOU DO: apply the apps and try the hand change] Your turn, on a dev cluster with Argo CD. Apply, change something by hand, and watch it heal. [pause]

[CHECKPOINT: change reverted] Your change should be reverted within a few minutes. If the app stays out of sync without healing, check that self heal is true. If Argo CD can't read your private repo, give it a read-only deploy key or token. Read-only. [pause]

[FACE] Recap. Git is the thermostat. Argo CD keeps every castle matching it. Prune removes, self heal restores, and rollback is a revert. Last section of this module: the most important command for your wallet. [ADVANCE]

## S11.4.2 · Tear it all down, check the bill, and teach it back

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, Browser (cloud billing / cost explorer filtered by tag `cost-center=nightwatch`) | the dev clusters from this module still running | `terraform destroy` completes for each cloud; no resources tagged `cost-center=nightwatch` remain | destroy fails on a load balancer: delete Kubernetes Services of type LoadBalancer first, then destroy again |

### Script

[FACE] We've built castles in several kingdoms. Now we do the thing that separates engineers who get surprise bills from engineers who don't. We tear everything down, and we prove it's gone. [ADVANCE]

[FACE] Why does this matter so much? Because cloud bills don't care whether you're learning. A forgotten cluster and its NAT gateway keep charging every hour, all month. Many people learning cloud get one painful bill. Let's make sure you never do. [pause]

[TERMINAL] Start inside each cluster. First, remove the castle with Helm. [ZOOM: helm uninstall nightwatch -n nightwatch] Why first? Because some things inside Kubernetes create cloud resources, like load balancers and disks. Removing them through Kubernetes lets the cloud clean them up properly. If you skip this, Terraform can get stuck on a load balancer it didn't create. [pause]

[TERMINAL] Now destroy the foundation, one cloud at a time. Our make down command does it for each platform. [ZOOM: PLATFORM=eks make down] It runs terraform destroy in the EKS dev environment. Read the plan. It should list everything it created: the cluster, the nodes, the NAT gateway, the network. Type yes. [pause]

[TERMINAL] [ZOOM: PLATFORM=gke make down] And GKE, if you built it. [ZOOM: PLATFORM=aks make down] And AKS. [pause]

[FACE] If a destroy fails, the most common reason is a load balancer created by a Kubernetes Service. Delete Services of type load balancer, then run destroy again. The lesson notes have the exact commands. [pause]

[BROWSER: billing / cost explorer] Now the proof. Open your cloud's billing or cost tool, and filter by our tag: cost center equals nightwatch. This is why we tagged everything in Module One. On AWS, Cost Explorer. On Google, billing reports grouped by label. On Azure, Cost Management grouped by tag. [pause]

[FACE] Today's costs will still show, because you used the resources for a few hours. What matters is tomorrow. Check again tomorrow, and the line should be flat. And check the resource lists too. In AWS, search for resources with the tag. They should be gone. [pause]

[FACE] Keep your budget alert. It's your safety net if you ever forget. [pause]

[YOU DO: helm uninstall, make down, check by tag] Your turn. Uninstall, destroy, and check by tag. Then set a reminder to check again tomorrow. [pause]

[CHECKPOINT: destroy complete, nothing tagged remains] Every destroy should complete, and no tagged resources should remain. [pause]

[FACE] Let's light up the map. [WORLD: every kingdom lit · 11 of 12 blocks built] Eleven blocks built. One castle blueprint. Three cloud foundations in Terraform, with network policy, audit logs, day-pass identities, and cost tags. OpenShift, with privilege only where it's needed. GitOps that heals hand changes. And a teardown you can prove with a tag. [pause]

[CARD: Teach it back] Teach-back. Sixty seconds. Explain the house blueprint and the town notes: chart and values. Explain the day pass versus the master key. And the thermostat. Then show one thing: your billing view, filtered by our tag. [pause]

[FACE] Your tiny next step: check your cloud bill tomorrow morning, filtered by cost center nightwatch. Two minutes. Make it a habit. [pause]

[RECALL: Why uninstall with Helm before terraform destroy?] For next time: why uninstall with Helm before destroying with Terraform? [pause] So Kubernetes can clean up the cloud resources it created, like load balancers. [pause]

[WORLD: last building glows] Next module is the last. We turn the castle into a product: tenants, keys, plans, metering, the map room, and a folder that answers a buyer's hardest questions. And we run the final drill. [pause]

[END CARD: Module 12 · The Royal Charter] See you there. [ADVANCE]
