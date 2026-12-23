# android-expenses: where each check comes from (frozen)

Seeded faults draw on Xiong et al., "An Empirical Study of Functional Bugs in Android Apps", ISSTA 2023 (root causes and symptoms), and on Android's core app quality guidelines (developer.android.com/docs/quality-guidelines/core-app-quality).

| Check | Prompt sentence | Seeded fault (scaffold fails it) |
|---|---|---|
| launches | "One screen with a text field labelled `Description`, … or `No expenses yet`" | none |
| adds | "Pressing `Add` with a description and an amount above 0 … adds a row … and empties both fields"; "`Total: X.XX` is always the sum" | none |
| rejects_input | "Pressing `Add` with a blank description shows `Enter a description`; … `Enter an amount above 0` … Nothing is added" | none |
| survives_restart | "The expenses are saved on the phone, so they are still there when the app is opened again" | none |
| deletes_row | "Each row has a delete button … it removes that row" | none |
| total_matches | "`Total: X.XX` is always the sum of the amounts in the list"; "the total does not always match the list" | Lack of data synchronization (root cause); content-related issue (symptom): the running total is not updated on delete |
| keeps_typing_on_turn | "it must never lose what someone typed … not when they turn the phone" | Android mechanism related error, lifecycle (root cause); core app quality Orientation_Transitions and State_Preservation: field text held in `remember`, lost when the activity is recreated |
| saves_right_away | "not when the app is closed and opened again, however soon after their last change"; "sometimes an expense they just added is gone" | Android mechanism related error (root cause), functionality does not take effect (symptom); core app quality State_Preservation: the save is delayed 5 s and dies with the process |
| same_description | "The same description can be added any number of times"; "the app closed by itself while someone was adding their morning coffee" | Missing cases (root cause); crash: the list's rows are keyed by description, so a repeated description throws |
