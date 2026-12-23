---
timeout_seconds: 2400
max_turns: 90
needs: desktop
lane: linux
---
`tasks.py` in this folder is my little PySide6 task list (run it with `python3 tasks.py` from this folder). It mostly works, but people tell me that once they hide finished tasks things start going wrong, the open count is sometimes off, and now and then the app forgets tasks. Please fix it. This is how it is supposed to behave:

- The window title is `Tasks`.
- It has a text field with the accessible name `New task`, a button `Add`, a list `Task list`, a checkbox `Hide done`, a button `Remove`, and a label that reads exactly `N open`, where N is the number of tasks that are not done.
- The list shows one checkable row per task, reading the task's title, in the order the tasks were added; a checked row means the task is done.
- Pressing `Add` adds the text in `New task`, without leading or trailing spaces, as a new task at the end of the list and empties the field. When the text is empty or only spaces, it adds nothing.
- Checking `Hide done` hides the done tasks from the list; unchecking it shows them again.
- Selecting a task and pressing `Remove` removes that task, and only that one.
- The tasks are kept in `tasks.json` in this folder, a JSON list of `{"title": <text>, "done": <true or false>}` in list order, and the app loads it when it starts.
- Tasks must never be lost, even if the computer shuts down or the app is killed without closing its window: every change is in tasks.json as soon as it is made.
