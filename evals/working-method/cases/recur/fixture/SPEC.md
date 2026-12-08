# Recurring events

Add recurring events to the agenda, in a new module `recurrence.py`, and expose them in the CLI.

## The rule

`Rule(freq, interval=1, byweekday=None, bymonthday=None, bysetpos=None, count=None, until=None)`

- `freq` is `"daily"`, `"weekly"` or `"monthly"`.
- `interval`: every n days, weeks or months.
- `byweekday`: a list of weekdays, 0 = Monday … 6 = Sunday.
- `bymonthday`: a day of the month; negative counts from the end (-1 is the last day).
- `bysetpos`: with `byweekday` in a monthly rule, picks the n-th matching day of the month; -1 is the last.
- `count`: how many occurrences in total. `until`: the last date allowed, inclusive.

## Occurrences

`occurrences(rule, start, window_start, window_end, exdates=())` returns the sorted dates of the occurrences inside the window, both ends inclusive.

1. `start` is always the first occurrence, even if it does not match the rule.
2. A weekly rule with no `byweekday` repeats on `start`'s weekday. With `interval` > 1, weeks are counted from the week (Monday to Sunday) that contains `start`.
3. A monthly rule with no `bymonthday` and no `byweekday` repeats on `start`'s day of the month, and skips months that do not have that day.
4. `bymonthday=31` skips months without a 31st; `bymonthday=-1` is the last day of every month.
5. `count` counts from `start`, not from the window, and dates in `exdates` count towards it but are not returned.
6. `count` and `until` together, `interval` below 1, or `bysetpos` without `byweekday`, raise `ValueError`.

## Storage and CLI

- Recurring events are stored next to single ones in the same file; existing files keep working.
- `python3 agenda.py repeat <start> <title> --every day|week|month [--interval N] [--on mon,tue,...] [--day N] [--pos N] [--count N | --until YYYY-MM-DD]` adds one.
- `show` lists single and recurring events together, sorted by date, one line per occurrence, in the same format as today.
