# Module 9 · More Watchtowers (v0.9.0)

**Part 2 · The Production Castle**
**Block added:** more watchtowers / it sees more / Kubernetes audit events, Trivy Operator VulnerabilityReports, Kyverno PolicyReports
**Recording day:** Part 2, Block 2 · **Sections:** 8

---

## S9.1.1 · One tower is not a castle

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with castle, eight blocks lit, three empty tower outlines | learner can match each new tower to the question it answers | none |

### Script

[FACE] So far, our castle has one watchtower. Falco watches what programs do inside containers. That's powerful, but it can't see everything. Today we add three more towers, each looking at the castle from a different angle. [ADVANCE]

[IPAD: concrete] Think about how a well-run building stays safe. There are cameras in the hallways that see people moving. There's a sign-in book at the front desk that records who came in and which office they visited. There's a building inspector who checks, once in a while, whether the wiring is old or the fire exits are blocked. And there are house rules, posted on the wall, like no smoking and no propping open the fire door. Each one catches things the others miss. [pause]

[IPAD: picture] Our castle gets the same four kinds of eyes. [BUILD: tower 1, Falco] Falco is the hallway camera. It sees what programs do right now. [BUILD: tower 2, audit] The Kubernetes audit log is the sign-in book. It records who asked the Kubernetes API to do what. Who opened a shell into a pod. Who gave someone admin rights. Who read a secret. [BUILD: tower 3, Trivy] Trivy is the building inspector. It scans every running image for known holes, called vulnerabilities, from public lists. [BUILD: tower 4, Kyverno] And Kyverno posts the house rules, and writes a report every time something breaks one. No privileged containers. Always set limits. Never use the latest tag. [pause]

[FACE] Why do we need all four? Let's walk one attack through them. An attacker steals a developer's credentials. Falco sees nothing yet, because no strange program has run. But the audit log sees the stolen account create a cluster role binding, giving itself admin. Then the attacker starts a privileged pod. Kyverno flags it: house rule broken. The pod uses an old image with a known hole, and Trivy reports it. Then the attacker opens a shell, and Falco shouts. Four towers, four chances to catch the same attacker, at four different moments. [pause]

[IPAD: castle] And here's the beautiful part of the design we built in Part One. Every tower speaks a different language, but each one gets a small translator, and every translator produces the same Alert shape. So the captain, the ledger, the library, the bell, and the guards don't change at all. We just add towers. [pause]

[FACE] We already wrote those translators. They live in the sources folder: falco, audit, trivy, and kyverno. Today we connect the new towers to the castle, and watch each one raise its first alarm. [pause]

[FACE] We'll also talk about something every security team struggles with: too many alarms. More towers means more shouting. A castle that shouts all day is a castle nobody listens to. So this module ends with tuning: making the towers shout less, but shout about the right things. [pause]

[FACE] One cost note. Trivy and Kyverno are free and open source, and they run inside your cluster, so they use some CPU and memory. On kind, that's your laptop. In the cloud, it's a small slice of your nodes. We'll keep an eye on it with make cost. [pause]

[RECALL: Which tower answers "who gave someone admin rights?"] Quick check. Which tower answers: who gave someone admin rights? [pause] The audit log, the sign-in book. Let's read its translator. [ADVANCE]

## S9.1.2 · The sign-in book: Kubernetes audit events

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`agent/nightwatch/sources/audit.py`, `scripts/attack-rbac.sh`), Terminal | NightWatch running | after `make attack-rbac`, an incident with rule "Cluster-wide RBAC change" and severity high | curl fails: the agent port-forward did not start, run the script again |

### Script

[FACE] Every request to the Kubernetes API can be written to an audit log. Today we teach the captain to read that sign-in book, and to pick out the few lines that really matter. [ADVANCE]

[FACE] First, a reality check. The audit log is huge. Every controller, every node, every kubectl get, writes lines. Thousands per minute in a busy cluster. If we turned every line into an incident, we'd drown. So our translator's main job is to ignore almost everything. [pause]

[VS CODE: audit.py top] Open sources, audit dot py. [ZOOM: RISKY_RESOURCES] Risky resources: cluster role bindings, role bindings, cluster roles, and secrets. [ZOOM: RISKY_VERBS] Risky verbs: create, update, patch, delete, escalate, bind, and impersonate. [ZOOM: SYSTEM_PREFIXES] And system prefixes: the accounts Kubernetes uses to run itself, like kube system service accounts, controller managers, and nodes. [pause]

[ZOOM: if user.startswith(SYSTEM_PREFIXES): return None] Rule one: if a system account did it, ignore it. Kubernetes managing itself isn't news. [pause]

[ZOOM: is_exec = resource == "pods" and subresource in {"exec", "attach"}] Rule two: is it a person opening a shell into a pod? That's exec or attach. [ZOOM: is_rbac_change] Rule three: is it a risky verb on a risky resource? Changing who can do what, or touching secrets. [ZOOM: if not (is_exec or is_rbac_change): return None] If neither, ignore it. Ninety-nine lines out of a hundred end here. [pause]

[ZOOM: rule/severity branches] For the lines we keep, we name them in plain words. Interactive exec into pod: medium. Cluster-wide RBAC change: high, because cluster roles reach every namespace. A secret changed: medium. A namespace role change: medium. [ZOOM: message=f"{user} {verb} {resource}/{name}"] And the message reads like a sentence: who, did what, to which thing. [pause]

[FACE] Notice this tower and Falco can both see a shell. Falco sees the shell program start inside the container. The audit log sees the person who asked for it. Together, you know both what happened and who did it. [pause]

[FACE] How do audit events reach the captain? On a laptop with kind, there's no audit webhook set up, so our demo script posts the exact event the API server would send. In the cloud, each provider writes audit logs to its own logging service: CloudWatch on EKS, Cloud Logging on GKE, and Log Analytics on AKS. Our Terraform modules turn those on. Then you forward them to the captain's ingest endpoint, or use Falco's cloud audit plugins. The install runbook shows both paths. [pause]

[VS CODE: attack-rbac.sh] Here's the demo. Open scripts, attack rbac dot sh. It opens a port forward to the captain, and posts an audit event: user intern at example dot com, verb create, resource cluster role bindings, name give me admin. [pause]

[TERMINAL] [ZOOM: make attack-rbac] Run it. [DEMO: {"incidents": ["..."]}] The captain answers with a new incident ID. [ZOOM: curl -s localhost:8080/api/incidents | python3 -m json.tool | head -40] Read it. Rule: cluster-wide RBAC change. Severity: high. And the triage: someone changed who is allowed to do what in the cluster, with the action notify. [pause]

[FACE] Why notify, and not quarantine? Because there's no pod to isolate, and removing a role binding could break a real system if the change was planned. This is a human decision. The runbook, RBAC change dot md, tells them exactly what to check: was it planned, who received the role, and what was done with it. [pause]

[YOU DO: run attack-rbac and read the incident] Your turn. Run it, and find the incident. Then try one more: edit the script to use the user system colon kube controller manager, run it, and see that no incident is created. [pause]

[CHECKPOINT: high-severity RBAC incident; system user ignored] You should see a high incident for the intern, and nothing for the system user. If curl fails, the port forward didn't start in time. Run the script again. [pause]

[FACE] Recap. The sign-in book is loud, so the translator ignores system accounts and keeps only shells and permission changes. And it names the person in every message. Next, the building inspector. [ADVANCE]

## S9.2.1 · The building inspector: known holes in running images

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`agent/nightwatch/reports.py`, `sources/trivy.py`) | board with an inspector and a checklist | learner can explain why reports are polled and how duplicates are avoided | none |

### Script

[FACE] Not every danger is an attack in progress. Some dangers are doors left unlocked. Today we add a building inspector that checks every running image for known holes, and we teach the captain to read the inspector's reports without hearing the same news twice. [ADVANCE]

[IPAD: concrete] A building inspector doesn't wait for a fire. They walk through, check the wiring, check the smoke detectors, and write a report. Old wiring, item three. Blocked exit, item five. The report doesn't mean the building is burning. It means fix these before it does. [pause]

[IPAD: picture] In the software world, holes in libraries are found every day and published in public lists, each with an ID called a CVE. [BUILD: image with layers, some red] Your image might contain a library that was safe when you built it, but has a known hole today. The Trivy Operator runs inside your cluster, looks at every running workload's image, compares it with those public lists, and writes a VulnerabilityReport for each one. Critical count, high count, and the details. [pause]

[FACE] Notice the difference from Falco. Falco shouts the moment something happens. Trivy writes a report and updates it from time to time. Reports aren't events. They're documents that sit in the cluster. So instead of listening, our captain reads them every few minutes. That's called polling. [pause]

[VS CODE: reports.py top] Open agent, nightwatch, reports dot py. The comment explains it: reports are cluster objects, not events, so we poll them and remember what we already raised, by uid and resource version, to avoid duplicate incidents. [pause]

[ZOOM: TRIVY = (...)] The address of Trivy's reports: aquasecurity dot github dot io, v one alpha one, vulnerability reports. [pause]

[ZOOM: class ReportWatch self.seen] ReportWatch keeps a set called seen. [ZOOM: def _key ... uid@resourceVersion] Each report gets a key made of its unique ID and its resource version. The resource version changes every time the report changes. So a report that hasn't changed has the same key, and we skip it. A report that got updated, because a new hole was found, gets a new key, and we raise it. [pause]

[FACE] That's how we avoid the most annoying thing a security tool can do: telling you the same old news every five minutes. You hear about a report once, and again only if it changes. [pause]

[ZOOM: async def poll_reports interval=300] Poll reports runs every three hundred seconds, five minutes. [ZOOM: list_cluster_custom_object] It lists Trivy's reports across the cluster, with the captain's read-only permission from Module Three. [ZOOM: except ApiException: continue] If Trivy isn't installed, it simply skips it. Towers are optional. The castle still runs without them. [pause]

[VS CODE: sources/trivy.py] And the translator, sources, trivy dot py. [ZOOM: if critical == 0 and high == 0: return None] No critical or high holes? No alarm. Lower-severity findings belong in a weekly review, not in your night watch. [ZOOM: severity = CRITICAL if critical else HIGH] Any critical? Critical. Otherwise high. [ZOOM: raw workload] And we keep the workload name, so a rollback recommendation knows what to point at. That's the fix we made before Module Seven. [pause]

[FACE] And what does the captain decide? For a critical hole, the rules propose recommend rollback, which rings the bell. For high, notify. Never quarantine. A known hole isn't an active attack. Shutting down a working service over a report would cause the very outage we're trying to prevent. [pause]

[RECALL: How does the captain avoid raising the same report twice?] Check yourself. How does the captain avoid raising the same report twice? [pause] It remembers each report's uid and resource version. Let's raise the towers. [ADVANCE]

## S9.2.2 · Raise the towers: make watchtowers

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`scripts/watchtowers.sh`), Terminal | NightWatch running; laptop has 8 GB+ free memory for Docker | `kubectl get vulnerabilityreports -A` lists reports; `kubectl get clusterpolicy` lists 4 nightwatch policies | Trivy scans slow: first scan downloads its database, wait several minutes · Helm repo errors: check internet access |

### Script

[FACE] Today we raise two towers at once, the building inspector and the house rules, with one command. Then we wait for the inspector's first reports. [ADVANCE]

[VS CODE: watchtowers.sh] Open scripts, watchtowers dot sh. [ZOOM: helm repo add aqua, kyverno] It adds two official Helm repositories. [ZOOM: trivy-operator --version 0.25.0 --set trivy.ignoreUnfixed=true] It installs the Trivy Operator at a pinned version, into a namespace called nightwatch watchtowers, with ignore unfixed turned on. [pause]

[FACE] Ignore unfixed is a deliberate choice. Some holes have no fix yet. Reporting them at night just makes noise, because nobody can do anything about them. We only want alarms we can act on. Your security team can still review unfixed holes on a regular schedule. [pause]

[ZOOM: kyverno --version 3.3.4] Then Kyverno, also at a pinned version. [ZOOM: kubectl apply -f policies/kyverno/] And then our castle rules. Pinned versions everywhere, so the castle you build today is the castle you build next month. [pause]

[TERMINAL] Run it. [ZOOM: make watchtowers] This takes a few minutes. Kyverno starts several controllers, and Trivy prepares to download its vulnerability database. [DEMO: green check] Watchtowers up: trivy operator, kyverno, castle rules. [pause]

[TERMINAL] Let's check the house rules first. [ZOOM: kubectl get clusterpolicy] Four NightWatch policies. Disallow privileged, require limits, disallow latest tag, and protect quarantine label. [pause]

[TERMINAL] Now the inspector. The first scan downloads its database and then scans every running image, so give it several minutes. [ZOOM: kubectl get vulnerabilityreports -A] Then list the reports. One per workload. Look at the columns: critical, high, medium, low. [pause]

[TERMINAL] Let's look inside one. [ZOOM: kubectl -n playground get vulnerabilityreports -o wide] Pick the one for the web pod, running nginx. You might see some high or critical counts, or none. It depends on the image version and today's public lists. Whatever you see is real. [pause]

[TERMINAL] Now, did the captain notice? The poller runs every five minutes. [ZOOM: curl -s localhost:8080/api/incidents | python3 -m json.tool | grep -A3 '"source": "trivy"'] If any report has critical or high holes, you'll find an incident with source trivy, rule vulnerable image running, and a message like: this image, so many critical, so many high. If none of your images have fixable critical or high holes right now, there's no incident, and that's good news. Use make attack cve from Module Seven to see the flow anyway. [pause]

[YOU DO: raise the towers and find one report] Your turn. Run make watchtowers, wait for the first scan, and open one vulnerability report. [pause]

[CHECKPOINT: reports listed, four policies] You should see reports, and four cluster policies. If scans seem stuck, the first database download can take a while on a slow connection. Wait, then list again. If Docker runs out of memory, give it at least eight gigabytes for this module. [pause]

[TERMINAL] And make cost, to see what the towers added. [ZOOM: make cost] The requests in the nightwatch namespace didn't change, because the new towers live in their own namespace. That's on purpose: you can see and limit what each part of the castle uses. [pause]

[FACE] And remember that these two towers are separate products with their own release cycles. Pinning their versions in our script is what lets you upgrade them on purpose, in a pull request, with the gate inspector watching, instead of being surprised by a change on a random Tuesday. [pause]

[FACE] Recap. One script, two towers, pinned versions, only fixable holes, four house rules, and a captain that reads the inspector's reports every five minutes. Next, the house rules in detail. [ADVANCE]

## S9.3.1 · House rules: audit first, enforce later

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, VS Code (`policies/kyverno/castle-rules.yaml`, `sources/kyverno.py`) | castle-rules.yaml open | learner can explain the difference between Audit and Enforce | none |

### Script

[FACE] Every castle has rules. The trick is introducing them without breaking everything on the first day. Today you'll read our four house rules, and learn the gentle way to roll out rules in a real company. [ADVANCE]

[IPAD: concrete] Imagine a school decides that, starting next month, every student must wear a name badge. A smart principal doesn't lock the doors on the first morning and turn away every student without a badge. First, for a few weeks, teachers just write down who forgot. Everyone gets reminded. Then, once nearly everyone has a badge, the rule becomes strict. [pause]

[IPAD: picture] Kyverno works the same way. [BUILD: two switches] Every rule has a mode. Audit means: allow it, but write it in a report. Enforce means: refuse it at the door. [pause]

[VS CODE: castle-rules.yaml first rule] Open policies, kyverno, castle rules dot yaml. The first comment says it: Kyverno policies in audit mode. Breaking one creates a PolicyReport result, which NightWatch turns into an incident. Switch to enforce when ready. [pause]

[ZOOM: nightwatch-disallow-privileged] Rule one: disallow privileged. [ZOOM: severity high] Severity high. [ZOOM: validationFailureAction: Audit] Mode audit. [ZOOM: exclude namespaces kube-system nightwatch falco] It skips kube system, our own namespace, and Falco, because Falco needs privilege to watch the kernel. [ZOOM: message] And look at the message. Privileged containers can take over the node. Remove security context privileged. A good rule explains why, and what to do. [pause]

[ZOOM: nightwatch-require-limits] Rule two: require limits. Every container must set CPU and memory limits. The message: set limits so one pod cannot burn the whole bill. That's stays affordable, written as a house rule. A pod without limits is how a crypto miner eats your whole node. [pause]

[ZOOM: nightwatch-disallow-latest-tag] Rule three: no latest tag. Pin image versions. Latest makes every deploy a surprise. You wrote a runbook for this one in Module Six. [pause]

[ZOOM: nightwatch-protect-quarantine-label] And rule four is different. Protect quarantine label. Its mode is enforce, from day one. Why the exception? Because it protects something we already rely on: our quarantine. If someone could remove the label, the isolation room would have a back door. [ZOOM: exclude responder and cluster-admin] Only the responder and cluster admins can change it. [pause]

[FACE] So the plan for a real company is: start every new rule in audit. Let NightWatch collect the reports for a couple of weeks. Fix what's flagged, team by team. Then flip each rule to enforce, one at a time. Rules that protect the castle's own safety, like the quarantine label, can start strict. [pause]

[VS CODE: sources/kyverno.py] Now the translator. Open sources, kyverno dot py. [ZOOM: if result not in {"fail", "error"}: return None] Kyverno reports every result, including passes. We only want fails and errors. [ZOOM: KYVERNO_SEVERITY] The policy's own severity becomes ours. [ZOOM: rule=f"{policy}/{rule}"] And the rule name combines the policy and the rule, like nightwatch disallow privileged slash privileged containers. [pause]

[VS CODE: reports.py from_policy_reports] And in reports dot py, policy reports contain many results. Each result gets its own key, the report's key plus its position, so each broken rule is raised once. [pause]

[FACE] Notice what we've built. The house rules don't just block. They report. And every report becomes an incident the captain can explain, with a runbook behind it. Rules, evidence, and advice in one loop. [pause]

[RECALL: Which mode allows the action but writes a report?] Check yourself. Which mode allows the action, but writes a report? [pause] Audit. Let's break some house rules. [ADVANCE]

## S9.3.2 · Demo: break the house rules on purpose

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal | towers raised; `make demo` run | PolicyReport in playground shows fail results; incidents with source kyverno appear within 5 minutes; removing a quarantine label as a normal user is denied | no PolicyReport yet: background scans take a minute, list again · label removal allowed: you are cluster-admin, use `--as` a normal user |

### Script

[FACE] Today we play the careless developer. We'll create a pod that breaks two house rules, watch Kyverno write it down, watch the captain turn it into an incident, and then try to sneak out of a quarantine. [ADVANCE]

[TERMINAL] Here's our careless pod. An image with the latest tag, and no resource limits. [ZOOM: kubectl -n playground run sloppy --image=nginx:latest --restart=Never] kubectl run sloppy, image nginx colon latest. [pause]

[FACE] Notice: Kubernetes allowed it. That's audit mode. Nobody's work was blocked. But the rule-keeper was watching. [pause]

[TERMINAL] Give Kyverno's background scan a minute, then look at the reports. [ZOOM: kubectl -n playground get policyreport] A policy report in the playground. [ZOOM: kubectl -n playground get policyreport -o yaml | grep -B2 -A6 'result: fail'] Look for result fail. Two of them, for our sloppy pod. One from nightwatch disallow latest tag, and one from nightwatch require limits. Each with the message we wrote. [pause]

[TERMINAL] Now the captain. Its poller runs every five minutes. [ZOOM: curl -s localhost:8080/api/incidents | python3 -m json.tool | grep -B2 -A8 '"source": "kyverno"'] Two new incidents with source kyverno. Rule: nightwatch disallow latest tag slash no latest, and nightwatch require limits slash limits. Severity medium. Action notify. A gentle reminder, not an alarm bell. [pause]

[FACE] And if your AI is on, the summary will use your runbook from Module Six. Pin the version that's actually running. That's the library paying off. [pause]

[TERMINAL] Now let's test the one strict rule. Quarantine the sloppy pod by hand, the way the guards would. [ZOOM: kubectl -n playground label pod sloppy nightwatch.io/quarantine=true] [pause]

[TERMINAL] Now pretend to be a normal developer, not an admin, and try to remove the label. Kubernetes lets admins test as another user with dash dash as. [ZOOM: kubectl -n playground label pod sloppy nightwatch.io/quarantine- --as=dev@example.com] [DEMO: admission webhook denied the request: This pod is quarantined by NightWatch. Ask an admin to release it.] Denied. This pod is quarantined by NightWatch. Ask an admin to release it. [POP: no back door] No back door. [pause]

[FACE] Wait, wouldn't a normal developer also be stopped by their own permissions? Maybe, if your RBAC is tight. But in many real clusters, developers can edit pods in their namespaces. This rule holds even then. Defense in depth, one more time. [pause]

[TERMINAL] Clean up. As admin, remove the label, then delete the pod. [ZOOM: kubectl -n playground label pod sloppy nightwatch.io/quarantine- && kubectl -n playground delete pod sloppy] [pause]

[YOU DO: create the sloppy pod, find the reports and incidents, test the sticky label] Your turn. Create the sloppy pod, find both fail results, find both incidents, then quarantine it and try to escape as a normal user. [pause]

[CHECKPOINT: two fails, two incidents, escape denied] You should see two fail results, two kyverno incidents, and a denied escape. If there's no policy report yet, Kyverno's background scan takes a moment. If the label removal is allowed, you forgot the dash dash as flag. As an admin, you're excluded from the rule. [pause]

[FACE] Think about how this feels for the developer who made the sloppy pod. Their work wasn't blocked. They got a clear, polite message about what to fix and why, with a runbook link. That's how you get teams to follow security rules willingly: make the right thing easy, and explain the reason. People resist rules that only say no. They follow rules that teach. [pause]

And for the one rule that does say no, the quarantine label, the message tells them exactly what to do next: ask an admin. Even a refusal should point to a way forward. [pause]

[FACE] Recap. Audit mode didn't block anyone, but recorded everything. The captain turned the records into gentle incidents with runbook advice. And the one rule that protects our own quarantine stood firm. Next: how to keep four towers from shouting all day. [ADVANCE]

## S9.4.1 · Too many alarms: the art of tuning

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`values.yaml` falco rules, `sources/falco.py` priority map) | board with a "boy who cried wolf" sketch | learner can name three ways NightWatch reduces noise and one way to tune further | none |

### Script

[FACE] Here's a secret about security work that nobody puts on a poster. The biggest danger often isn't the attack you didn't see. It's the attack you did see, buried under a thousand alarms nobody read. Today we talk about tuning. [ADVANCE]

[IPAD: concrete] You know the story of the boy who cried wolf. He shouted wolf so many times when there was no wolf, that when a real wolf came, nobody listened. The village didn't fail because it had no warning. It failed because it had too many false ones. [pause]

[IPAD: picture] Security teams call this alert fatigue. [BUILD: a pile of alarms, one red one buried] When most alarms are noise, people stop reading them. They mute the channel. They approve without reading. And the one real alarm slips by. More towers can make this worse, unless we design for it. [pause]

[FACE] Let's list what our castle already does to keep the noise down. You've built every one of these. [pause]

[IPAD: list] One: the translators drop low-value alarms. Falco's informational and debug priorities never become incidents. The audit translator ignores system accounts and keeps only shells and permission changes. Trivy only raises critical and high, and only fixable ones. Kyverno only raises fails. [pause]

[IPAD: list] Two: duplicates are suppressed. Reports are raised once per change, using uid and resource version. [pause]

[IPAD: list] Three: the right volume for the right risk. A shell in a normal pod is notify. A miner is quarantine. A permission change is notify with high severity. A broken house rule is a gentle medium notify. Not everything rings the bell. [pause]

[IPAD: list] And four: the budget. A flood of alarms can't burn your AI wallet. After the cap, rules take over. [pause]

[FACE] Now, how do you tune further, in your own castle? The golden rule: tune at the source, not at the end. If a Falco rule fires a hundred times a day for something your team does on purpose, don't teach the captain to ignore it. Change the Falco rule. Add an exception for that namespace, or that process, in the custom rules section of values dot yaml. That way the noise never enters the castle at all, and you don't spend tokens on it. [pause]

[VS CODE: values.yaml customRules] Look at our own shell rule. [ZOOM: container_entrypoint and proc.vpid != 1] It already avoids the most common false alarm: a container's own start script, which is often a shell. Only shells started later, by exec, count. That one condition removes a whole category of noise. [pause]

[FACE] A good habit for any team: once a week, look at your incidents and sort them into three piles. Real and useful. Real but not useful at night. And false. Then fix the source of the last two piles. After a few weeks, the castle gets quiet, and when it does speak, everyone listens. [pause]

[FACE] And here's a number to watch. In Module Ten we'll put the count of incidents per source on a dashboard. If one tower suddenly shouts ten times more than usual, that's either an attack or a misconfiguration. Both deserve a look. [pause]

[RECALL: Where should you tune a noisy rule: the source or the captain?] Check yourself. Where should you tune a noisy rule? [pause] At the source. Stop the noise before it enters the castle. Now let's put all four towers to work at once. [ADVANCE]

## S9.4.2 · Lab: one attacker, four towers, and teach it back

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, Browser (dashboard) | towers raised; `make demo` run; dashboard port-forward on 3000 | incidents from falco, audit and kyverno for the same story appear in the dashboard | missing kyverno incident: wait for the 5-minute poll · no falco alarm: the exec ran before Falco saw the container, run the exec again |

### Script

[FACE] Our lab replays the attack story from the start of this module, step by step, and watches each tower catch its piece. One attacker, four towers. [ADVANCE]

[FACE] The story: a stolen account grants itself admin, starts a privileged pod, and opens a shell in it. Let's play every step, safely, in the playground. [pause]

[TERMINAL] Step one: the stolen account grants itself admin. [ZOOM: make attack-rbac] The sign-in book tower catches it. Cluster-wide RBAC change, high. [pause]

[TERMINAL] Step two: the attacker starts a privileged pod, with an unpinned image and no limits. [ZOOM: kubectl -n playground run root-box --image=busybox:latest --restart=Never --overrides='{"spec":{"containers":[{"name":"root-box","image":"busybox:latest","command":["sleep","3600"],"securityContext":{"privileged":true}}]}}'] Kyverno will record three broken house rules: privileged, latest tag, and no limits. [pause]

[TERMINAL] Step three: a shell. [ZOOM: kubectl -n playground exec root-box -- sh -c id] Falco catches the shell. And the captain's eyes see privileged: true, so the rules propose quarantine, and the guards rehearse it in dry run. [pause]

[TERMINAL] Now wait a few minutes for the poller, then open the map room. [ZOOM: kubectl -n nightwatch port-forward svc/nightwatch-dashboard 3000:3000] [BROWSER: dashboard] [DEMO: incidents from several sources] Read the list from the bottom up. A high RBAC change by the intern. Medium house-rule breaks for root box. And a high shell in root box, contained. One story, told by four towers. [pause]

[FACE] Imagine reading that list at nine in the morning. You don't need to dig through four tools. The castle already lined up the story: who got power, what they built, and what they did with it. That's what a security platform is for. [pause]

[FACE] And all of it, with dry run on and nothing harmed. Four towers caught one attacker, and you watched every step. [pause]

[TERMINAL] Clean up. [ZOOM: kubectl -n playground delete pod root-box && make demo] [pause]

[YOU DO: replay the attack story] Your turn. Play all three steps, then find each tower's incident in the dashboard. [pause]

[CHECKPOINT: incidents from audit, kyverno and falco] You should see incidents from audit, kyverno, and falco. If kyverno is missing, wait for the five-minute poll. If falco is missing, run the exec again, because Falco sometimes needs the container to be fully started. [pause]

[FACE] And notice how little new code this module needed. The translators and the poller were small. Everything else, the captain, the ledger, the library, the bell, the guards, and the dashboard, worked unchanged. That's the payoff of designing one shared shape early. When you design the middle of a system well, growing its edges is cheap. [pause]

[FACE] Let's light up the map. [WORLD: more watchtowers lit · 9 of 12 blocks built] Nine blocks built. The castle now has a hallway camera, a sign-in book, a building inspector, and house rules, all speaking one language to one captain, and tuned to shout only when it matters. [pause]

[CARD: Teach it back] Teach-back. Sixty seconds. Name the four towers and the question each one answers. Explain audit first, enforce later, with the school badge story. And tell the boy who cried wolf, and where you'd tune a noisy rule. [pause]

[FACE] Your tiny next step: run kubectl get vulnerabilityreports dash A, and find the workload in your cluster with the most critical holes. Under five minutes. [pause]

[RECALL: Name the four towers] For next time: name all four towers. [pause] Falco, audit, Trivy, and Kyverno. [pause]

[WORLD: next building glows] Next module, we watch the watchers. Metrics, traces, a promise called an SLO, and an alert that wakes us if the night watch itself gets slow. Then we try to break the captain on purpose, and prove nothing is lost. [pause]

[END CARD: Module 10 · The Night-Watch Log] See you there. [ADVANCE]
