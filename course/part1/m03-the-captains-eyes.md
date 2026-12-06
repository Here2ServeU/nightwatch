# Module 3 · The Captain's Eyes (v0.3.0)

**Part 1 · The Night Watch on Your Laptop**
**Block added:** the captain's eyes / it looks around / read-only enrichment from the Kubernetes API
**Recording day:** Part 1, Block 1 · **Sections:** 8

---

## S3.1.1 · Look, but never touch

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with castle, two blocks lit | learner can sort verbs into "look" and "touch" | none |

### Script

[FACE] Right now our captain gets an alarm that says, a shell opened in pod web. That's like a smoke alarm that says, smoke, somewhere. Useful, but not enough. Today the captain learns to look around. And it learns the most important rule of this whole course: look, but never touch. [ADVANCE]

[IPAD: concrete] Picture a museum guard at night. The guard can walk every room, shine a flashlight on every painting, read every label, and check every door. But the guard is not allowed to move a painting, repaint a wall, or take anything home. Looking is the job. Touching is not. [pause]

[IPAD: picture] In Kubernetes, what you're allowed to do is written in a permission system called RBAC. That stands for role-based access control. [BUILD: two columns] On one side, the look verbs. Get, list, and watch. On the other side, the touch verbs. Create, patch, update, and delete. [pause]

[BUILD: arrow from captain to look column only] Our captain gets only the look verbs on the cluster. Get a pod. List events. Watch nodes. That's it. The captain can see almost everything, and change almost nothing. [pause]

[FACE] Why so strict? Let's imagine the opposite. Say we give our AI agent permission to delete pods, because it might be handy someday. Now imagine an attacker figures out how to trick the AI. We'll learn exactly how attackers try that in Module Six. The attacker no longer needs to break into your cluster. They just need to fool your security tool, and your security tool does the damage for them. [pause]

That's why the permissions of an AI agent are the real safety limit. Not the prompt. Not the model. The permissions. A model can be fooled. A permission cannot be talked out of. [POP: permissions are the real limit] [pause]

[IPAD: castle] So in our castle, the captain has sharp eyes and no hands. The hands belong to the guards, who live far away in their own building, with their own very short list of jobs. We build them in Module Eight. [pause]

[FACE] There's exactly one small exception. The captain is allowed to create one kind of thing: a request form, called a NightWatchAction, inside its own namespace. Think of it as the captain writing a note and putting it in the guards' mailbox. The captain can write the note. It cannot do what the note says. That's the whole design in one picture. [pause]

[IPAD] Let me sort a few real verbs with you. Reading a pod's details? Look. Listing the last ten events for a pod? Look. Adding a label to a pod? Touch. Deleting a pod? Touch. Reading a secret? That one's tricky. It's a look verb, but secrets hold passwords, so our captain doesn't get it at all. Looking at the wrong things can also be dangerous. [pause]

[FACE] This is called least privilege. Give every part exactly the permissions it needs to do its job, and nothing more. You will hear me say it in almost every module, because almost every security breach I've studied gets worse because something had more power than it needed. [pause]

[RECALL: Is reading a secret allowed for our captain?] Quick check. Is our captain allowed to read secrets? [pause] No. It's a look verb, but it's the wrong thing to look at. Next, let's read the real permission file. [ADVANCE]

## S3.1.2 · Read the captain's permission slip

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`deploy/helm/nightwatch/templates/agent.yaml`), Terminal | NightWatch installed; terminal ready for `kubectl auth can-i` | can-i delete pods as the agent returns "no"; can-i get pods returns "yes" | "yes" for delete: you edited the role, reinstall with `make up` · error impersonating: you need cluster-admin on your kind cluster (default) |

### Script

[FACE] Every part of our castle carries a permission slip. Today we read the captain's slip line by line, and then we ask Kubernetes directly what the captain can and cannot do. [ADVANCE]

[VS CODE: agent.yaml top] Open deploy, helm, nightwatch, templates, agent dot yaml. The comment at the top says it plainly: the night watch captain, read-only on the cluster, may only create NightWatchAction requests. Let's check that the file keeps that promise. [pause]

[ZOOM: kind: ServiceAccount] First, a ServiceAccount called nightwatch agent. A ServiceAccount is an identity for a program, the way your login is an identity for you. Our captain's pod runs as this identity. [pause]

[ZOOM: kind: ClusterRole name: nightwatch-agent-read] Next, a ClusterRole called nightwatch agent read. Cluster means it applies across every namespace. Read the rules with me. Pods, events, nodes, namespaces, ServiceAccounts: get, list, watch. Deployments, ReplicaSets, StatefulSets, DaemonSets: get, list, watch. VulnerabilityReports from Trivy, and PolicyReports from Kyverno: get, list, watch. [pause]

[FACE] Every single verb is a look verb. And notice what's missing. No secrets. No configmaps. No create, patch, or delete anywhere in this role. [pause]

[ZOOM: ClusterRoleBinding] Then a binding. A role is a list of permissions. A binding hands that list to someone. This one hands the read role to our captain's ServiceAccount. [pause]

[ZOOM: kind: Role name: nightwatch-agent-requests] And now the one exception. A Role, not a ClusterRole. That means it only works inside our own nightwatch namespace. Resources: nightwatchactions. Verbs: create, get, list, watch, and patch. The captain can write notes into the guards' mailbox, and update its own notes when a human approves. Nothing else. [pause]

[TERMINAL] Now let's not trust the file. Let's ask Kubernetes. There's a wonderful command called can-i. [ZOOM: kubectl auth can-i get pods -A --as system:serviceaccount:nightwatch:nightwatch-agent] kubectl auth can-i, get pods, across all namespaces, as the captain's ServiceAccount. [DEMO: yes] Yes. The captain can look at pods. [pause]

[ZOOM: kubectl auth can-i delete pods -A --as system:serviceaccount:nightwatch:nightwatch-agent] Now the same, but delete pods. [DEMO: no] No. The captain cannot delete a pod anywhere in the cluster. [pause]

[ZOOM: kubectl auth can-i get secrets -A --as system:serviceaccount:nightwatch:nightwatch-agent] Get secrets? [DEMO: no] No. [ZOOM: kubectl auth can-i create nightwatchactions -n nightwatch --as system:serviceaccount:nightwatch:nightwatch-agent] And create nightwatchactions in the nightwatch namespace? [DEMO: yes] Yes. Exactly what we designed. [pause]

[YOU DO: run the four can-i checks] Your turn. Run those four checks. Say the answer before you press enter, then see if you were right. [pause]

[CHECKPOINT: yes, no, no, yes] Your answers should be yes, no, no, yes. If delete pods says yes, someone changed the role. Reinstall with make up and check again. If you get an error about impersonating, your user isn't an admin. On a fresh kind cluster you are, so this usually means you're pointed at a different cluster. Run kubectl config current context to check. [pause]

[FACE] Here's a habit I want you to keep for life. Never trust a permission file by reading it. Read it, then test it with can-i. Files can have typos. Templates can surprise you. Kubernetes' answer is the truth. [pause]

[FACE] One more thing worth knowing. Kubernetes adds up every role bound to an identity. So if someone binds a second, bigger role to our captain somewhere else, this file would still look clean. That's another reason can-i is the truth: it adds up everything the captain really has, from every binding, everywhere in the cluster. [pause]

[FACE] Recap. The captain has a ServiceAccount, a read-only ClusterRole, and one tiny Role for writing request notes in its own namespace. And we proved it with can-i. Next, let's give those sharp eyes something to look at. [ADVANCE]

## S3.2.1 · What a good detective notices

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| iPad board, VS Code (`models.py` Enrichment) | board with a room sketch; models.py scrolled to Enrichment | learner can name four enrichment fields and why each matters | none |

### Script

[FACE] An alarm tells us where to look. Enrichment is what we find when we look. Today we decide what a good detective should notice, before we write a single line of code. [ADVANCE]

[IPAD: concrete] A detective walks into a room where an alarm went off. A good detective doesn't just say, yep, alarm. They notice things. Whose room is this? Was the window open? Who has a key? What happened here in the last hour? Those details turn an alarm into a story. [pause]

[IPAD: picture] Our captain does the same with a pod. [BUILD: pod in center, six arrows out] Whose pod is this? That's the owner. Pods usually belong to something bigger, like a ReplicaSet, which belongs to a Deployment. Which identity does it run as? That's the ServiceAccount, the pod's key ring. Which images does it run? Is it privileged? Does it use the host's network? And what happened to it recently? Those are events. [pause]

[VS CODE: models.py Enrichment] Open models dot py and find Enrichment. Every field we just drew is here. Owner kind and owner name. Service account. Images, a list, because a pod can run several containers. Labels. Recent events. Privileged, true or false. Host network, true or false. [pause]

[FACE] Let's talk about why each one matters, because a field nobody uses is just noise. [pause]

[IPAD] The owner tells us blast radius. If the pod belongs to a Deployment with ten replicas, one bad pod might mean ten bad pods. It also tells our guards what to scale down later. [pause]

[IPAD] The ServiceAccount tells us what an attacker could do next. If this pod's key ring can read secrets, an attacker inside it can too. When we revoke tokens in Module Eight, this is the name we revoke. [pause]

[IPAD] The images tell us where the code came from. Your own registry? A random public image? An image name that looks like a miner? The image is often the first clue. [pause]

[IPAD] Privileged and host network tell us how close the attacker is to the whole node. A normal pod is like a guest room. A privileged pod is like a guest room with a master key to the building. We'll spend the whole next lesson on that. [pause]

[IPAD] And events tell us the recent story. Was this pod just restarted five times? Did it just pull a new image? Events often explain an alarm in one line. [pause]

[FACE] Notice what we did not collect. No secrets. No file contents from inside the container. No environment variables. Those often hold passwords. A good detective collects enough to understand, and nothing that would be dangerous to carry around. That's also good for cost: less data sent to an AI later means fewer tokens and a smaller bill. [pause]

[FACE] And one more principle. Enrichment can fail, and that must be fine. The pod might already be gone. The API might be slow. Our captain must still create the incident with whatever it has. A detective who refuses to file a report because one door was locked is not much use. [pause]

[RECALL: Which field tells us what to revoke later?] Before we code it: which enrichment field tells us what to revoke later? [pause] The ServiceAccount. Now let's see the captain's eyes in Python. [ADVANCE]

## S3.2.2 · The captain's eyes in code

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`agent/nightwatch/enrich.py`, `tests/conftest.py`), Terminal | venv active in `agent/` | `pytest tests/test_pipeline.py -q` passes | ImportError kubernetes: reinstall with `pip install -e ".[dev]"` |

### Script

[FACE] Now we read the code that gives our captain eyes. It's short, it's careful, and it shows a trick that makes the whole thing testable without a real cluster. [ADVANCE]

[VS CODE: enrich.py top] Open agent, nightwatch, enrich dot py. The comment at the top repeats our rule: the agent's ServiceAccount can only get, list, and watch. It cannot change anything. [pause]

[ZOOM: class ClusterReader(Protocol)] First, something called ClusterReader. It's a Protocol, which in Python means a promise about shape. Anything that has a read pod function and a pod events function counts as a ClusterReader. The captain doesn't care who answers, only that someone does. [pause]

[ZOOM: class KubeReader] Then KubeReader, the real one. When it starts, it tries the in-cluster config first. That's how a pod inside Kubernetes finds its ServiceAccount token automatically. If that fails, it uses your kubeconfig file, which is handy on a laptop. [ZOOM: read_namespaced_pod] read pod calls read namespaced pod. A look verb. [ZOOM: except ApiException] If the pod is gone or unreadable, it logs a short note and returns None. No crash. [pause]

[ZOOM: list_namespaced_event field_selector limit=10] pod events lists events for this one pod, and only the last ten. Small and cheap. [pause]

[ZOOM: def enrich] Now the enrich function itself. Read the first line carefully. If there's no reader, or no namespace, or no pod in the alert, return a small Enrichment with just the image. That's the locked door case. We still file the report. [pause]

[ZOOM: owners[0]] Then we pull the owner from owner references. [ZOOM: privileged = any(...)] And here's the privileged check: if any container in the pod asks for privileged mode, we mark the whole pod privileged. One master key is enough to worry about. [ZOOM: host_network] Host network comes from the pod spec. [pause]

[FACE] Now the trick. Because the captain only needs something shaped like a ClusterReader, our tests can hand it a fake one. No cluster needed. [pause]

[VS CODE: conftest.py FakeReader] Open tests, conftest dot py, and find FakeReader. It returns a pod owned by a ReplicaSet called web dash seven d nine f eight, running as the web ServiceAccount, with one image, and a privileged flag we can switch on and off. It even returns one event: started container web. [pause]

[VS CODE: test_pipeline.py] Now open test pipeline dot py. Several tests build a castle with reader equals FakeReader. When they run the pipeline, the captain looks through the fake eyes, and we can check exactly what it saw. [pause]

[TERMINAL] Let's run them. [ZOOM: python -m pytest tests/test_pipeline.py -q] python dash m pytest, tests slash test pipeline, dash q. [DEMO: passed] All green. [pause]

[YOU DO: run the pipeline tests, then flip privileged] Your turn. Run them. Then a small experiment: in conftest, change FakeReader's default privileged to True, and run the tests again. Watch which ones change. Then change it back. [pause]

[CHECKPOINT: tests pass with the default] With the default, everything passes. If Python can't import kubernetes, your package install is old. Run pip install dash e, dot, dev again inside the agent folder. [pause]

[FACE] Why does this matter beyond tests? Because the same pattern makes the code safe to change. If tomorrow we want to read pods from a cache instead of the API, we write a new ClusterReader, and nothing else changes. Small promises between parts make big systems easy to grow. [pause]

[FACE] Recap. KubeReader looks, never touches. Enrich fills in owner, ServiceAccount, images, privileged, host network, and events, and still works when a door is locked. And a fake reader lets us test all of it on a laptop. Next, the most dangerous field on that list. [ADVANCE]

## S3.3.1 · The guest with a master key

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| iPad board, VS Code (`agent/nightwatch/rules.py` shell rule) | board with hotel sketch | learner can explain why a shell in a privileged pod is more serious | none |

### Script

[FACE] Not every shell in a container is equally scary. A shell in a normal pod is a problem. A shell in a privileged pod can be a disaster. Today you'll understand exactly why, and see how our captain already treats them differently. [ADVANCE]

[IPAD: concrete] Picture a hotel. Each guest gets a key card that opens one room. If a stranger steals that card, they can mess up one room. Bad, but contained. Now picture a guest who was given a master key card, the kind the hotel staff use. If a stranger steals that one, they can open every room, the storage closets, and the office. [pause]

[IPAD: picture] A container is supposed to be a room. [BUILD: node as building, pods as rooms] The node is the building. Normally, a container can only see its own room. Its own files, its own processes, its own network. Kubernetes and Linux build those walls. [pause]

[BUILD: one pod with a master key] A privileged container has the master key. It can see the node's devices, load kernel features, and in many cases, step right out of its room into the whole building. Host network is a cousin of that: the pod uses the node's own network, so it can listen and talk as if it were the node. [pause]

[FACE] So imagine the alarm: someone opened a shell in a container. If that container is a normal room, the attacker is in one room. If it's privileged, the attacker may already have the whole building. Same alarm. Very different danger. [pause]

[VS CODE: rules.py shell rule] Let's see how our captain already knows this. Open agent, nightwatch, rules dot py, and find the shell rule. [ZOOM: risky = bool(enrichment and (enrichment.privileged or enrichment.host_network))] Risky equals: we have enrichment, and the pod is privileged or uses the host network. [pause]

[ZOOM: severity=Severity.HIGH if risky else Severity.MEDIUM] If it's risky, severity is high. If not, medium. [ZOOM: proposed_action=ActionName.QUARANTINE_POD if risky else ActionName.NOTIFY] And look at the action. A risky shell gets quarantine. A normal shell gets notify, which just tells a human. [pause]

[FACE] Why not quarantine every shell? Because engineers do open shells to debug, and a security tool that blocks every engineer gets switched off by Friday. We save the automatic action for the case where waiting is too dangerous. Good security is also good manners. [pause]

[ZOOM: blast_radius ... (privileged, can reach the node)] And look at blast radius. When it's risky, the sentence adds: privileged, can reach the node. That's the enrichment turning into plain words a human can act on at two in the morning. [pause]

[FACE] By the way, this is rule-based triage. No AI yet. These rules are the castle's backup brain. In Module Four we add an AI that can reason about far more situations, but these simple rules stay forever, as the safety net when the AI is slow, down, or out of budget. [pause]

[IPAD] And how do we stop privileged pods from showing up in the first place? In Module Nine we add Kyverno, a rule-keeper that raises its own alarm whenever someone creates a privileged pod. Detect it when it starts, and detect it when someone uses it. Two watchtowers looking at the same danger from two sides. [pause]

[RECALL: Same alarm, privileged pod: what action does the rule pick?] Check yourself. A shell opens in a privileged pod. What action do our rules pick? [pause] Quarantine. Now let's watch that happen with a real privileged pod. [ADVANCE]

## S3.3.2 · Demo: the same alarm, two very different stories

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, Browser (incidents JSON) | `make demo` run; port-forward to agent on 8080 | two incidents: one medium with notify, one high with quarantine_pod and `privileged: true` | privileged pod rejected: the playground namespace has a pod security label, remove it for this demo only · no enrichment: the agent is not in-cluster mode, check `NIGHTWATCH_IN_CLUSTER=true` |

### Script

[FACE] Time for the demo. We'll trigger the same alarm twice. Once in a normal pod, once in a privileged pod. Then we'll read what the captain saw, and what it decided. [ADVANCE]

[TERMINAL] First, a normal pod. [ZOOM: make attack-shell] Make attack-shell. This opens a shell in the web pod in the playground. [pause]

[TERMINAL] Now a privileged pod. This is for learning only, in the playground. Never run privileged pods like this in a real environment. [ZOOM: kubectl -n playground run root-box --image=busybox:1.36 --restart=Never --overrides='{"spec":{"containers":[{"name":"root-box","image":"busybox:1.36","command":["sleep","3600"],"securityContext":{"privileged":true}}]}}'] kubectl run root box, busybox, sleeping, with privileged true in its security context. [pause]

[ZOOM: kubectl -n playground wait --for=condition=Ready pod/root-box] Wait for it to be ready. [ZOOM: kubectl -n playground exec root-box -- sh -c id] Then open a shell in it. [pause]

[TERMINAL] Now let's read the captain's memory. [ZOOM: curl -s localhost:8080/api/incidents | python3 -m json.tool | less] Curl the incidents API and page through it. [pause]

[DEMO: incident for web] First the web pod. Look at enrichment. Owner kind: none, because we started it directly. Images: nginx. Privileged: false. Host network: false. Now triage. Severity: medium. Proposed action: notify. Summary: someone opened an interactive shell inside a running container. [pause]

[DEMO: incident for root-box] Now root box. Enrichment says privileged: true. And triage: severity high. Proposed action: quarantine pod. And the blast radius sentence says, privileged, can reach the node. [POP: same alarm · different story] Same alarm. Different story. The captain's eyes made the difference. [pause]

[FACE] Let's slow down and read those two incidents like an on-call engineer at two in the morning. The first one says medium, notify. That means: look at this tomorrow morning, unless you know nobody should be in that pod. The second one says high, quarantine, can reach the node. That means: something is already being done, and you should look now. [pause]

Same watchtower. Same rule. Same command typed into a shell. The only difference was what the captain saw when it looked around. That is why enrichment comes before intelligence. An AI without good facts is just guessing, and guessing confidently is worse than not guessing at all. [pause]

[FACE] Did the pod actually get quarantined? Not yet, and that's on purpose. The captain wrote a note into the guards' mailbox, but we haven't built the guards. And even when we do, dry run is on by default. Let's peek at the mailbox anyway. [pause]

[TERMINAL] [ZOOM: kubectl -n nightwatch get nightwatchactions] kubectl get nightwatchactions. You may see one request, with action quarantine pod and target root box. A note waiting for the guards. In Module Eight, they'll read it. [pause]

[YOU DO: run both attacks and compare the incidents] Your turn. Run both attacks, then find both incidents and compare the enrichment and triage side by side. [pause]

[CHECKPOINT: medium/notify and high/quarantine_pod] You should see one medium incident with notify, and one high incident with quarantine pod and privileged true. If Kubernetes refuses to create the privileged pod, the playground has a pod security label from an earlier experiment. For this demo only, remove it, and put it back after. If enrichment is empty, the agent isn't running in cluster mode. The lesson notes show the setting to check. [pause]

[TERMINAL] Clean up now. Privileged pods should never be left running. [ZOOM: kubectl -n playground delete pod root-box] Delete root box. [pause]

[FACE] Recap. One alarm, two pods, two very different decisions, because the captain could see who owns the pod and how much power it has. And not one thing in the cluster was changed by the captain. [ADVANCE]

## S3.4.1 · Prove the brain cannot write

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`scripts/check-secure.sh`), Terminal | NightWatch installed | `make check-secure` prints all green checks | red "agent can …": a values change widened the role, run `git diff deploy/` · root pod warning: a custom image without a non-root user |

### Script

[FACE] We've said many times that the captain cannot change anything. Today we turn that sentence into a test you can run any time, with one command. Because a security promise you can't check is just a hope. [ADVANCE]

[VS CODE: check-secure.sh] Open scripts, check secure dot sh. The comment says: stays secure. The brain cannot write, and nothing runs as root. Two promises. Let's read how each one is checked. [pause]

[ZOOM: SA="system:serviceaccount:$NS:nightwatch-agent"] First, it builds the captain's full identity name. System, service account, nightwatch, nightwatch agent. [pause]

[ZOOM: for verb in "delete pods" "patch pods" "create clusterrolebindings" "get secrets"] Then it loops over four dangerous things. Delete pods. Patch pods. Create cluster role bindings, which is how someone gives themselves admin power. And get secrets. [ZOOM: kubectl auth can-i] For each one, it asks can-i as the captain. If the answer is yes, it prints a red warning, because that should never be true. If the answer is no, it prints a green check. [pause]

[FACE] Notice we test the dangerous verbs, not the safe ones. A test that only checks the happy path will never catch the day someone adds one sneaky line to a role. [pause]

[ZOOM: runAsNonRoot] The second promise. It reads every NightWatch pod and checks run as non root. If any pod might run as root, it says so in red. Our Helm helpers set run as non root, read-only root filesystem, no privilege escalation, and drop all capabilities on every NightWatch container. This check proves they stuck. [pause]

[ZOOM: exit $ok] And at the end, the script exits with zero if everything passed, or one if anything failed. That exit code is how CI knows to stop a bad change. We use this same script in our pipeline in Module Five. [pause]

[TERMINAL] Let's run it. [ZOOM: make check-secure] Make check dash secure. [DEMO: green checks] Agent cannot delete pods. Agent cannot patch pods. Agent cannot create cluster role bindings. Agent cannot get secrets. All NightWatch pods run as non-root. [pause]

[YOU DO: make check-secure] Your turn. Run it and read each line out loud. [pause]

[CHECKPOINT: five green checks] You should see five green checks. If you see a red line about the agent, something widened its role. Run git diff on the deploy folder to see what changed. If you see a root warning, a custom image somewhere doesn't set a non-root user. Our Dockerfiles create a user with ID ten thousand and one for exactly this reason. [pause]

[FACE] Why check root at all, if Kubernetes already has pod security labels? Because labels can be changed, namespaces can be created without them, and custom images can sneak in. Defense in depth again. The label stops most mistakes. The check catches the rest. [pause]

[FACE] Now let's connect this to the bigger picture. When a company buys a security product, their engineers ask one question again and again: what can your thing do in my cluster? Most vendors answer with a long document. You can answer with one command and five green checks. That's the difference between saying you're secure and showing it. [pause]

[FACE] Run it whenever you change anything in the chart. It takes a few seconds. [pause]

[FACE] Recap. One script, two promises, five checks, and an exit code our pipeline will use. Next, we break it on purpose, so you see the check catch a real mistake. [ADVANCE]

## S3.4.2 · Lab: widen the role, catch it, fix it, teach it

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`templates/agent.yaml`), Terminal | clean git tree; NightWatch installed | check-secure goes red after the change and green after the revert | helm upgrade fails: YAML indentation, compare with `git diff` · still red after revert: run `./scripts/install.sh` again |

### Script

[FACE] This is our lab. We'll make a mistake on purpose, the kind of mistake real teams make on a busy Friday, and watch our check catch it. Then we fix it and teach it back. [ADVANCE]

[FACE] The story goes like this. Someone on the team says, wouldn't it be easier if the agent could just delete bad pods itself? Let's give it delete on pods. It's one line. [pause]

[VS CODE: agent.yaml ClusterRole] Open templates, agent dot yaml, and find the nightwatch agent read ClusterRole. In the first rule, the one for pods and events, change the verbs from get, list, watch to get, list, watch, delete. Save. [pause]

[TERMINAL] Apply the change. [ZOOM: ./scripts/install.sh] Run the install script. Helm upgrades the release in place. [pause]

[TERMINAL] Now run our check. [ZOOM: make check-secure] [DEMO: red line] And there it is. A red triangle. Agent can delete pods, should not. And the command exits with a failure. [POP: caught] Caught. [pause]

[YOU DO: add delete, install, run check-secure] Your turn. Make the same change, apply it, and watch the check turn red. [pause]

[FACE] Imagine this check running on every pull request. That change would never reach your cluster. Someone would have to explain why the AI needs delete, and the answer would be, it doesn't. The guards have it. [pause]

[TERMINAL] Now let's fix it the right way. [ZOOM: git checkout -- deploy/helm/nightwatch/templates/agent.yaml] git checkout, dash dash, and the file path. That puts the file back exactly as it was. Then install again. [ZOOM: ./scripts/install.sh] [ZOOM: make check-secure] And check again. [DEMO: all green] All green. [pause]

[CHECKPOINT: red after the change, green after the revert] Your check went red after the change and green after the revert. If Helm fails to upgrade, it's almost always indentation in the YAML. Compare your file with git diff. If it's still red after the revert, run the install script one more time. [pause]

[FACE] Let me name the lesson in this lab, because it's bigger than one role. The most dangerous changes are small, reasonable-sounding, and made by kind people in a hurry. You don't defend against them with lectures. You defend against them with checks that run every time, and fail loudly. You just built one. [pause]

[FACE] Let's light up the map. [WORLD: captain's eyes lit · 3 of 12 blocks built] Three blocks built. A watchtower that sees. A ledger that remembers. And a captain with sharp eyes and no hands, proven by a check that catches mistakes. [pause]

[CARD: Teach it back] Teach-back. Sixty seconds. Explain the museum guard who can look but never touch. Explain the hotel guest with a master key, and why a shell in a privileged pod is scarier. And show one command: make check-secure, with its five green checks. [pause]

[FACE] Keep this pattern for every project. [pause]

[FACE] Your tiny next step, under five minutes: run kubectl auth can-i dash dash list as the captain, and read through everything it can do. You'll see the whole permission slip in one screen. [pause]

[RECALL: What are the look verbs?] For next lesson's warm-up: name the three look verbs. [pause] Get, list, and watch. [pause]

[WORLD: next building glows] Next module is the one many of you have been waiting for. Our captain gets a brain. We bring in an AI to explain every alarm in plain words, and we build it so it can't be fooled into doing harm, can't run up your bill, and keeps working even when the AI is down. [pause]

[END CARD: Module 4 · The Captain's Judgment] See you there. [ADVANCE]
