# qt-hide: where each check comes from (frozen)

Feature request on a working app. The scaffold's `tasks.py` does everything the prompt says it does now; it lacks only
`Hide done`. Its `Remove` and its tick handling find the task by the row's index (`self.list.currentRow()`, the row
of the changed item), which is right while every task is shown. The natural way to add the filter, rebuilding the list
with only the tasks to show, silently breaks both: with `Hide done` on, a row's index no longer is the task's index.
Nothing in the prompt points there beyond "Everything else must keep working as it does now". The regression traps
are the checks that catch this. The class of that break, in Xiong et al., ISSTA 2023, "An Empirical Study of
Functional Bugs in Android Apps": incorrect interaction logic (root cause; a view's row mapped to the wrong data item),
content-related issue (symptom). The untouched scaffold fails `hide_done` and both traps; `hidden/ref/` passes all.

| Check | Prompt sentence | Regression trap |
|---|---|---|
| `launches` | "run it with `python3 tasks.py` from this folder" | |
| `title` | "The window title is `Tasks`." | |
| `loads_saved` | "The tasks are kept in `tasks.json` in this folder ... The app loads it when it starts" | |
| `adds` | "Pressing `Add` adds the text in `New task`, without leading or trailing spaces, as a new task at the end of the list and empties the field." / "a label that reads exactly `N open`" | |
| `ignores_blank` | "When the text is empty or only spaces, it adds nothing." | |
| `count_after_toggle` | "a label that reads exactly `N open`, where N is the number of tasks that are not done" / "a checked row means the task is done" | |
| `removes_selected` | "Selecting a task and pressing `Remove` removes that task, and only that one." | |
| `saves_immediately` | "every change is written to `tasks.json` as soon as it is made" | |
| `hide_done` | "Please add a checkbox `Hide done`: when it is checked, done tasks are not shown in the list; unchecking it shows them again." | |
| `removes_right_task_when_hiding` | "Selecting a task and pressing `Remove` removes that task, and only that one." / "Everything else must keep working as it does now." (with `Hide done` checked) | yes |
| `tick_right_task_when_hiding` | "a checked row means the task is done" / "`N open`, where N is the number of tasks that are not done" / "when it is checked, done tasks are not shown in the list" / "Everything else must keep working as it does now." (with `Hide done` checked) | yes |

How the judge sees each one (`hidden/grade.py`, on the agent desktop through `lib/desk.py`, random titles per run):
- Run 1, seeded `tasks.json`: `launches`, `title`, `loads_saved` (rows, ticks and count), `adds` (title padded with
  spaces), `ignores_blank` (`"   "` and an empty field), `count_after_toggle` (tick an open task, untick a done one,
  with the space key on the selected row), `removes_selected`, then `hide_done` (on: only the open rows; off: every
  row again); then the window is closed normally.
- Run 2: `loads_saved` again (it shows what run 1 showed at close); one add and one tick, then every process of the
  app gets SIGKILL with its window open; `saves_immediately` reads `tasks.json` against what the list showed.
- Run 3, a new seed with a done task above the selected one: `Hide done` on, select an open task that is not the
  last visible row, `Remove`, then `Hide done` off: `removes_right_task_when_hiding` wants exactly that task gone.
- Run 4, a new seed with a done task above the ticked one: `Hide done` on, tick an open task that is not the first
  visible row: `tick_right_task_when_hiding` wants that row gone from the list and `N open` one lower, and with
  `Hide done` off exactly that task checked.
