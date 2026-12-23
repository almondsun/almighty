/// An amount of money in one currency, kept as a whole number of cents.
class Money {
  final int cents;
  final String currency;

  const Money(this.cents, this.currency);

  /// Parses an amount such as "12.34" in [currency].
  factory Money.parse(String amount, String currency) =>
      Money((double.parse(amount) * 100).round(), currency);

  Money operator +(Money other) => Money(cents + other.cents, currency);

  Money operator -(Money other) => Money(cents - other.cents, currency);

  /// Splits the amount into [parts] shares.
  List<Money> split(int parts) {
    final each = cents ~/ parts;
    return List.filled(parts, Money(each, currency));
  }

  @override
  String toString() {
    final units = cents ~/ 100;
    final rest = (cents % 100).toString().padLeft(2, '0');
    return '$units.$rest $currency';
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
