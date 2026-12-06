# Module 8 · The Guards' Hands (v0.8.0)

**Part 2 · The Production Castle**
**Block added:** the guards' hands / it closes the gate / responder operator, NightWatchAction CRD, tiered allowlisted actions, dry run and kill switch
**Recording day:** Part 2, Block 1 · **Sections:** 8

---

## S8.1.1 · Work orders in a tray: why a request object

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with castle, seven blocks lit, guards' building outlined | learner can give two reasons a request object is safer than a direct call | none |

### Script

[FACE] For seven modules, our captain has been writing notes and dropping them in the guards' mailbox. Today the guards finally read them. This is the only part of NightWatch that can change your cluster, so we're going to build it slowly and carefully. [ADVANCE]

[IPAD: concrete] Picture a hospital. A doctor doesn't walk into the pharmacy and grab medicine off the shelf. The doctor writes an order. The order goes into a tray. A pharmacist picks it up, checks it against the patient's record and the rules, and only then prepares the medicine. If something looks wrong, the pharmacist refuses. Every order is on paper, so anyone can see what was asked, who asked, and what happened. [pause]

[IPAD: picture] Our castle works the same way. [BUILD: captain writes, tray, guard reads] The captain writes a work order called a NightWatchAction. It goes into a tray, which is our nightwatch namespace. The guard, called the responder, picks it up, checks it against its own rules, and only then acts. Or refuses. [pause]

[FACE] Why not let the captain call the guard directly, like a phone call? Four reasons, and each one is a principal engineer reason. [pause]

[IPAD] One: everything is visible. A work order is a real Kubernetes object. Anyone with access can type kubectl get nightwatchactions and see every request, its target, whether it was approved, and how it ended. Phone calls leave no trace. [pause]

[IPAD] Two: it survives restarts. If the guard is down when the order arrives, the order waits in the tray. When the guard comes back, it reads it. No lost actions, no double actions. [pause]

[IPAD] Three: Kubernetes guards the tray. We use Kubernetes permissions to decide who can write orders, who can approve them, and who can carry them out. The captain can write. The guard can read and update status. Nobody else needs access. [pause]

[IPAD] Four: the shape is checked at the door. A work order must match a strict form, called a schema. If the action isn't one of our six, Kubernetes itself refuses the order before any of our code even sees it. [pause]

[FACE] That fourth one is lovely. It means even if a bug in our captain tried to write an order for delete namespace, the Kubernetes API server would say no. Another wall, built by the platform, for free. [pause]

[IPAD: castle] So in castle words: the captain writes, the tray holds, the bell asks, and the guards act. Four separate jobs, four separate places. If any one of them goes wrong, the others still hold. [pause]

[FACE] By the end of this module, you'll have guards that read work orders, check them against their own rulebook, close the gate on a fake miner for real, and leave a record of every step. And you'll have a kill switch that turns every guard action into a rehearsal with one setting. [pause]

[FACE] Keep the hospital picture in mind for this whole module. Doctor, tray, pharmacist. You'll see it in every file we open. [pause]

[RECALL: What happens to an order if the guard is down?] Quick check. If the guard is down when an order arrives, what happens? [pause] It waits in the tray until the guard comes back. Let's look at the form. [ADVANCE]

## S8.1.2 · The work order form: the NightWatchAction CRD

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`deploy/helm/nightwatch/crds/nightwatchaction.yaml`), Terminal | NightWatch installed | a work order with action `delete_namespace` is rejected by the API server | CRD not found: Helm installs CRDs only on first install, run `kubectl apply -f deploy/helm/nightwatch/crds/` |

### Script

[FACE] Today we read the work order form, and then we try to submit a forbidden order. Kubernetes should refuse it before our guards even wake up. [ADVANCE]

[VS CODE: nightwatchaction.yaml top] Open deploy, helm, nightwatch, crds, nightwatch action dot yaml. CRD means custom resource definition. It teaches Kubernetes a new kind of object. After this file is applied, Kubernetes knows what a NightWatchAction is, the same way it knows what a pod is. [pause]

[ZOOM: group nightwatch.io scope Namespaced] Group: nightwatch dot io. Scope: namespaced, so orders live inside a namespace, our tray. [ZOOM: shortNames: [nwa]] A short name, n w a, so you can type kubectl get n w a. [pause]

[ZOOM: subresources status] Subresources: status. This splits each order into two halves. The spec is what was asked. The status is what happened. The captain writes the spec. The guards write the status. Different permissions for different halves. [pause]

[ZOOM: additionalPrinterColumns] Printer columns decide what kubectl get shows: action, target, approved, phase, and age. One glance tells you the state of every order. [pause]

[ZOOM: required] Now the schema. Required fields: incident ID, tenant ID, action, tier, target, and expires at. An order without a target or an expiry is not an order. [pause]

[ZOOM: action enum] And here's the wall. Action has an enum. Quarantine pod, delete pod, scale to zero, cordon node, revoke service account tokens, recommend rollback. Six words. Nothing else is accepted. [ZOOM: tier enum auto ask] Tier: auto or ask. There's no never tier, because never actions can't be written down at all. [ZOOM: target maxLength 253] Target, at most two hundred fifty-three characters, the longest name Kubernetes allows. [ZOOM: approved default false, dryRun default true] And approved defaults to false. Dry run defaults to true. Safe defaults, even in the form. [pause]

[TERMINAL] Let's try to break it. I've prepared a bad order in the lesson notes. It's a NightWatchAction with action delete namespace and target production. [ZOOM: kubectl apply -f bad-order.yaml] Apply it. [DEMO: The NightWatchAction "evil" is invalid: spec.action: Unsupported value: "delete_namespace"] Rejected. Unsupported value: delete namespace. Kubernetes refused it at the door. [POP: refused at the door] [pause]

[TERMINAL] Now let's see a real one. Make a fake miner. [ZOOM: make attack-miner] Then list orders. [ZOOM: kubectl -n nightwatch get nwa] There it is. Action quarantine pod. Target cpu burner. Approved true, because quarantine is auto. And a phase, which we'll explain in a moment. [pause]

[YOU DO: submit the bad order, then list real ones] Your turn. Try the bad order from the notes. Watch it get rejected. Then run the miner and list the real order. [pause]

[CHECKPOINT: bad order rejected, real order listed] You should see the rejection, and one real order. If Kubernetes says it doesn't know the kind NightWatchAction, the CRD wasn't installed. Helm only installs CRDs the first time. Apply the crds folder directly with kubectl apply. [pause]

[FACE] Notice we now have three walls against a dangerous action word. The AI's answer is checked against our allowlist. The captain only writes known actions. And the API server refuses unknown actions. Any one of them would stop it. All three make it boring. [pause]

[FACE] And because orders are ordinary Kubernetes objects, every tool your team already uses works on them. Dashboards, audit logs, backup tools, even kubectl describe. You didn't build a special system to learn. You taught Kubernetes one new word. [pause]

[FACE] Recap. A CRD teaches Kubernetes a new kind of object. Spec is what was asked, status is what happened. Required fields, a six-word action list, safe defaults, and a forbidden order refused at the door. Next, the guards' own permission slip. [ADVANCE]

## S8.2.1 · A locksmith with a short list of doors

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`templates/responder.yaml`), Terminal | NightWatch installed | can-i as the responder: patch pods yes, delete deployments no, create clusterrolebindings no | none |

### Script

[FACE] The guards are the only part of NightWatch that can change things. So their permission slip is the most important file in this whole project. Today we read it line by line, and test every important line. [ADVANCE]

[IPAD: concrete] Imagine hiring a locksmith for an emergency. You don't hand them the master key to your whole building. You give them a written list: you may change the lock on these three doors, and nothing else. If they try another door, the building's security stops them. [pause]

[VS CODE: responder.yaml] Open templates, responder dot yaml. The comment says: the guards' hands, the only component with write rights, and only these verbs. Let's check that promise. [pause]

[ZOOM: nightwatchactions get list watch patch] Rule one: work orders. Get, list, watch, and patch. The guards read orders and mark them. [ZOOM: nightwatchactions/status get patch] Rule two: the status half of orders. That's where the guards write what happened. [pause]

[ZOOM: pods get patch delete] Rule three: pods. Get, patch, and delete. Patch is how we add the quarantine label. Delete is for the ask-tier delete pod action. Notice: no create. The guards can never start a new pod. [pause]

[ZOOM: nodes get patch] Rule four: nodes. Get and patch, for cordon. No delete. The guards can never remove a node. [pause]

[ZOOM: deployments/scale get patch] Rule five: deployments, but only the scale subresource. The guards can change the number of replicas, and nothing else about a deployment. They can't change its image, its settings, or delete it. [pause]

[ZOOM: networkpolicies get create] Rule six: network policies. Get and create, so the guards can create our quarantine policy in a namespace. No delete, no update. They can lock the room, but they can't rewrite someone else's walls. [pause]

[ZOOM: secrets list delete] Rule seven: secrets. List and delete, for revoking long-lived ServiceAccount tokens. I want to be honest about this one. In Kubernetes, listing secrets returns their contents. That's a real power. It's why revoke tokens is an ask-tier action, and why it's listed in our known risks document, with a plan to make it optional or narrower. Writing down your own weak spots is part of being trustworthy. [pause]

[ZOOM: events create] And events, create, so the guards can leave notes Kubernetes shows in kubectl describe. [pause]

[TERMINAL] Now we test it. As the responder. [ZOOM: kubectl auth can-i patch pods -A --as system:serviceaccount:nightwatch:nightwatch-responder] Patch pods? [DEMO: yes] Yes. [ZOOM: kubectl auth can-i delete deployments -A --as ...responder] Delete deployments? [DEMO: no] No. [ZOOM: kubectl auth can-i create pods -A --as ...responder] Create pods? No. [ZOOM: kubectl auth can-i create clusterrolebindings --as ...responder] Create cluster role bindings? No. The guards can't promote themselves. [pause]

[YOU DO: run the four responder can-i checks] Your turn. Run those four checks and say the answer before each one. [pause]

[CHECKPOINT: yes, no, no, no] You should get yes, then no, no, no. [pause]

[FACE] Here's a question to ask about every permission you ever grant, to a person, a robot, or an AI. If this identity were stolen tonight, what's the worst thing someone could do with it? For our guards, the honest answer is: quarantine pods, delete pods, scale things down, cordon nodes, and read service account token secrets. That's real damage, which is exactly why the guards accept no inbound traffic, trust no order, and act only on approved, allowlisted requests. Know your worst case, and keep it small. [pause]

[FACE] Recap. Seven rules, each with the fewest verbs that do the job. No create on pods, no delete on nodes or deployments, only the scale part of a deployment, and an honest note about secrets. A locksmith with a short list of doors. Next, the guards' rulebook, and why they trust nobody. [ADVANCE]

## S8.2.2 · Trust nobody: the guards' own rulebook

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`responder/nightwatch_responder/policy.py`, `responder/tests/test_policy.py`), Terminal | venv active in `responder/` | `python -m pytest -q` in responder: 9 passed | ModuleNotFoundError: `pip install -e ".[dev]"` inside responder |

### Script

[FACE] Our guards don't trust the work order. They don't trust the captain. They don't even trust the tier written on the order. Today you'll see why, and read the small rulebook that makes it work. [ADVANCE]

[VS CODE: policy.py docstring] Open responder, nightwatch responder, policy dot py. The comment: the guards' rulebook, pure functions, no cluster calls, fully tested. The responder re-checks everything the agent claims. It trusts nothing. [pause]

[FACE] Pure functions means this file never talks to Kubernetes. It just takes an order and returns a verdict. That's what makes it easy to test and easy to read. Keep your most important logic pure, and keep the risky parts, like API calls, thin. [pause]

[ZOOM: AUTO = {"quarantine_pod"}] At the top, the guards' own lists. Auto: only quarantine pod. [ZOOM: ASK = {...}] Ask: the other five. [ZOOM: PROTECTED_NAMESPACES] And protected namespaces: kube system, kube public, kube node lease, and nightwatch. These lists live in the guards' code, separate from the captain's code. [pause]

[ZOOM: def decide] Now decide. Read the checks in order. [ZOOM: if action not in ALLOWED: refused] Is the action on our allowlist? If not, refused. [ZOOM: namespace protected or missing: refused] Is the namespace protected or missing? Refused, except for cordon node, which targets a node, not a namespace. [ZOOM: if not spec.get("target"): refused] No target? Refused. [ZOOM: if spec.get("denied"): denied] A human denied it? Denied. [pause]

[ZOOM: needs_human = action in ASK] And here's the key line. Needs human is computed from the guards' own ask list. Not from the tier field on the order. [pause]

[FACE] Why does that matter? Imagine an attacker compromises the captain. They write an order for delete pod, and they set tier to auto and approved to true, hoping the guards just obey. But the guards look at their own list, see that delete pod is an ask action, and check for a real approval from a human. Even then, the order still has to pass every other check. A compromised captain can't skip the bell. [pause]

[ZOOM: expired / wait] Then the expiry check from Module Seven, and wait if a human hasn't answered yet. [ZOOM: return Verdict("execute", "allowed")] Only after all of that: execute. [pause]

[VS CODE: test_policy.py] Now the tests. Read their names, because they read like promises. Auto quarantine executes. Unknown action refused. Protected namespace refused. Ask action waits without approval. Silence means no. Denied is final. [ZOOM: test_request_cannot_downgrade_its_own_tier] And my favorite: request cannot downgrade its own tier. A delete pod order with tier auto and approved false. Result: wait. The order lied about its tier, and the guards didn't care. [pause]

[TERMINAL] Run them. [ZOOM: cd responder && python -m pytest -q] [DEMO: 9 passed] Nine passed. [pause]

[YOU DO: write one more lie and test it] Your turn. Write one more test where the order lies. For example, a cordon node order targeting the nightwatch namespace, or a quarantine with an empty target. Predict the verdict first, then run it. [pause]

[CHECKPOINT: tests pass] Your tests should pass. If Python can't find the module, install the responder package inside the responder folder. [pause]

[FACE] This is the same idea banks use with two separate systems that check each other. Neither system can move money alone, and neither trusts the other's paperwork. If one is fooled, the other still says no. In our castle, the captain and the guards check each other the same way. [pause]

[FACE] Recap. The guards' rulebook is pure, short, and suspicious. Their own allowlist, their own tiers, their own protected namespaces, and the expiry, checked on every order, whatever the order claims. Next, how the guards actually close the gate. [ADVANCE]

## S8.3.1 · Locking the room: how quarantine works

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`policy.py` quarantine_policy, `policies/networkpolicy/quarantine.yaml`, `policies/kyverno/castle-rules.yaml` sticky label) | board with a room, a door and a label | learner can explain why quarantine is reversible and why it keeps the pod alive | none |

### Script

[FACE] When the castle finds a crypto miner, why don't we just delete it? Today you'll see why quarantine is smarter, and exactly how the guards lock a pod in place. [ADVANCE]

[IPAD: concrete] Think about a hospital again. When a patient arrives with something contagious, the hospital doesn't send them away. It puts them in an isolation room. The door closes. Nothing goes in or out without care. Doctors can still examine the patient through the window, run tests, and learn what happened. And when it's safe, the door opens again. [pause]

[IPAD: picture] Quarantine in our castle is that isolation room. [BUILD: pod with a label on its door] The guards put a label on the pod: nightwatch dot io slash quarantine equals true. [BUILD: invisible walls around labeled pods] And in that pod's namespace, a network policy says: any pod with this label gets no traffic in, and no traffic out. [pause]

[FACE] Why is that better than deleting? Three reasons. One: the threat stops immediately. The miner can't reach its pool, and an attacker can't reach the pod. Two: the evidence stays. The pod is still running, so you can inspect its files, its processes, and its logs. Delete it, and the evidence disappears. Three: it's reversible. If the captain was wrong, remove the label, and the pod is back to normal in seconds. [pause]

[FACE] That's why quarantine is the one action we let the castle take on its own. Fast, contained, and undo-able. Everything that can't be undone waits for the bell. [pause]

[VS CODE: policy.py quarantine_policy] Let's read the policy. Open policy dot py and find quarantine policy. A NetworkPolicy named nightwatch quarantine. [ZOOM: podSelector matchLabels quarantine true] Pod selector: the quarantine label. [ZOOM: policyTypes Ingress Egress, ingress [], egress []] Policy types: ingress and egress. And both lists are empty. In network policy language, an empty list means nothing is allowed. That's the locked door. [pause]

[VS CODE: policies/networkpolicy/quarantine.yaml] There's a reference copy in policies, network policy, quarantine dot yaml, with a comment explaining it. Removing the label releases the pod. [pause]

[FACE] One important truth: network policies only work if your cluster's network plugin enforces them. On kind version zero point twenty-four and newer, it does. That's why we checked it in Module One. On EKS, our Terraform turns on network policy in the VPC CNI. On GKE, we use Dataplane V2. On AKS, Azure network policy. On OpenShift, it's built in. We set it up on every platform, because a lock that isn't enforced is just a sticker. [pause]

[VS CODE: castle-rules.yaml protect quarantine label] Now, who can remove the label? Open policies, kyverno, castle rules dot yaml, and find nightwatch protect quarantine label. It's set to enforce. It says: if a pod has the quarantine label, and someone tries to change or remove it, deny, unless they're the responder or a cluster admin. [pause]

[FACE] Why? Because the first thing an attacker inside a quarantined pod's namespace might try is removing the label. This Kyverno rule makes the isolation sticky. We'll install Kyverno itself in Module Nine. The rule is waiting for it. [pause]

[FACE] Defense in depth, one more time. [pause]

[FACE] A lock you can undo is a lock you can use. [pause]

[RECALL: Name the three reasons quarantine beats delete] Check yourself. Three reasons quarantine beats delete. [pause] It stops the threat now, it keeps the evidence, and it's reversible. Next, the guards' hands in code. [ADVANCE]

## S8.3.2 · The hands in code, and the kill switch

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`responder/nightwatch_responder/handler.py`, `templates/responder.yaml` env, `values.yaml` safety) | files open | learner can explain the two ways dry run is forced | none |

### Script

[FACE] Today we read the code where the guards actually act, and the kill switch that turns every action into a rehearsal. [ADVANCE]

[VS CODE: handler.py top] Open handler dot py. The guards are built with kopf, a Python framework for Kubernetes operators. An operator is a program that watches objects in Kubernetes and does work when they change. [ZOOM: DRY_RUN_FORCED] At the top, one line: dry run forced, read from an environment variable, defaulting to true. That's the kill switch. [pause]

[ZOOM: on_create on_update on_timer] Three triggers. When an order is created. When an order's spec changes, for example when a human approves it. And a timer every thirty seconds, which is how expiries are noticed. All three call the same reconcile function. One path for every case means fewer surprises. [pause]

[ZOOM: def reconcile] Reconcile. [ZOOM: if status.get("phase") in {...}: return] If the order is already final, stop. [ZOOM: verdict = decide(dict(spec))] Ask the rulebook. [ZOOM: if verdict.decision == "wait"] Wait? Write waiting approval into the status and stop. [ZOOM: if verdict.decision != "execute"] Refused, denied, or expired? Write that phase and the reason, and stop. [pause]

[ZOOM: dry_run = bool(spec.get("dryRun", True)) or DRY_RUN_FORCED] Now the key line. Dry run is true if the order asks for it, or if the kill switch is on. Either one is enough. So the captain can't turn off dry run by writing dry run false on an order, if the guards' own switch says rehearsal. [pause]

[ZOOM: def execute ... run = "All" if dry_run else None] In execute, dry run becomes a Kubernetes feature called server-side dry run. We send the real request, but tell the API server: check everything, permissions, validation, admission rules, but don't save it. So a rehearsal is a real test, not a pretend one. If the real action would fail, the rehearsal fails too. [pause]

[ZOOM: quarantine_pod branch] Quarantine: create the network policy, ignoring already exists, then patch the pod with the label. [ZOOM: delete_pod / scale_to_zero / cordon_node] Delete pod. Scale to zero, through the scale subresource. Cordon node, by setting unschedulable to true. [ZOOM: recommend_rollback] And recommend rollback does nothing in the cluster. It returns a message: open a GitOps pull request to apply. Rollbacks belong in Git, reviewed like any other change. [pause]

[ZOOM: except ApiException → Failed] If Kubernetes refuses anything, the order is marked failed, with the status code and reason. Failures are written down, never hidden. [pause]

[VS CODE: templates/responder.yaml env] Where does the kill switch come from? In the responder template: NIGHTWATCH FORCE DRY RUN equals the Helm value safety dry run. [VS CODE: values.yaml safety] And in values dot yaml, safety, dry run: true. One setting for the whole castle. [pause]

[FACE] So to turn every guard into a rehearsal, during an incident, an upgrade, or when you're nervous, you run one Helm upgrade with safety dry run equals true. The NOTES file the chart prints after install shows you the exact command. A good kill switch is one you can find at three in the morning. [pause]

[FACE] And notice what isn't in this file: no shell commands, no kubectl calls, no strings built into commands. Every action is a typed call to the official Kubernetes client, with a fixed set of fields. There's simply no place for an attacker's text to become a command. [pause]

[RECALL: Can the captain turn off dry run by writing dryRun false?] Check yourself. Can the captain turn off dry run by writing dry run false on an order? [pause] Not if the kill switch is on. Either one forces dry run. Let's see a rehearsal. [ADVANCE]

## S8.4.1 · Demo: a rehearsal you can trust

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal (two tabs) | `make demo` run; dry run on (default) | the order reaches phase Done with `dryRun: true` and a "[dry run]" message; the miner pod can still reach the network | phase stays empty: responder not running, check its pod logs |

### Script

[FACE] Let's watch the guards rehearse. We'll run a fake miner with dry run on, the default, and prove two things: the guards did everything right, and nothing actually changed. [ADVANCE]

[TERMINAL: tab 1] In one tab, follow the guards' log. [ZOOM: kubectl -n nightwatch logs -f deploy/nightwatch-responder] [pause]

[TERMINAL: tab 2] In the other, start the fake miner. [ZOOM: make attack-miner] [pause]

[TERMINAL: tab 1] [DEMO: action ... done (dry_run=True): [dry run] pod playground/cpu-burner isolated] In the guards' log: action done, dry run true, and the message: dry run, pod playground slash cpu burner isolated, all traffic denied. [pause]

[TERMINAL: tab 2] Let's read the order. [ZOOM: kubectl -n nightwatch get nwa] Phase: Done. [ZOOM: kubectl -n nightwatch get nwa <name> -o jsonpath='{.status}'] Status: dry run true, and the same message. [pause]

[TERMINAL] Now let's prove nothing changed. Does the miner pod have the quarantine label? [ZOOM: kubectl -n playground get pod cpu-burner --show-labels] No quarantine label. [ZOOM: kubectl -n playground get networkpolicy] And no quarantine policy in the playground. The API server checked both requests, and saved neither. [pause]

[TERMINAL] And can the miner still reach the network? Let's test from inside it. [ZOOM: kubectl -n playground exec cpu-burner -- wget -qO- -T 5 http://kubernetes.default.svc 2>&1 | head -1] We ask it to reach the Kubernetes service. [DEMO: a response or a TLS error, not a timeout] We get an answer, or a certificate error, which is still an answer. The network path is open. The rehearsal changed nothing. [pause]

[FACE] Three proofs, and all three say the same thing: the decision was made, and nothing was touched. [pause]

[YOU DO: run the miner in dry run and check all three proofs] Your turn. Run the miner, read the order, check the label, check the policies, and test the network. [pause]

[CHECKPOINT: Done, dry run, no label, network open] You should see Done with dry run true, no label, no policy, and an open network. If the phase stays empty, the guards aren't running. Check the responder pod's logs. [pause]

[FACE] Let's also look at what the captain saw. Read the newest incident from the API. Decided by: rules, or llm if your key is set. Proposed action: quarantine pod. Status: contained. From the castle's point of view, the job is done. From the cluster's point of view, nothing changed. That gap is exactly what dry run is for: you get to see every decision the castle would make, with zero risk while you build trust. [pause]

And if you're on a team, this is the perfect moment to show someone. Dry run is the safest possible demo of an automated security response. Nothing can go wrong, and everything is visible. [pause]

[FACE] Why is this rehearsal valuable, and not just a pretend? Because the API server really checked the guards' permissions, really validated the objects, and really ran any admission rules. If the guards were missing a permission, the rehearsal would fail with a forbidden error, and the order would say Failed. So when a rehearsal says Done, you know the real action would work too. [pause]

[FACE] Dry run also protects you while you learn. Every experiment in this course is safe by default. [pause]

[FACE] This is how you should introduce any automated response in a real company. Run it in dry run for a week or two. Read every order. Count how many the captain would have taken, and how many were right. When the numbers make you comfortable, flip the switch. Trust is earned with evidence, not with a demo. [pause]

[FACE] Rehearse first, every time. [pause]

[FACE] Recap. Dry run gives you a real rehearsal: real permission checks, real validation, nothing saved. Done, with dry run true, and proof that nothing changed. Next, we flip the switch, and the guards close the gate for real. [ADVANCE]

## S8.4.2 · Close the gate for real, release it, and teach it back

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal | kind cluster only (never a shared cluster for this demo); `make demo` run | with dry run off: the miner pod gets the label, the policy exists, wget times out; after releasing the label, the network works again; dry run back on | wget still works: kind older than v0.24 does not enforce NetworkPolicy · label removal denied: Kyverno is enforcing the sticky label, remove it as cluster-admin |

### Script

[FACE] This is the moment we've built toward for eight modules. We turn off dry run, on our own laptop cluster only, and watch the guards close the gate on a fake miner. Then we open it again, and turn the safety back on. [ADVANCE]

[FACE] One rule before we start. Only do this on your own kind cluster. Never on a shared or company cluster, until your team has agreed, in writing, after a dry-run trial. [pause]

[TERMINAL] Flip the switch. [ZOOM: HELM_EXTRA="--set safety.dryRun=false" ./scripts/install.sh] Run the install script with safety dry run equals false. The captain and the guards restart with the new setting. [pause]

[TERMINAL] Start the miner. [ZOOM: make attack-miner] And watch the orders. [ZOOM: kubectl -n nightwatch get nwa -w] Phase: Done. [pause]

[TERMINAL] Now the proofs. The label? [ZOOM: kubectl -n playground get pod cpu-burner --show-labels] Nightwatch dot io slash quarantine equals true. The policy? [ZOOM: kubectl -n playground get networkpolicy] Nightwatch quarantine, created by the guards. [pause]

[TERMINAL] And the network. [ZOOM: kubectl -n playground exec cpu-burner -- wget -qO- -T 5 http://kubernetes.default.svc] [DEMO: wget: download timed out] Timed out. [POP: gate closed] The gate is closed. The miner is alive, the evidence is intact, and it can't talk to anything. [pause]

[TERMINAL] Now let's release it, as the cluster admin, the way the runbook says. [ZOOM: kubectl -n playground label pod cpu-burner nightwatch.io/quarantine-] Remove the label with a minus at the end. Then test again. [ZOOM: kubectl -n playground exec cpu-burner -- wget -qO- -T 5 http://kubernetes.default.svc] The network answers again. Reversible, in one command. [pause]

[TERMINAL] And the most important step. Turn the safety back on. [ZOOM: HELM_EXTRA="--set safety.dryRun=true" ./scripts/install.sh] Then clean up with make demo. [pause]

[YOU DO: close the gate, release it, restore dry run] Your turn. On your kind cluster only. Close the gate, prove it, release it, and put dry run back. [pause]

[CHECKPOINT: label, policy, timeout, release, dry run restored] You should see the label, the policy, the timeout, the network back after release, and dry run on again. If wget still works with the label on, your kind version is too old to enforce network policies. Upgrade kind and rebuild the cluster. If removing the label is denied, Kyverno's sticky label rule is active, which is good. Remove it as cluster admin. [pause]

[FACE] Take a second to feel the whole chain. A watchtower heard a footstep. The road carried it. The captain looked, judged, and wrote an order. The tray held it. The guards checked it against their own rulebook. And a gate closed, with a record of every step. Eight modules, one sentence. [pause]

[FACE] Let's light up the map. [WORLD: the guards' hands lit · 8 of 12 blocks built] Eight blocks built. Work orders in a tray, refused at the door if they're wrong. Guards with a short list of doors, their own rulebook, and no trust in anyone. A quarantine that stops the threat, keeps the evidence, and opens with one command. And a kill switch you can find at three in the morning. [pause]

[CARD: Teach it back] Teach-back. Sixty seconds. Explain the pharmacist who checks every order. Explain the isolation room, and why it beats deleting. And show one thing: the wget that times out, then works again after the label is removed. [pause]

[FACE] Your tiny next step: check that dry run is back on. Run helm get values nightwatch dash n nightwatch, and find safety, dry run, true. Under a minute. [pause]

[RECALL: Name the two places that can force dry run] Warm-up for next time: the two places that can force dry run. [pause] The order's dry run field, and the guards' kill switch. [pause]

[WORLD: next building glows] Next module, we add more watchtowers. The castle starts watching who changes permissions, which images have known holes, and who breaks the castle's rules. [pause]

[END CARD: Module 9 · More Watchtowers] See you there. [ADVANCE]
