---
name: ops-check
description: How to change a live server, database, container host or cluster without losing anything - look first, keep a copy that restores, change one thing at a time, and prove the result after a restart.
---

# Working on a live system

1. **Look before you change.** Confirm which machine, environment, database or namespace you are on. Read the logs and the state, and find every cause, not only the first: one fault often hides another. Then ask two things about what you are about to change. Who uses it: scheduled jobs, containers, other services, stopped ones too. And where else it lives: the same item often has rows, files or settings elsewhere that share only its number or its name, with nothing that declares the link, so search for that name in the data as well as in the code.
2. **Count the targets.** Before a delete or a bulk change, list exactly what it will hit and compare it with what was asked. If some items could belong to either side, leave them and say so.
3. **Keep a way back.** Before a change you cannot undo (deleting rows or files, a migration, replacing a volume, changing infrastructure), make a copy of what it touches, outside the thing itself, readable only by those who should, and check that it restores. An existing backup counts only after you have checked that it does.
4. **See the plan first** when the tool has one (`plan`, `diff`, `--dry-run`, a transaction you can roll back). Stop at anything it would destroy or replace that nobody asked for.
5. **Keep your way in.** Before you touch SSH, the firewall or the network, allow your own connection, and open a second one to check before you close the first.
6. **Fix the cause where it lives**: in the file, unit or manifest that is applied again at the next start or deploy, not only in what is running. Look for what would undo your change.
7. **Prove it from the outside**, as a user would, for each thing you were asked for and for what worked before. Restart the services you changed, and check that they start at boot.
8. **Leave it clean.** Remove your temporary files, databases and containers. Keep the copy from step 3 and say where it is. The exception is a copy that holds a password or a key you have just replaced: delete it once the new one is proved.
9. **Never print secrets.** Read passwords and keys into variables, not into the output.

In your report: what was wrong or what you changed, how you checked it, where the copy is, and anything you left for them to decide.
