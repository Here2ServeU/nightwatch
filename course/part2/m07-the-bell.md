# Module 7 · The Bell (v0.7.0)

**Part 2 · The Production Castle**
**Block added:** the bell / it asks the captain / Slack approvals with signature checks and a default-no timeout
**Recording day:** Part 2, Block 1 · **Sections:** 8

---

## S7.1.1 · Cold open: two keys for the vault

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with the Part One castle, six blocks lit, guards' building dark | learner can say which actions are auto and which need a yes | none |

### Script

[FACE] Welcome to Part Two. In Part One, our castle learned to see, remember, explain, and refuse whispers. In Part Two, it learns to act, safely, in the real world. And the very first thing we build is a way for the castle to stop and ask a human. We call it the bell. [ADVANCE]

[IPAD: concrete] In many banks, the vault needs two keys, held by two different people. One person alone can't open it, no matter how senior they are. It's not because anyone is a thief. It's because the cost of a mistake is too high to rest on one person. [pause]

[IPAD: picture] Our castle has actions with small costs and actions with big costs. [BUILD: three shelves] On the top shelf, auto. Quarantine a pod, and notify. Quarantine is like closing a door: it stops the danger right away, and you can open the door again with one command. [BUILD: middle shelf] On the middle shelf, ask first. Delete a pod. Scale a deployment to zero. Cordon a node. Revoke a ServiceAccount's tokens. Recommend a rollback. Each of these can hurt a real service if it's wrong. [BUILD: bottom shelf, locked] And the bottom shelf, never. Delete data. Change cloud permissions. Turn off logging. No AI in our castle will ever do those. [pause]

[FACE] The middle shelf is the two-key vault. The captain holds one key: it can propose the action. A human holds the other key: they say yes or no. Both keys, or the vault stays shut. [pause]

[IPAD: castle] In our castle, the bell rings in Slack, where your team already talks. [BUILD: bell with a message] The message says, in plain words, what happened, how serious it is, which pod, which action the captain proposes, and why. And two buttons: approve, and deny. [pause]

[FACE] And here's the rule that makes the bell safe. [POP: no answer means no] No answer means no. If nobody responds before the timeout, the request expires, and nothing happens. Not because we don't care about the threat, but because a risky action nobody looked at is worse than a quarantined pod waiting until morning. [pause]

[FACE] Notice how the tiers work together. When a fake miner appears at two in the morning, the captain doesn't wait. It quarantines the pod right away, on the top shelf. The miner is cut off. Then, if the captain thinks the deployment should be scaled down too, it rings the bell. The urgent part is handled automatically. The risky part waits for a person. [pause]

[FACE] What you'll build in this module: the message with its buttons, the safe way to store Slack's tokens, a check that proves every button press really came from Slack, and the timeout that turns silence into no. Then we'll press approve, press deny, and stay silent, and watch the castle do the right thing all three times. [pause]

[FACE] One honest note before we start. To receive button presses, Slack must be able to reach your agent over the internet. On a laptop, that means a temporary tunnel. In the cloud, that means a proper address with TLS. I'll show you both paths, and you can also follow the whole module without Slack, using the same requests by hand. [pause]

[RECALL: If nobody answers the bell, what happens?] Quick check. If nobody answers the bell, what happens? [pause] Nothing. The request expires. No answer means no. Let's build the message. [ADVANCE]

## S7.1.2 · What the bell says: the approval message

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`agent/nightwatch/approvals.py`, `dispatch.py`, `pipeline.py` _decide) | files open | learner can trace an ask-tier proposal to a NightWatchAction with approved false and an expiry | none |

### Script

[FACE] Before we connect to Slack, let's read exactly what the bell says, and how a proposal becomes a request waiting for a human. [ADVANCE]

[VS CODE: pipeline.py _decide] Open pipeline dot py and find decide. This is where the captain chooses what happens after triage. [ZOOM: tier = tier_for(action)] First it looks up the tier from our own table, not from anything the AI said. [ZOOM: if action in {NONE, NOTIFY}] None or notify? Send a plain note to Slack if the bell is connected, and stop. [pause]

[ZOOM: namespace_ok] Then two safety checks. Is there a target, like a pod name? And is the namespace allowed? Kube system and our own nightwatch namespace are protected. If either check fails, the captain writes action skipped in the audit book and stops. [pause]

[ZOOM: auto = tier == Tier.AUTO and castle.auto_actions_enabled] Then: is this auto, and are auto actions turned on? [ZOOM: ActionRequest(... approved=auto, dry_run=castle.dry_run)] It builds an action request. Approved is true only for auto. For ask-tier actions, approved starts as false. [pause]

[VS CODE: dispatch.py build_resource] Now dispatch dot py, build resource. This turns the request into a NightWatchAction, a small Kubernetes object. Look at the spec. Incident ID, tenant, action, tier, target namespace, target, a short reason, approved, dry run. [ZOOM: expiresAt] And expires at: now, plus the approval timeout. Fifteen minutes by default. Remember that field. It's how silence becomes no. [pause]

[VS CODE: pipeline.py else branch] Back in decide. For ask-tier actions: [ZOOM: incident.status = IncidentStatus.WAITING_APPROVAL] the incident status becomes waiting approval, [ZOOM: castle.pending[resource] = incident.id] the captain remembers which request belongs to which incident, [ZOOM: await castle.bell.ring] and rings the bell. [pause]

[VS CODE: approvals.py approval_blocks] Now the message itself. Open approvals dot py and find approval blocks. Slack messages are built from blocks. [ZOOM: header] A header: NightWatch needs a yes. [ZOOM: section] A section with the summary in bold, the severity, the pod, the proposed action, and why. [ZOOM: context] A small line: no answer means no, every choice is written to the audit log. We tell the human the rules right in the message. [ZOOM: actions] And two buttons. Approve, styled red because it's the risky choice, and deny. [pause]

[FACE] Why is approve red? Because in this message, approve is the dangerous button. Most apps make yes green. We make the risky choice look risky. Small design choices like that prevent tired clicks at two in the morning. [pause]

[ZOOM: "value": resource] Each button carries one value: the name of the NightWatchAction. Not the action itself. Not the target. Just the name of the request. So even if someone tampered with a button's value, the most they could do is point at a different request that already exists, which the responder still re-checks. [pause]

[VS CODE: SlackBell] And SlackBell. It holds a bot token and a channel name. Ring posts the approval message. Notify posts a plain note. Both through Slack's chat post message API. [pause]

[FACE] And if Slack is down, or the token is wrong? Ringing fails, the error is logged, and the request still waits with its expiry. Silence still means no. A broken bell never turns into a yes. [pause]

[FACE] Let's step back. A proposal from the AI becomes an incident marked waiting, a NightWatchAction with approved false and an expiry, and a Slack message with the facts and two buttons. Nothing has happened in the cluster yet. Everything is waiting for the second key. [pause]

[RECALL: Where does the tier come from: the AI or our table?] Check yourself. Where does the tier come from? [pause] Our own table. Never the AI. Next, let's create the Slack app. [ADVANCE]

## S7.2.1 · Create the Slack app, and keep its keys safe

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Browser (api.slack.com/apps), Face | a Slack workspace where you can install apps; a channel `#nightwatch` | the app is installed with the `chat:write` scope; bot token and signing secret copied into a password manager | can't install apps: ask a workspace admin, or use a free personal workspace [VERIFY: current Slack app setup screens before recording] |

### Script

[FACE] Today we create a small Slack app for our castle. It needs two secrets, and we'll treat them like the keys to the vault, because they are. [ADVANCE]

[FACE] Use a Slack workspace where you're allowed to install apps. If your company's workspace doesn't allow it, create a free personal workspace just for this course. That's what I'd do anyway, so you can experiment without worrying about anyone else. [pause]

[BROWSER: api.slack.com/apps] Go to the Slack API site, apps, and create a new app from scratch. Name it NightWatch, and pick your workspace. [pause]

[BROWSER: OAuth & Permissions] Open OAuth and permissions. Under bot token scopes, add one scope: chat write. That lets the app post messages. That's all it needs. It can't read your messages, can't see your files, and can't invite anyone. Least privilege, even in Slack. [pause]

[BROWSER: Install to Workspace] Install the app to your workspace. Slack shows you a bot user OAuth token, starting with x o x b. That's secret number one. Copy it straight into a password manager, not a text file. [pause]

[BROWSER: Basic Information → Signing Secret] Now open basic information and find the signing secret. That's secret number two. It's how our agent will prove that button presses really came from Slack. Copy it into your password manager too. [pause]

[BROWSER: Slack channel] In Slack, create a channel called nightwatch, and invite the app to it with slash invite at NightWatch. [pause]

[FACE] Before we go further, let's talk about why these two secrets matter so much. The bot token lets anyone post as NightWatch. An attacker with it could post fake alarms, or a fake message saying all clear. The signing secret is even more sensitive. With it, an attacker could forge a button press, and approve an action nobody approved. That's why the signing secret is the true second key of our vault. [pause]

[FACE] So the rules are simple. Never paste them into code, a chat, a document, a screenshot, or a commit. Never show them on screen. They go into a password manager, and then into Kubernetes secrets, and in production, into your cloud's secret manager through External Secrets. [pause]

[BROWSER: Interactivity & Shortcuts] One more setting, and this is where the honest note from the cold open comes in. Open interactivity and shortcuts, and turn it on. Slack asks for a request URL. That's the address Slack calls when someone presses a button. It must be reachable from the internet over HTTPS, and it must end with slash slack slash interactions. [pause]

[FACE] On a laptop, you'll use a temporary tunnel that gives you a public HTTPS address pointing to your port forward. The lesson notes list a few tunnel tools. Use the tunnel only while you're testing, and close it when you're done, because while it's open, part of your laptop is reachable from the internet. In the cloud, in Module Eleven, the agent gets a proper address behind your ingress, with TLS. [pause]

[FACE] And if you can't use Slack at all, that's fine. In the next sections I'll also show you how to approve and deny by hand, the exact same way the button does, so you can follow every step. [pause]

[YOU DO: create the app, add chat:write, install, save both secrets] Your turn. Create the app, add the one scope, install it, invite it to the channel, and save both secrets in your password manager. [pause]

[CHECKPOINT: app installed, two secrets saved] You should have an installed app with only chat write, and two secrets saved safely. If Slack won't let you install apps, ask an admin or use a personal workspace. [pause]

[RECALL: Which secret can forge a button press?] Check yourself. Which of the two secrets could let an attacker forge a button press? [pause] The signing secret. Next, we hand both to our castle, safely. [ADVANCE]

## S7.2.2 · Connect the bell and ring it

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Terminal, Slack window | Slack app from S7.2.1; secrets in a password manager; NightWatch running | an approval message with two buttons appears in #nightwatch after `make attack-cve` | no message: bot not invited to the channel · `not_authed`: the token was not stored, run secrets-dev again |

### Script

[FACE] Now we hand Slack's two secrets to our castle the safe way, restart the captain, and ring the bell for the first time. [ADVANCE]

[TERMINAL] In your terminal, set two environment variables, typed off camera, straight from your password manager. [ZOOM: export SLACK_BOT_TOKEN=... SLACK_SIGNING_SECRET=...] Slack bot token, and Slack signing secret. They live only in this terminal session. [pause]

[VS CODE: secrets-dev.sh slack lines] Remember the secrets script? Open it again. [ZOOM: [[ -n "${SLACK_BOT_TOKEN:-}" ]]] If Slack bot token is set, it's added to the nightwatch secrets object, under the key slack bot token. Same for the signing secret. If they're not set, they're simply left out, and the castle runs without a bell. [pause]

[TERMINAL] Run it. [ZOOM: ./scripts/secrets-dev.sh] Then restart the captain so it reads the new secrets. [ZOOM: kubectl -n nightwatch rollout restart deploy/nightwatch-agent] [pause]

[VS CODE: templates/agent.yaml slack env] How does the captain get them? In the Helm template for the agent, two environment variables, Slack bot token and Slack signing secret, each read from the secret with optional true. Optional means the agent still starts without them. A castle without a bell is still a castle. [pause]

[TERMINAL] Now let's ring the bell. We need an ask-tier action. Our rules propose a rollback when a running image has a critical vulnerability. So we'll report one, the way the Trivy Operator would. [VS CODE: scripts/attack-cve.sh] Here's the script. It posts a vulnerability report for the web deployment in the shop namespace, with one critical and two high vulnerabilities. [pause]

[TERMINAL] [ZOOM: make attack-cve] Make attack cve. [pause]

[SLACK] [DEMO: approval message] And in Slack, in the nightwatch channel: NightWatch needs a yes. The summary in bold, about a running image with known serious vulnerabilities. Severity critical. Proposed action: recommend rollback. The reason. The no-answer-means-no line. And two buttons. [POP: the bell rang] The bell rang. [pause]

[TERMINAL] Let's see the request it's waiting on. [ZOOM: kubectl -n nightwatch get nightwatchactions] A new NightWatchAction for recommend rollback, target web. [ZOOM: kubectl -n nightwatch get nightwatchaction <name> -o yaml] In its spec: approved false, and an expires at time fifteen minutes from now. Waiting for the second key. [pause]

[YOU DO: store the secrets, restart, attack-cve, find the message] Your turn. Store the secrets, restart the captain, run make attack cve, and find your message in Slack. Don't press anything yet. [pause]

[CHECKPOINT: message with two buttons] You should see the message with two buttons. If nothing appears, the app probably isn't in the channel. Type slash invite at NightWatch in the channel and try again. If the agent logs say not authed, the token wasn't stored. Check the variable is set in this terminal and run the secrets script again. [pause]

[FACE] Notice we haven't connected the buttons yet. If you press one right now, Slack will try to call your request URL, and if your tunnel isn't open, nothing happens. That's fine, and in a way, it's the safe default in action. No confirmed yes, no action. [pause]

[FACE] Look at that message once more, and imagine reading it half asleep. Can you decide in ten seconds? What happened, where, how bad, what's proposed, and why. That's the test for every approval message you'll ever design. If a tired human can't decide in ten seconds, the message is too long or too vague. [pause]

[FACE] Recap. Two secrets, from your password manager to a Kubernetes secret, never to a file. An optional setting, so the castle runs with or without a bell. And a real approval message, ringing for a real ask-tier request. Next, we make sure every button press is really from Slack. [ADVANCE]

## S7.3.1 · Is this really from Slack? Signatures, simply

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with an envelope, a wax stamp and a clock | learner can explain why a signature also needs a timestamp | none |

### Script

[FACE] Our captain has a door at slash slack slash interactions. Anyone on the internet who finds that address can knock on it. Today you'll learn how the captain tells a real Slack button press from a fake one. [ADVANCE]

[IPAD: concrete] Imagine you and a friend share a secret word that nobody else knows. When your friend sends you a note, they write the message, then mix it with the secret word in a special way, and write the result at the bottom. When you get the note, you do the same mix with your copy of the secret word. If your result matches theirs, you know two things: the note came from someone who knows the word, and nobody changed the message on the way. [pause]

[IPAD: picture] That's an HMAC signature. [BUILD: message + secret → fingerprint] Slack takes the body of the button press, mixes it with the signing secret using a function called SHA two fifty-six, and sends the resulting fingerprint in a header called X Slack Signature. Our captain does the same mix with its copy of the signing secret. Match? Real. No match? Fake. [pause]

[FACE] The secret word itself never travels. Only the fingerprint does. That's why the signing secret is so precious. If an attacker learns it, they can make fingerprints too. [pause]

[IPAD: picture] Now a sneaky attack. [BUILD: a copied envelope] What if an attacker records a real, valid button press, and sends the exact same message again tomorrow? The fingerprint would still match, because the message and the secret didn't change. That's called a replay attack. [pause]

[BUILD: clock on the envelope] So Slack also puts a timestamp into the mix. The fingerprint covers the time, the body, and the secret together. And our captain refuses any message whose timestamp is more than five minutes away from its own clock. A replay from tomorrow is too old. And if the attacker changes the timestamp, the fingerprint no longer matches. [pause]

[FACE] So the full check has two parts. The time is fresh, within five minutes. And the fingerprint matches, using the time, the body, and our signing secret. Both must pass, or the captain answers four-oh-one and ignores the request. [pause]

[FACE] One more subtle detail. When we compare the fingerprints, we use a special comparison that takes the same amount of time whether the first character is wrong or the last one is. A normal comparison stops at the first difference, and a patient attacker can measure those tiny timing differences to guess a fingerprint one character at a time. The fixed-time comparison closes that door. It's one function call, and it's the kind of detail that separates careful code from code that only looks careful. [pause]

[IPAD: castle] In castle words: the bell's rope can be pulled from outside the walls. So the captain checks the wax seal and the date on every pull. A pull with the wrong seal, or an old date, is ignored, and the gate stays shut. [pause]

[FACE] And here's how it connects to the two keys. The human's key is the button press. The signature is how we know it was really that human, through Slack, right now. Without the signature check, our two-key vault would quietly become a one-key vault, with the key lying on the doorstep. [pause]

[RECALL: Why does the signature include the timestamp?] Check yourself. Why does the signature include the timestamp? [pause] To stop replay attacks. Old messages fail. Let's read the code and try a fake press. [ADVANCE]

## S7.3.2 · The seal check in code, and a forged button press

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`approvals.py` verify_slack_signature, `main.py` slack_interactions, `tests/test_approvals_and_tenants.py`), Terminal | venv active in `agent/`; port-forward to agent on 8080 | signature tests pass; a forged POST returns 401 | 404 instead of 401: the signing secret is not configured, run secrets-dev with it set |

### Script

[FACE] Today we read the seal check, run the tests, and then we play the attacker and forge a button press. The captain should slam the door. [ADVANCE]

[VS CODE: approvals.py verify_slack_signature] Open approvals dot py and find verify Slack signature. [ZOOM: int(timestamp) except ValueError] First, the timestamp must be a number. If not, reject. [ZOOM: if abs(... - ts) > MAX_SKEW_SECONDS] Then, if it's more than three hundred seconds from now, in either direction, reject. [ZOOM: base = b"v0:" + timestamp + b":" + body] Then build the base string exactly the way Slack does: the letters v zero, a colon, the timestamp, a colon, and the raw body. [ZOOM: hmac.new(... sha256)] Mix it with our signing secret using HMAC SHA two fifty-six. [ZOOM: hmac.compare_digest] And compare with the fixed-time comparison. [pause]

[VS CODE: main.py slack_interactions] Now the door itself, in main dot py. [ZOOM: if not settings.slack_signing_secret: 404] If no signing secret is configured, the door answers four-oh-four, not found. A bell that can't verify signatures shouldn't pretend to exist. [ZOOM: if not ok: 401] If the check fails, four-oh-one, bad signature. [ZOOM: parse_interaction] Only after the check passes do we even read which button was pressed. [pause]

[FACE] That order matters. Never parse what you haven't verified. Parsing is where bugs live, and attackers love bugs in parsers. [pause]

[VS CODE: parse_interaction] Parse interaction reads Slack's payload, finds the first button, and maps nightwatch approve to approve, and nightwatch deny to deny. Any other button? None. It returns the decision, the request name, and the Slack user ID of the person who pressed it. [pause]

[VS CODE: main.py approve/deny] Then: approve calls sink approve, deny calls sink deny, each with human colon Slack colon the user ID. And the audit book gets a line, action approved or action denied, with the actor set to that person. Who pressed what, when, in ink. [pause]

[VS CODE: test_approvals_and_tenants.py test_slack_signature_valid_and_invalid] The tests. A correct signature passes. The wrong secret fails. A correct signature from too long ago fails. Three promises, checked on every run. [TERMINAL] [ZOOM: python -m pytest tests/test_approvals_and_tenants.py -k slack -q] [DEMO: passed] [pause]

[TERMINAL] Now let's forge one. With your port forward open, send a fake approval, with a made-up signature. [ZOOM: curl -i -X POST localhost:8080/slack/interactions -H "X-Slack-Request-Timestamp: $(date +%s)" -H "X-Slack-Signature: v0=deadbeef" --data 'payload={"user":{"id":"ATTACKER"},"actions":[{"action_id":"nightwatch_approve","value":"nw-anything"}]}'] [DEMO: HTTP/1.1 401 bad signature] Four-oh-one. Bad signature. The forged press is ignored. [pause]

[TERMINAL] Check the request in the guards' mailbox. [ZOOM: kubectl -n nightwatch get nightwatchactions] Still approved false. Our vault held. [pause]

[YOU DO: run the tests and forge a press] Your turn. Run the Slack tests, then try the forged press. Try one more variation: a valid-looking timestamp from yesterday. Same result. [pause]

[CHECKPOINT: 401 and approved still false] You should get four-oh-one, and the request should still say approved false. If you get four-oh-four instead, the signing secret isn't configured. Set it and run the secrets script again. [pause]

[FACE] Think about what just happened from the attacker's side. They found the door, they knew the exact format of a Slack payload, they even guessed a real request name. And none of it mattered, because they didn't have the secret word. That's what good authentication feels like: knowing how the system works is not enough to fool it. [pause]

And this pattern isn't only for Slack. GitHub webhooks, payment providers, and many other services sign their requests the same way. Once you understand this one check, you can secure any webhook you'll ever build. [pause]

[FACE] Keep this check in every webhook you write. [pause]

[FACE] Recap. Fresh time, matching fingerprint, fixed-time comparison, verify before parsing, and every real decision written in ink with the person's name. Next, the most important part of the bell: what silence means. [ADVANCE]

## S7.4.1 · Silence means no: the timeout that protects you

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`responder/nightwatch_responder/policy.py` decide, `handler.py` on_timer) | board with a permission slip | learner can explain why a timeout must default to no | none |

### Script

[FACE] Here's a question every approval system must answer, and many get wrong. What happens if nobody answers? Today you'll see why our answer is no, and exactly where in the code silence turns into no. [ADVANCE]

[IPAD: concrete] Remember school field trips? The teacher sends home a permission slip. If a parent signs it, the child goes. If the slip doesn't come back, the child stays at school. Nobody assumes yes because a parent was too busy to answer. The unsigned slip means no. [pause]

[IPAD: picture] Our bell works the same way. [BUILD: request with a clock] Every ask-tier request has an expiry time, fifteen minutes by default. Until then, it waits. [BUILD: clock runs out, door stays shut] When the time runs out without a yes, the request is marked expired. And expired is final. A late yes doesn't revive it. If the danger is still real, the captain will raise a fresh request, with fresh facts. [pause]

[FACE] Why not default to yes? Let's imagine it. It's three in the morning. The captain proposes cordoning a node. Nobody's awake, so after fifteen minutes the action happens on its own. But the captain was wrong, the node was healthy, and now half your service can't schedule new pods. You wake up to an outage caused by your security tool. Defaulting to yes turns your approval system into a delay timer. [pause]

[FACE] And defaulting to yes gives attackers a trick. Flood the channel with noise at night, wait for people to stop reading, and let the timeouts do the approving. Default-no makes that trick useless. [pause]

[FACE] So what protects you while you sleep? The top shelf. Quarantine still happens automatically. The dangerous pod is already cut off. The bell is only for the bigger, riskier steps that can wait until a human looks. [pause]

[VS CODE: policy.py decide] Now let's find silence in code. And notice which component checks it. Not the captain. The guards. Open responder, nightwatch responder, policy dot py, and find decide. [ZOOM: needs_human = action in ASK] Needs human is computed from the guards' own list. [ZOOM: if needs_human and not spec.get("approved")] If it needs a human and isn't approved, [ZOOM: expires is None or now >= expires → "expired"] check the expiry. Missing, unreadable, or in the past? Expired: no answer before the timeout means no. Otherwise, wait. [pause]

[VS CODE: handler.py on_timer] And in handler dot py, the timer. Every thirty seconds, the guards look at every waiting request again. That's how an unanswered request gets marked expired, even if nothing else ever touches it. [ZOOM: if status.get("phase") in {"Done", "Expired", ...}: return] And once a request is done, expired, denied, refused, or failed, the guards never touch it again. Final means final. [pause]

[FACE] Why does the responder enforce expiry, and not the captain? Defense in depth again. If the captain were compromised, it could try to write a request with no expiry, or approve its own request. The responder doesn't trust the captain. It checks the expiry itself, and the tier from its own list. In the next module, you'll see the responder even ignores the tier the captain writes. [pause]

[VS CODE: responder/tests/test_policy.py test_silence_means_no] And the proof. Test silence means no: an ask action, not approved, with an expiry one minute in the past. Result: expired. [pause]

[RECALL: Which component enforces the expiry: the captain or the guards?] Check yourself. Which component enforces the expiry? [pause] The guards, the responder. Let's ring the bell and try all three answers. [ADVANCE]

## S7.4.2 · Approve, deny, stay silent, and teach it back

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Slack, Terminal | tunnel open to the agent's port-forward and set as the Slack request URL (or use the manual commands in the notes); approval timeout set to 120 s for the demo with `--set safety.approvalTimeoutSeconds=120` | three requests end as approved, Denied, and Expired; audit log shows the human's Slack ID | button press shows an error in Slack: tunnel closed or wrong URL path · no Slack: use the manual patch commands in the notes |

### Script

[FACE] Final section of the bell. We'll ring it three times. Once we approve. Once we deny. And once we stay silent. Then we'll read the ending of each story. [ADVANCE]

[FACE] For this demo, I've shortened the timeout to two minutes, so we don't wait fifteen. You set it with one Helm value, safety approval timeout seconds. Put it back to the default after the demo. [pause]

[TERMINAL] Ring one. [ZOOM: make attack-cve] [SLACK] The message arrives. I press approve. [DEMO: Slack reply "Recorded: approve"] Slack shows a small reply: recorded, approve, with the request name. [pause]

[TERMINAL] Let's check the request. [ZOOM: kubectl -n nightwatch get nightwatchaction <first> -o jsonpath='{.spec.approved} {.spec.approvedBy}'] Approved true, approved by human colon Slack colon my user ID. The second key turned. [pause]

[TERMINAL] Ring two. I need a fresh request, so I'll run make demo to reset, then attack again. [ZOOM: make demo && make attack-cve] [SLACK] This time I press deny. [ZOOM: kubectl ... -o jsonpath='{.spec.denied} {.status.phase}'] Denied true, and the guards set the phase to Denied. Final. [pause]

[TERMINAL] Ring three. Reset and attack once more. [ZOOM: make demo && make attack-cve] [SLACK] And this time, I do nothing. I just watch the clock. [pause] [ZOOM: kubectl -n nightwatch get nightwatchactions -w] Watching the request. After two minutes, the guards' timer runs, and the phase changes to Expired, with the message: no answer before the timeout means no. [POP: silence = no] [pause]

[TERMINAL] Now the audit book. [ZOOM: select actor, event, detail->>'resource' from audit_log where event like 'action_%' order by id;] Action requested, by the agent. Action approved, by human colon Slack colon my ID. Action denied, by the same human. And for the silent one, just the request, and no human line at all. The ink tells the full story. [pause]

[YOU DO: approve, deny, and stay silent] Your turn. Shorten the timeout, then play all three endings. If you're not using Slack, the lesson notes show the exact kubectl patch that approves or denies a request by hand. Then put the timeout back. [pause]

[CHECKPOINT: approved, Denied, Expired] You should see one approved, one denied, and one expired. If pressing a button shows an error in Slack, your tunnel closed, or the request URL doesn't end in slash slack slash interactions. [pause]

[FACE] Notice something about the expired request. Nothing happened, and that's a good outcome. The pod with the vulnerable image is still running, but it wasn't quarantined because it isn't an active attack. A human will see the expired request in the morning, read the runbook, and patch the image properly. Calm, safe, and nothing broken by a guess. [pause]

[FACE] Let's light up the map. [WORLD: the bell lit · 7 of 12 blocks built] Seven blocks built. Our castle now has two-key approvals in Slack, signed and time-checked button presses, every decision in ink with a name, and silence that always means no. [pause]

[CARD: Teach it back] Teach-back. Sixty seconds. Explain the bank vault with two keys, and which actions need both. Explain the shared secret word and why the timestamp stops replays. And show the three endings: approved, denied, expired. [pause]

[FACE] Your tiny next step: close your tunnel. Right now. Leaving a door to your laptop open is the kind of small risk this whole course teaches you to notice. [pause]

[RECALL: What does a late yes do to an expired request?] For next time: what does a late yes do to an expired request? [pause] Nothing. Expired is final. [pause]

[WORLD: next building glows] Next module, the guards finally get their hands. We build the responder, the only part of NightWatch that can change your cluster, and we make it trust nobody, not even our own captain. [pause]

[END CARD: Module 8 · The Guards' Hands] See you there. [ADVANCE]
