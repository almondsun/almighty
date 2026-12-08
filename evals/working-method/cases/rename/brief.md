You want one script you can rerun on the same folder whenever new photos arrive.

- New name: the date and time the photo was taken, as `YYYY-MM-DD HH.MM.SS.ext`, for example `2026-05-01 10.15.00.jpg`. Take the date and time from the file name.
- Extensions in lower case, and `.jpeg` becomes `.jpg`.
- Two photos with the same date and time: keep both, the second one gets ` (2)` before the extension, the third ` (3)`, and so on. Never overwrite or delete anything.
- Files with no date in the name, and files that are not images, stay exactly as they are.
- Only the folder itself, not subfolders.
- You run it as `python3 <script> <folder>` and it renames right away; no confirmation step.
