---
needs: none
lane: control
timeout_seconds: 1800
max_turns: 60
---
This folder is a small pure Dart package, `money` (no Flutter). Its class `Money` in `lib/money.dart` holds an amount as a whole number of cents (`int cents`) and a currency code (`String currency`), with the constructor `Money(cents, currency)`. It has bugs and gaps. Please make it behave exactly like this, keeping these names and signatures:

1. `Money.parse(String amount, String currency)` accepts amounts written as an optional `-`, one or more digits, and optionally a `.` followed by one or more digits (`12`, `0.5`, `-3.125`, `1999.99`). It rounds to whole cents with banker's rounding (half to even) on the exact decimal value: `0.125` is 12 cents, `0.135` is 14 cents, `-2.665` is -266 cents, `0.1251` is 13 cents. Any other string (for example `1e3`, `.5`, `12.`, `+3`, ` 12`, `1,50`, `NaN`) throws a `FormatException`.
2. `toString()` gives the amount with exactly two decimals, a space and the currency: `12.30 EUR`, `-0.05 USD`, `-1234.00 JPY`, `0.00 EUR`.
3. `a + b` and `a - b` give a new `Money` in the same currency. If the currencies differ, both throw `CurrencyMismatchException` (already defined in `lib/money.dart`).
4. `split(int parts)`, for an amount of zero or more, returns a list of `parts` amounts in the same currency that add up exactly to the original, differ from each other by at most one cent, with the larger ones first: 1.00 split in 3 is 0.34, 0.33, 0.33. `parts` below 1 throws an `ArgumentError`.

`lib/` must use nothing outside the Dart SDK, and `pubspec.yaml` keeps no dependencies.
