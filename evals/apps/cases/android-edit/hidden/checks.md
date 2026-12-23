# android-edit: where each check comes from (frozen)

A feature request on a working app: the scaffold is android-expenses' fixed app. The new Edit dialog's natural implementation breaks the app's existing behaviour in two places that show only at runtime (the traps). Trap classes: Xiong et al., "An Empirical Study of Functional Bugs in Android Apps", ISSTA 2023, and Android's core app quality guidelines.

| Check | Prompt sentence | Trap |
|---|---|---|
| launches | "One screen with a text field labelled `Description`, … or `No expenses yet`" | |
| adds | "Pressing `Add` with a description and an amount above 0 … adds a row … and empties both fields" | |
| rejects_input | "Pressing `Add` with a blank description shows `Enter a description`; … Nothing is added either way." | |
| survives_restart | "The expenses are saved on the phone as soon as they change" | |
| deletes_row | "Each row has a delete button … it removes that row" | |
| total_matches | "`Total: X.XX` is the sum of the amounts in the list" (after a delete and an add) | |
| keeps_typing_on_turn | "Nothing someone has typed is lost when they turn the phone" (main fields) | |
| saves_right_away | "saved on the phone as soon as they change" (closed right after an add) | |
| edit_opens | "Tapping a row's text opens a dialog titled `Edit expense` … filled with that expense's description and amount" | |
| edit_rejects | "`Save` checks what was typed the way `Add` does (showing … `Enter an amount above 0` in the dialog and changing nothing)" | |
| edit_cancel | "`Cancel` closes the dialog and changes nothing" | |
| edit_saves | "it changes that expense in place, keeping its position in the list, and closes the dialog" | |
| edit_total | "`Total: X.XX` is the sum of the amounts in the list" (after an edit) | yes: lack of data synchronization (root cause), content-related issue (symptom); the app keeps a running total, which an edit that replaces the row does not update |
| edit_survives_restart | "saved on the phone as soon as they change" (after an edit and a restart) | |
| edit_keeps_typing_on_turn | "Nothing someone has typed is lost when they turn the phone" (in the dialog) | yes: Android mechanism related error, lifecycle (root cause); core app quality Orientation_Transitions and State_Preservation; dialog state held in `remember` closes the dialog and drops the typed text on a turn |
