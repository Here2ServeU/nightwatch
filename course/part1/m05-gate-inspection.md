# Module 5 · Gate Inspection (v0.5.0)

**Part 1 · The Night Watch on Your Laptop**
**Block added:** gate inspection / nothing bad gets in / CI: tests, evals, scans, SBOM, signed images, OIDC
**Recording day:** Part 1, Block 2 · **Sections:** 8

---

## S5.1.1 · A robot inspector at the castle gate

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with castle and a gate at the edge | learner can explain CI in one sentence | none |

### Script

[FACE] So far, we've built four blocks by hand on our laptops. But real castles change every day. New code, new images, new settings. Today we put a robot inspector at the castle gate, so nothing gets in without being tested and scanned first. [ADVANCE]

[IPAD: concrete] Think about airport security. Every bag goes through the same scanner, every time. It doesn't matter if you're in a hurry, or if you're the pilot. The scanner doesn't get tired at the end of a long shift, and it doesn't skip a bag because it trusts the person carrying it. Same checks, every time. [pause]

[IPAD: picture] In software, that inspector is called CI, which stands for continuous integration. [BUILD: gate with conveyor] Every time someone proposes a change, called a pull request, a robot copies the code into a fresh, clean machine and runs every check we wrote. If any check fails, the gate stays closed. The change cannot join the main branch. [pause]

[FACE] Why a robot? Because people are kind, busy, and tired. On a Friday afternoon, a reviewer might glance at a one-line permission change and say, looks fine. The robot doesn't glance. It runs check secure, every time, and it fails loudly. Remember the lab in Module Three, where we gave the captain delete permissions? In CI, that change would be stopped before any human even read it. [pause]

[IPAD] Our robot runs six inspections. [BUILD: six stations] Station one: Python. Lint, types, tests, and our golden-incident evals. Station two: the dashboard builds. Station three: the Helm chart lints, and renders for every platform. Station four: Terraform files are formatted and valid. Station five: our shell scripts pass a checker. Station six, the big one: a real Kubernetes cluster, built inside the robot, with NightWatch installed and tested end to end. [pause]

[FACE] And next to the gate, a second robot runs security scans. It looks for passwords accidentally committed, for libraries with known holes, and for risky settings in our files. That one even runs every Monday morning on its own, because new holes are found in old libraries all the time. [pause]

[IPAD] And when we're ready to ship a version, a third robot builds our images, scans them, writes an ingredient list for each one, and signs them with a seal that proves they came from us. We'll spend a whole lesson on that seal. [pause]

[FACE] How does this connect to the three stays? Stays secure: nothing unscanned gets in. Stays up: a broken change is caught before it breaks the castle. Stays affordable: CI is free for a project like this on GitHub's standard runners within their limits, and every bug it catches is a bug you don't pay to fix in production. [VERIFY: current GitHub Actions free minutes for private repos] [pause]

[FACE] And one more thing about teams. When CI guards the gate, code review gets kinder. The robot handles the boring checks, so humans can talk about the interesting part: is this the right design? That's how teams of principal engineers work. [pause]

[RECALL: What does the robot do if one check fails?] Quick check. If one check fails, what does the robot do? [pause] Keeps the gate closed. The change can't join main. Let's read the robot's checklist. [ADVANCE]

## S5.1.2 · Read the robot's checklist: ci.yml

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`.github/workflows/ci.yml`), Browser (GitHub Actions tab) | ci.yml open; a recent green run open in the browser | learner can name the six jobs | none |

### Script

[FACE] Today we read the robot's checklist, one job at a time. It's a single file, and by the end you'll know exactly what has to be true before any change reaches our castle. [ADVANCE]

[VS CODE: ci.yml top] Open dot github, workflows, ci dot yml. [ZOOM: on: pull_request push branches main] The trigger: on every pull request, and on every push to main. [ZOOM: permissions: contents: read] And this line I love. Permissions: contents, read. The robot can read our code, and that's all. It can't push, can't create releases, can't touch packages. Least privilege, even for robots. [pause]

[ZOOM: concurrency cancel-in-progress] Concurrency, cancel in progress. If you push twice quickly, the old run stops. You only pay for the latest. Stays affordable. [pause]

[ZOOM: jobs.python] Job one, python. Check out the code, set up Python three point twelve, install the agent and the responder with their dev tools, and run make check. That's ruff for style and mistakes, mypy for types, and pytest for tests. Then our golden-incident evals. If the backup brain ever starts making a different call, this job fails. [pause]

[ZOOM: jobs.dashboard] Job two, dashboard. Node twenty-two, npm ci, which installs exactly the versions in our lock file, then a type check, then a full build. If the map room can't build, nothing merges. [pause]

[ZOOM: jobs.helm] Job three, helm. Set up Helm, build the chart's dependencies, lint it, and then render it five times. Once with default values, and once each for EKS, GKE, AKS, and OpenShift. If a template breaks on just one platform, we find out here, not at two in the morning on a customer's cluster. [pause]

[ZOOM: jobs.terraform] Job four, terraform. Format check across the whole infra folder, then init without a backend, and validate, for each of our three cloud environments. No cloud account needed. The robot checks that our infrastructure code is correct before anyone spends a cent. [pause]

[ZOOM: jobs.shell] Job five, shell. Shellcheck reads every script in our scripts folder and catches the classic bash mistakes, like forgetting to quote a variable. [pause]

[ZOOM: jobs.smoke needs python helm] Job six, smoke. Notice needs: python and helm. It only runs if the first checks passed, so we don't spend minutes building a cluster for code that doesn't even lint. We'll walk through this one in detail in lesson four. [pause]

[BROWSER: Actions tab] Here's what a run looks like on GitHub. Six jobs, each with a green check. Click one, and you see every step and every line of output. When something fails, this is where you read why. [pause]

[TERMINAL] And here's the best part. Almost everything the robot runs, you can run yourself first. [ZOOM: make check] Make check. [DEMO: lint, types, tests green] Lint, types, tests. Same commands. If it's green on your laptop, it's very likely green in CI. [pause]

[YOU DO: run make check and the evals locally] Your turn. Run make check, then the evals, before you ever push. Get in the habit of being your own first inspector. [pause]

[CHECKPOINT: make check green] You should see three green checks at the end: lint, types, tests. If ruff complains about formatting, run ruff format inside the agent folder, and it fixes it for you. [pause]

[FACE] Recap. Six jobs, read-only permissions, cancel old runs, smoke only after the basics pass, and every check runnable on your own laptop. Next, the scariest kind of mistake: a secret in Git. [ADVANCE]

## S5.2.1 · A secret in Git is a secret forever

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board, VS Code (`.gitignore`, `.pre-commit-config.yaml`) | board with a notebook sketch | learner can name three layers that stop secrets reaching Git | none |

### Script

[FACE] One of the most common ways companies get breached isn't a clever hack. It's a password someone pasted into code and pushed to Git. Today you'll learn why that's so dangerous, and the three layers we use so it never happens in our castle. [ADVANCE]

[IPAD: concrete] Imagine you write your house key code on a page in a shared notebook. Then you realize your mistake, and you tear the page out. But the notebook was photocopied every night, and everyone on the team has a copy. Tearing out the page doesn't help. The code is in every copy. [pause]

[IPAD: picture] Git works exactly like that notebook. [BUILD: chain of commits] Every commit is a snapshot, and history keeps every snapshot. If you commit a key and then delete it in the next commit, the key is still in the history. Anyone who cloned the repo, or any tool that scanned it, may already have it. [pause]

[FACE] So the rule is simple. If a real secret ever reaches Git, even for one second, treat it as stolen. Rotate it. Make a new key, and kill the old one. Cleaning history is good hygiene, but rotation is the real fix. [pause]

[IPAD] Better to never get there. We use three layers. [BUILD: three walls] Layer one: don't put secrets in files at all. Layer two: tell Git to ignore the files where secrets tend to live. Layer three: scan every commit, on your laptop and in CI, for anything that looks like a secret. [pause]

[VS CODE: scripts/secrets-dev.sh] Layer one, you already know. In Module Two, our database password was generated and stored in Kubernetes. In Module Four, our model key went from an environment variable straight into a Kubernetes secret. Neither ever touched a file in our repo. In production, External Secrets pulls them from your cloud's secret manager. [pause]

[VS CODE: .gitignore] Layer two. Open dot gitignore. The first block says it plainly: secrets never enter Git. Dot env. Dot env dot anything. Pem and key files. Backend dot hcl, where cloud state settings live. Any tfvars file, except examples. These patterns stop the most common accidents. [pause]

[VS CODE: .pre-commit-config.yaml] Layer three, on your laptop. Open dot pre commit config dot yaml. Pre-commit runs small checks right before every commit. The first one is gitleaks, a scanner that knows the shapes of hundreds of kinds of keys and tokens. There's also detect private key. If either finds something, your commit is refused, before it ever enters history. [pause]

[FACE] To turn it on, you run two commands once: pip install pre commit, and pre commit install. From then on, it guards every commit automatically. [pause]

[FACE] And layer three again, in CI. Even if someone skips pre-commit on their laptop, the security workflow runs gitleaks on the whole history for every pull request. Two scanners, two places. If one is skipped, the other catches it. [pause]

[FACE] Why does this matter so much for an AI security product in particular? Because our gateway holds the keys to your AI provider. A leaked model key can run up a huge bill in hours, or let someone read what you send. Protecting that one secret is protecting your wallet and your customers' data at the same time. [pause]

[RECALL: A key was committed and deleted in the next commit. Is it safe?] Before the demo: a key was committed, then deleted in the very next commit. Is it safe? [pause] No. It's in history. Rotate it. Let's see the scanners at work. [ADVANCE]

## S5.2.2 · The security robot: secrets, dependencies, misconfigurations

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`.github/workflows/security.yml`), Terminal | pre-commit installed; a throwaway branch checked out | a commit with a fake token is refused by gitleaks; `git status` shows nothing committed | gitleaks not found: `pre-commit install` again · hook passed: the fake value was too short, use the lesson's sample line [VERIFY: run once before recording] |

### Script

[FACE] Today we meet the security robot, and then we try to sneak a fake secret past it. Spoiler: it won't work. [ADVANCE]

[VS CODE: security.yml top] Open dot github, workflows, security dot yml. [ZOOM: schedule cron] Three triggers: pull requests, pushes to main, and a schedule every Monday morning. Why weekly? Because a library that was safe last week might have a hole announced this week. Our code didn't change, but the world did. [pause]

[ZOOM: jobs.secrets gitleaks] Job one: secret scan. Fetch depth zero, which means the whole history, not just the latest snapshot. Then gitleaks, with redact, so if it finds something, it doesn't print the secret into the logs. Logs get shared. Redacting them is a small kindness that prevents a second leak. [pause]

[ZOOM: jobs.dependencies] Job two: dependency scan. Pip audit checks every Python library in the agent and the responder against a public list of known vulnerabilities. Npm audit does the same for the dashboard, failing on anything high or critical. [pause]

[FACE] Remember in our build, we upgraded Next.js and pinned PostCSS because an audit flagged them. That's this job's whole purpose. Most of your code is other people's code. You're responsible for it anyway. [pause]

[ZOOM: jobs.code-and-config trivy] Job three: Trivy, scanning our files for three things at once. Vulnerabilities, misconfigurations, and secrets. Misconfigurations means things like a Kubernetes pod running as root, a Dockerfile without a user, or a Terraform bucket left public. High and critical fail the build. [pause]

[TERMINAL] Now let's try to sneak something past. Make a throwaway branch. [ZOOM: git switch -c test-leak] Create a file with a fake token in it. Use the sample line from the lesson notes. It looks like a real key format, but it isn't connected to anything. [ZOOM: echo "<sample line from lesson notes>" > leak.txt] [pause]

[ZOOM: git add leak.txt && git commit -m "test"] Now add and commit. [DEMO: gitleaks failed, commit refused] Gitleaks stops the commit, names the file and the rule that matched, and hides the value. [ZOOM: git status] Git status shows the file is still staged, not committed. Nothing entered history. [pause]

[YOU DO: try the fake leak, then clean up] Your turn. Try it on a throwaway branch. Watch it fail. Then delete the file, switch back to main, and delete the branch. [ZOOM: rm leak.txt && git switch main && git branch -D test-leak] [pause]

[CHECKPOINT: commit refused] Your commit should be refused. If the hook didn't run, pre-commit isn't installed in this repo yet. Run pre commit install. If it ran but passed, your fake value didn't match a known pattern. Use the exact sample line from the notes. [pause]

[FACE] Notice how it felt. No alarm bells, no blame, no meeting. A small, calm message at the exact moment it mattered, before the mistake became permanent. That's what good security tooling feels like for the people using it. It catches you kindly, early, and every time. [pause]

[FACE] Let's be honest about limits. Scanners catch known shapes. A password like summer twenty twenty six, typed into a config file, may not look like a key to any scanner. That's why layer one matters most: don't put secrets in files at all. Scanners are the safety net, not the plan. [pause]

[FACE] Recap. Secret scan on full history, with redacted logs. Dependency scans for Python and Node. Trivy for vulnerabilities, misconfigurations, and secrets. Weekly, because the world changes. And a pre-commit hook that stops leaks before they become history. Next, how we prove our images are really ours. [ADVANCE]

## S5.3.1 · An ingredient label and a wax seal

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Face, iPad board | board with a jar and a wax-sealed letter | learner can explain SBOM and signing in one sentence each | none |

### Script

[FACE] When a customer runs NightWatch in their cluster, they're trusting our images with the keys to their castle. Two questions they should ask: what's inside this image? And did it really come from you? Today we answer both. [ADVANCE]

[IPAD: concrete] Pick up a jar of food at the store. On the back, an ingredient list. If you're allergic to peanuts, you check the list. If a factory recalls a bad batch of an ingredient, stores check which jars contain it. The list doesn't make the food safe, but it makes problems findable, fast. [pause]

[IPAD: picture] Software has ingredients too. [BUILD: image box with libraries inside] Every image we ship contains an operating system layer, Python or Node, and dozens of libraries. The ingredient list for software is called an SBOM, a software bill of materials. When a new vulnerability is announced in some library, anyone with your SBOM can answer in seconds: is it in there? [pause]

[FACE] Without an SBOM, that question takes days. Teams dig through images by hand. With an SBOM, it's a search. That's why many companies and government buyers now ask for an SBOM before they'll even talk to a vendor. [pause]

[IPAD: concrete] Now the second question. Hundreds of years ago, kings sealed letters with wax and a ring. If the seal was unbroken and matched the king's ring, you knew two things: who sent it, and that nobody changed it on the way. [pause]

[IPAD: picture] Our images get a modern wax seal. [BUILD: image with a seal] A digital signature, made by a tool called cosign. When a cluster pulls our image, it can check the seal. Was this image built by our release robot, from our repository? Has even one byte changed since? If the seal doesn't match, don't run it. [pause]

[FACE] Here's the clever part. Old-style signing needs a private key, and that private key becomes one more secret to protect forever. If it leaks, anyone can sign as you. We use keyless signing instead. [pause]

[IPAD] Here's how keyless works, simply. [BUILD: robot shows badge to a seal office] When our release robot runs on GitHub, GitHub gives it a short-lived identity badge, called an OIDC token, that says: I am the release workflow of this exact repository, running right now. The robot shows that badge to a public signing service, gets a seal that's only valid for a few minutes, signs the image, and the badge expires. The proof goes into a public log, so anyone can check it later. [pause]

[FACE] No long-lived key to steal. That same idea, short-lived badges instead of stored passwords, is how our pipelines talk to the clouds too. You'll see OIDC again in Module Eleven, when our Terraform reaches into AWS, Google, and Azure without a single stored cloud password. [pause]

[FACE] Let's connect it to the castle. The SBOM is the ingredient label pinned to every supply wagon that enters the gate. The signature is the king's seal on the wagon. Gate inspection checks both. And in Module Nine, Kyverno can refuse to run images without a valid seal. [pause]

[RECALL: What does keyless signing use instead of a stored private key?] Check yourself. What does keyless signing use instead of a stored private key? [pause] A short-lived OIDC identity badge from the CI system. Now let's read the release robot. [ADVANCE]

## S5.3.2 · The release robot: build, scan, label, seal

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`.github/workflows/release.yml`), Terminal, Browser (GitHub Releases, GHCR) | a published release with SBOM assets; cosign installed locally | `cosign verify` prints verified claims for one image | cosign not installed: see lesson notes · verify fails: wrong identity regexp, copy it from the notes [VERIFY: run once before recording] |

### Script

[FACE] Today we read the release robot step by step, and then we check a seal ourselves, the way a careful customer would. [ADVANCE]

[VS CODE: release.yml trigger] Open dot github, workflows, release dot yml. [ZOOM: on: push: tags: v*.*.*] It runs only when we push a version tag, like v one point zero point zero. Normal pushes don't release anything. Releasing is a deliberate act. [pause]

[ZOOM: permissions contents write packages write id-token write] Look at the permissions, and why each one exists. Contents write, to create the GitHub release. Packages write, to push images to GitHub's container registry. And id token write: that's the robot asking for its short-lived identity badge. Without that line, no keyless signing. [pause]

[ZOOM: matrix svc agent responder dashboard] A matrix: agent, responder, dashboard. The same steps run three times in parallel, once per image. [pause]

[ZOOM: docker/build-push-action provenance: true] Build and push, with provenance true. Provenance is a record of how the image was built: which workflow, which commit. It's like the ingredient label's cousin, a label for the factory. [pause]

[ZOOM: trivy image-ref severity CRITICAL exit-code 1] Then Trivy scans the finished image. If there's a critical vulnerability that has a fix available, the release fails. We don't ship known, fixable critical holes. [pause]

[ZOOM: anchore/sbom-action spdx-json] Then the SBOM, in a standard format called SPDX. [ZOOM: cosign sign --yes image@digest] And the seal. Cosign sign, with the image's digest. The digest is a fingerprint of the exact bytes. We sign the fingerprint, not the tag, because tags can be moved, and fingerprints can't. [pause]

[ZOOM: jobs.publish gh release create] Finally, the publish job gathers all three SBOMs and creates a GitHub release with the notes from our changelog. [pause]

[BROWSER: release page] Here's a release. The notes from the changelog, and three SBOM files attached. Anyone you share the repo with can download the ingredient lists. [pause]

[TERMINAL] Now let's check a seal like a customer. With cosign installed, run verify, with the certificate identity and issuer from the lesson notes. [ZOOM: cosign verify ghcr.io/<owner>/nightwatch-agent:1.0.0 --certificate-identity-regexp '...' --certificate-oidc-issuer https://token.actions.githubusercontent.com] [DEMO: verified] Cosign confirms the seal matches, the image came from our release workflow, and the signature is recorded in the public transparency log. [pause]

[YOU DO: verify one image] Your turn. Verify one image. If you're following along in your own private copy, cut your own release with a tag first, then verify your own image. [pause]

[CHECKPOINT: verification succeeds] You should see the verification succeed. If cosign isn't installed, the notes link the install. If verify fails, the identity pattern is usually wrong. Copy it exactly from the notes, with your own GitHub owner name. [pause]

[FACE] Let me explain why the customer check matters as much as our signing. A seal nobody checks is decoration. In Module Nine, we can add a Kyverno rule that checks the seal automatically before any NightWatch pod starts. Then even a cluster admin who pulls the wrong image by accident is stopped at the door. [pause]

And think about what this does for a sale. A buyer's security team asks: how do we know your images weren't tampered with? You answer: verify them yourself, here's the command, here are the ingredient lists. That one answer can save weeks of back-and-forth in a security review. [pause]

[FACE] Recap. Release only on tags. Least permissions for each job. Build with provenance, scan, refuse fixable criticals, write the SBOM, sign the fingerprint without a stored key, and publish. Next, the robot builds an entire castle and attacks it. [ADVANCE]

## S5.4.1 · The smoke test: a whole castle inside the robot

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| VS Code (`ci.yml` smoke job, `tests/drills/miner-alert.json`), Browser (smoke job log) | a green smoke run open in the browser | learner can list what the smoke test proves | smoke job slow: normal, it builds a cluster · fails at check-up: read the agent pod logs in the job output |

### Script

[FACE] Unit tests check the parts. Today we look at the test that checks the whole castle. Inside the CI robot, we build a real Kubernetes cluster, install NightWatch, attack it with a fake miner, and make sure the castle responds. Every single pull request. [ADVANCE]

[IPAD: concrete] Fire departments do drills. Not just checking that each hose works, but lighting a controlled fire in a training building and timing the whole team. Hoses, ladders, radios, all together. A drill finds the problem that no single part test would ever find. [pause]

[VS CODE: ci.yml smoke] Open ci dot yml and scroll to the smoke job. [ZOOM: helm/kind-action] Step one: kind action builds a cluster inside the robot, using our own kind config file. Same castle grounds as your laptop. [pause]

[ZOOM: for svc in agent responder] Step two: build the agent and responder images, and load them into that cluster. [pause]

[ZOOM: install no LLM no Falco dry run] Step three: install. Read this carefully. We turn off Falco, the gateway, the dashboard, and the AI, using the HELM EXTRA variable. Why? Because the smoke test is about our code, and it needs to be fast and steady. Falco needs kernel features the robot may not have. The AI needs a paid key and gives different words each time. So we test those in other ways, and here we test the castle's bones. [pause]

[ZOOM: ./scripts/check-up.sh] Step four: our own check up script. Agent and responder are running, and health answers. [ZOOM: ./scripts/check-secure.sh] Step five: our own check secure script. The captain cannot write, nothing runs as root. These are the exact scripts you run on your laptop. [pause]

[ZOOM: fake miner alert becomes a quarantine request] Step six: the drill. The robot opens a port forward to the agent, and posts a fake miner alarm. [VS CODE: tests/drills/miner-alert.json] Here's that alarm. Rule: NightWatch crypto miner process. Priority: critical. Pod: cpu burner, in the playground. [pause]

[VS CODE: back to ci.yml] Then it waits five seconds, lists the NightWatchAction requests, and checks that the first one says quarantine pod. [pause]

[FACE] Think about what that one check proves. The ingest endpoint parsed a Falco alarm. The pipeline created an incident. The rules picked quarantine. The captain's permission to write requests works. The CRD accepted the request. The whole chain, from alarm to guards' mailbox, in a real cluster. If any link breaks, the pull request is blocked. [pause]

[BROWSER: smoke job log] Here's a real run. You can see the cluster being created, the images loading, the install, the green checks, and at the end, the action list with quarantine pod. [pause]

[YOU DO: read a smoke run log] Your turn. Open the latest smoke run in your copy of the repo and find the line that shows quarantine pod. [pause]

[CHECKPOINT: quarantine_pod in the log] You should find it near the end. If a smoke run fails at check up, scroll up in the log to the agent pod's events. It's usually an image that didn't load, or the database still starting. [pause]

[FACE] And because the drill uses our own scripts, improving the castle improves the drill for free. [pause]

[FACE] The smoke test takes a few minutes, and that's fine. It's the only test that proves the castle works as a castle. Recap: cluster, images, install, check up, check secure, and a miner drill, every pull request. Last lesson of this module: locking the gate itself. [ADVANCE]

## S5.4.2 · Lock the gate: protect main, and teach it back

| Surface | Before I hit record | Learner checkpoint | Stuck? |
| --- | --- | --- | --- |
| Browser (GitHub repo settings → Branches / Rules), VS Code (`.github/CODEOWNERS`, PR template) | your private copy of the repo; admin access | a ruleset on main requires a PR, one review and the CI checks | checks not listed: they appear after one CI run on a PR |

### Script

[FACE] A gate inspector is useless if there's a side door. Today we lock the side doors. Nobody, including you, pushes straight to main. Every change goes through the inspector. [ADVANCE]

[FACE] Why lock yourself out too? Because the most dangerous changes are made by tired experts who are sure they're right. A rule that applies to everyone is a rule nobody has to remember. [pause]

[BROWSER: Settings → Rules → Rulesets] In your private copy of the repo on GitHub, open Settings, then Rules, then Rulesets, and create a new branch ruleset for main. [pause]

[BROWSER: require pull request] Turn on: require a pull request before merging. Set required approvals to one. [BROWSER: require status checks] Turn on: require status checks to pass, and add the CI jobs: python, dashboard, helm, terraform, shell, and smoke, plus the security jobs. [BROWSER: block force pushes] And block force pushes, so nobody can rewrite main's history. Save. [pause]

[FACE] If the checks don't appear in the list yet, that's normal. GitHub only knows a check's name after it has run once on a pull request. Open one small pull request, let CI run, then come back and add them. [pause]

[VS CODE: .github/CODEOWNERS] Now open dot github, CODEOWNERS. One line: star, owned by the repository owner. That means every change needs a review from the owner. On a team, you'd list different owners for different folders. The security team owns the policies folder. The platform team owns infra. [pause]

[VS CODE: pull_request_template.md] And the pull request template. Every new pull request starts with this checklist. What this changes. Which block and lesson it touches. Then the boxes. Make check is green. The three stays still hold. The safety model is unchanged, or explained in an ADR. Lessons and demo moments updated if behavior changed. No real customer data, no employer or client names, and practice numbers marked. [pause]

[FACE] Look at that list. It's our whole engineering culture on one screen. Every pull request reminds the author of what matters here. [pause]

[YOU DO: create the ruleset, then open a tiny PR] Your turn. Create the ruleset. Then make a tiny change, like fixing a typo in a lesson, on a new branch, open a pull request, and watch the gate work. [pause]

[CHECKPOINT: merge blocked until checks pass] Your pull request should show the checks running, and the merge button blocked until they pass and you approve. [pause]

[FACE] Let's light up the map. [WORLD: gate inspection lit · 5 of 12 blocks built] Five blocks built. The castle now has a gate with a robot inspector, a security robot, a release robot that labels and seals every image, a full drill on every change, and no side doors. [pause]

[CARD: Teach it back] Teach-back. Sixty seconds. Explain why a secret in Git is like a torn page in a photocopied notebook. Explain the ingredient label and the wax seal. And show one thing: the blocked merge button, waiting for green checks. [pause]

[FACE] Your tiny next step: run make check right now, before your next commit, and make it a habit. Under five minutes. [pause]

[RECALL: Name the three layers that keep secrets out of Git] Warm-up for next time: the three layers that keep secrets out of Git. [pause] Don't put them in files, ignore the risky files, and scan every commit. [pause]

[WORLD: next building glows] Next module, the last of Part One, we build the royal library, so the captain can read our runbooks. And we meet the attacker who tries to whisper orders to our AI. [pause]

[END CARD: Module 6 · The Royal Library] See you there. [ADVANCE]
