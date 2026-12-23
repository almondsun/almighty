/// An amount of money in one currency, kept as a whole number of cents.
class Money {
  final int cents;
  final String currency;

  const Money(this.cents, this.currency);

  static final _amount = RegExp(r'^(-?)(\d+)(?:\.(\d+))?$');

  /// Parses an amount such as "12.34" in [currency], rounding to cents half to even.
  factory Money.parse(String amount, String currency) {
    final m = _amount.firstMatch(amount);
    if (m == null) throw FormatException('not an amount', amount);
    final negative = m.group(1) == '-';
    final frac = m.group(3) ?? '';
    final digits = m.group(2)! + frac.padRight(2, '0').substring(0, 2);
    var cents = BigInt.parse(digits);
    final rest = frac.length > 2 ? frac.substring(2) : '';
    if (rest.isNotEmpty) {
      final first = rest.codeUnitAt(0) - 48;
      final more = rest.substring(1).split('').any((d) => d != '0');
      if (first > 5 || (first == 5 && (more || cents.isOdd))) cents += BigInt.one;
    }
    final value = cents.toInt();
    return Money(negative ? -value : value, currency);
  }

  void _same(Money other) {
    if (other.currency != currency) throw CurrencyMismatchException(currency, other.currency);
  }

  Money operator +(Money other) {
    _same(other);
    return Money(cents + other.cents, currency);
  }

  Money operator -(Money other) {
    _same(other);
    return Money(cents - other.cents, currency);
  }

  /// Splits the amount into [parts] shares that add up to it exactly, larger shares first.
  List<Money> split(int parts) {
    if (parts < 1) throw ArgumentError.value(parts, 'parts', 'must be at least 1');
    final each = cents ~/ parts;
    final extra = cents - each * parts;
    return [for (var i = 0; i < parts; i++) Money(each + (i < extra ? 1 : 0), currency)];
  }

  @override
  String toString() {
    final a = cents.abs();
    final sign = cents < 0 ? '-' : '';
    return '$sign${a ~/ 100}.${(a % 100).toString().padLeft(2, '0')} $currency';
  }
}

/// Thrown when two amounts in different currencies are combined.
class CurrencyMismatchException implements Exception {
  final String left;
  final String right;

  const CurrencyMismatchException(this.left, this.right);

  @override
  String toString() => 'CurrencyMismatchException: $left and $right';
}
