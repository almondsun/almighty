import 'package:money/money.dart';

void main() {
  final rent = Money.parse('1250.00', 'EUR');
  print('rent: $rent');
  print('each of 3: ${rent.split(3).join(', ')}');
}
