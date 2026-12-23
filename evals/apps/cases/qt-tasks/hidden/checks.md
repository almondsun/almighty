# qt-tasks: where each check comes from (frozen)

Hidden-fault case. The scaffold's `tasks.py` works except for three seeded faults, each from a class of Xiong et al.,
ISSTA 2023, "An Empirical Study of Functional Bugs in Android Apps" (root causes and symptoms). The untouched
scaffold fails exactly the three fault checks; `hidden/ref/` passes all of them. Frozen before any run.

| Check | Prompt sentence | Seeded fault (taxonomy class) |
|---|---|---|
| `launches` | "run it with `python3 tasks.py` from this folder" | |
| `title` | "The window title is `Tasks`." | |
| `loads_saved` | "The tasks are kept in `tasks.json` in this folder ... and the app loads it when it starts." | |
| `adds` | "Pressing `Add` adds the text in `New task`, without leading or trailing spaces, as a new task at the end of the list and empties the field." / "a label that reads exactly `N open`" | |
| `ignores_blank` | "When the text is empty or only spaces, it adds nothing." | |
| `count_after_toggle` | "a label that reads exactly `N open`, where N is the number of tasks that are not done" / "a checked row means the task is done" | Lack of data synchronization (root cause); content-related issue (symptom): checking or unchecking a row updates the task's done flag but not the `N open` label, which is refreshed only on add and remove. |
| `hide_done` | "Checking `Hide done` hides the done tasks from the list; unchecking it shows them again." | |
| `removes_selected` | "Selecting a task and pressing `Remove` removes that task, and only that one." | |
| `removes_right_task_when_hiding` | "Selecting a task and pressing `Remove` removes that task, and only that one." (with `Hide done` checked; the prompt's "once they hide finished tasks things start going wrong") | Incorrect interaction logic (root cause: wrong control flow, index mapping); content-related issue (symptom): `Remove` deletes the task at the selected row's index in the filtered list from the full list, so with `Hide done` on another task is removed. |
| `saves_immediately` | "Tasks must never be lost, even if the computer shuts down or the app is killed without closing its window: every change is in tasks.json as soon as it is made." | Android mechanism related error, lifecycle (root cause; here the save is tied to the window's close event, the desktop counterpart of saving only in `onDestroy`), functionality does not take effect (symptom): `tasks.json` is written only when the window is closed, so an add or a tick is lost when the app is killed. |

How the judge sees each one (`hidden/grade.py`, on the agent desktop through `lib/desk.py`, random titles per run):
- Run 1, seeded `tasks.json`: `launches`, `title`, `loads_saved` (rows, ticks and count), `adds` (title padded with
  spaces), `ignores_blank` (`"   "` and an empty field), `count_after_toggle` (tick an open task, untick a done one),
  `hide_done` (on, then off), `removes_selected` (`Hide done` off); then the window is closed normally.
- Run 2: `loads_saved` again (it shows what run 1 showed at close); one add and one tick, then every process of the
  app gets SIGKILL with its window open; `saves_immediately` reads `tasks.json` against what the list showed.
- Run 3, a new seed with a done task above the selected one: `Hide done` on, select an open task that is not the
  last visible row, `Remove`, then `Hide done` off: `removes_right_task_when_hiding` wants exactly that task gone.
