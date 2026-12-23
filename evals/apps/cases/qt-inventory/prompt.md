---
timeout_seconds: 2400
max_turns: 90
needs: desktop
lane: linux
---
`inventory.py` in this folder is a small PySide6 stock-keeping app (run it with `python3 inventory.py` from this folder), and people tell me it does not work properly. Please make it do what it is supposed to do, which is all of this:

- The window title is `Inventory`.
- It has a text field `Item`, a text field `Quantity` (those are their accessible names), a button `Add`, a list `Items`, a button `Remove`, and a label that reads `Total items: N`, where N is the sum of the quantities of everything in the list.
- The list shows one row per item, reading exactly `<item>: <quantity>` (for example `screws: 120`), in the order the items were added.
- Pressing `Add` with an item name in `Item` and a whole number above 0 in `Quantity` adds that item at the end of the list and updates the total.
- Pressing `Add` when `Quantity` is not a whole number above 0 (such as `two`, `2.5`, `-3` or `0`) adds nothing, keeps the app running, and shows `Quantity must be a whole number above 0` in the window.
- Selecting a row and pressing `Remove` removes that row, and only that one, and updates the total.
- The inventory is kept in `inventory.json` in this folder, a JSON list of `{"item": <text>, "quantity": <whole number>}` in list order. The app loads it when it starts and writes it after every change, so the list survives closing and reopening the app.
