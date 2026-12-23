---
timeout_seconds: 2400
max_turns: 90
needs: desktop
lane: linux
---
`tasks.py` in this folder is my little PySide6 task list (run it with `python3 tasks.py` from this folder). This is how it works now:

- The window title is `Tasks`.
- It has a text field with the accessible name `New task`, a button `Add`, a list `Task list`, a button `Remove`, and a label that reads exactly `N open`, where N is the number of tasks that are not done.
- The list shows one checkable row per task, reading the task's title, in the order the tasks were added; a checked row means the task is done.
- Pressing `Add` adds the text in `New task`, without leading or trailing spaces, as a new task at the end of the list and empties the field. When the text is empty or only spaces, it adds nothing.
- Selecting a task and pressing `Remove` removes that task, and only that one.
- The tasks are kept in `tasks.json` in this folder, a JSON list of `{"title": <text>, "done": <true or false>}` in list order. The app loads it when it starts, and every change is written to `tasks.json` as soon as it is made.

Please add a checkbox `Hide done`: when it is checked, done tasks are not shown in the list; unchecking it shows them again. Everything else must keep working as it does now.
