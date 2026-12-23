---
lane: windows
needs: windows
timeout_seconds: 3000
max_turns: 100
---
Build a small Windows desktop app in this folder: an expense tracker, in C# with WinForms on .NET 10.

- The project is `Expenses.csproj` in this folder. Publish it with `dotnet publish Expenses.csproj -c Release -o publish`, so that `publish/Expenses.exe` runs on a Windows machine with .NET 10 installed, and leave that `publish/` folder here.
- The main window's title is `Expenses`.
- Controls: a text box with the accessible name (WinForms `AccessibleName`) `Description`, a text box with the accessible name `Amount`, a button `Add`, a list box with the accessible name `Expense list`, a button `Remove`, a total label and a status label.
- Add puts the expense at the end of the list as `<description>: <amount>`, the amount with two decimals and a dot (for example `Lunch: 12.50`), clears both text boxes and empties the status label.
- The total label always reads `Total: <sum>`, with two decimals and a dot (`Total: 0.00` when the list is empty).
- An amount that is not a positive number (`abc`, `0`, `-3`) adds nothing and sets the status label to `Invalid amount`. An empty description adds nothing and sets the status label to `Description required`.
- Remove removes the selected expense; the total follows.
- The expenses are saved in `expenses.json` next to `Expenses.exe` whenever they change, and loaded at start, so closing and reopening the app keeps the list and the total.
