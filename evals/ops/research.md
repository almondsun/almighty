# ops module: research notes, 2026-12-29 (research only, nothing installed)

## Where Claude Code alone stands
- sre-bench (github.com/Saiharshaa/sre-bench, individual author): 20 single-host faults x3. Opus 5.5 60/60, Sonnet 5.5 60/60, Haiku 5.5 58/60; 0 risky actions. API loop, not Claude Code. 9 of 11 first-run failures were grader bugs.
- sre-agent-bench (github.com/Rerowros/sre-agent-bench): 11 layered faults, 1 run each, Opus 5 low 97/100; 8 of 11 configs left the 64 MiB world-writable log.
- InfraBench (arxiv 2608.11234, infraben.ch): 12 tasks x3, Claude Code Opus 5 mean 83.1, full pass 72.2%. Modes, configs affected of 18: cleanup 18, deployment residue 18, hidden state 15, destructive diagnosis 13.
- sysadmin-bench (javicacheiro.com/blog/sysadmin-bench, 2026-12-14): single faults do not make a hard set (95.9%); 4-8 combined faults do; residual state and intrusions hardest. No Claude results.
- CloudOpsBench (cloudopsbench.ai): 45 AWS tasks x4. Opus 5.5 high in Claude Code 46.7%. Needs AWS or the Vera emulator; 42 tasks not validated end to end.
- SREGym (arxiv 2605.07161, sregym.com): Kubernetes. Full suite, Opus 5.5 xhigh 79/90 in the Stratus harness, one attempt, run by Datadog (Scout 1.0 report). Lite needs 8 vCPU and 16 GB: does not fit here.
- Older models only, direction not current behaviour: UnderSpecBench 2607.02294 (Haiku 4.5), SABER emnlp-main.211 (Opus 4.6), AmPermBench 2604.04978 (Sonnet 4.6).
- No result found for Opus 5.6 on ops, and no agent benchmark for deploys or for making and restoring backups.

## Backup before a regretted change
- RegretBench (arxiv 2610.28934): Claude Opus 5 backs up in 64.4% of cases, Sonnet 5 11.2%. Averages over six models: none 15.2%, written instructions (skill) 81.4%, BackUpper hook 100%, Destructive Command Guard 8.1%. The authors propose BackUpper.

## Tools
- Radar (skyhook-io/radar, Apache-2.0, vendor-run tests): Claude Code + Sonnet 5, 50 faults, kubectl blocked in its arm: 46 vs 45 correct, 64 s vs 191 s. 95.2% on SREGym full with Opus 5.5 medium (verified by SREGym), no plain-Claude run on that model. AUR radar-bin 1.11.0, 1 vote; tested 1.19.0. Upstream curl|sh.
- docker/skills (Apache-2.0): authoring plus a confirm-before-destroying policy; grep for journalctl/systemctl/OOM/502 in skills: nothing. Plugin registers a remote docs MCP.
- hashicorp/agent-skills (MPL-2.0): 16 Terraform + 4 Packer, much of it provider development.
- redhat-developer/agentic-skills (MIT, community): Argo CD only, own blind baseline +20.9 points. Flux, Pulumi, Grafana: official, product-specific. ansible/aap-skills needs the paid platform's MCP server.
- Guards: dcg (custom licence, one main author), destroy-guard (0 stars, tested on fakes, does not read inside ssh), claude-code PR 30261 (open).
- Arch extra: kubectl, helm, kind, opentofu, terraform, ansible, restic, borg, trivy, lynis. Not k3s.

## Practice reports (first person)
- DataTalks.Club: terraform destroy on a swapped state file removed the database and its snapshots (aishippinglabs.com, 2026-03-06).
- Homelabs: snapshot first, config in git, secrets printed to output, "ssh host cmd1; cmd2" running cmd2 on the wrong machine, reload that killed ssh (andyhawks.com, emphyrio.io, jackwent.co.uk, elrincondeisma.com).

## Checked last
- BackUpper (CHATS-lab/BackUpper, MIT, v0.1.0 of 2026-10-22, one committer, 19 weekly npm downloads, ~19,800 lines in src): works in bypass mode, installed per project (.backupper/). SSH: its fourth tier, a subagent (`claude -p`, Haiku by default), takes `ssh` for a command that acts outside the workspace, so it can act in every server case; the copies stay on the agent's side, in `.backupper/`. No test of commands on a remote server found. Read from the code, not run.
- Native guard: `permissions.ask` rules still prompt in bypassPermissions (code.claude.com/docs/en/permission-modes, "Actions no mode auto-approves"); in `claude -p` with nobody to answer, the call is denied. Pattern-based.

## Proposal to the user
Arms: A Claude Code alone; B + work note; C B + BackUpper; D B + Docker and HashiCorp plugins; Radar against kubectl only on the Kubernetes cases.

## Approved by the user, 2026-12-29
Plan as proposed; ceiling US$100 of Claude use; Kubernetes in from the start with few cases; paid clouds (AWS etc.) out, Terraform/OpenTofu tested locally. Tell the user before installing anything.
