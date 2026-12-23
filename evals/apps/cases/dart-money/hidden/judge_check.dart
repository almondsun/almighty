// The dart-money judge's harness: runs the cases in the JSON file named by args[0] against package:money and
// prints one line, args[1] followed by what it saw as JSON. hidden/grade.py decides.
import 'dart:convert';
import 'dart:io';

import 'package:money/money.dart';

Object? guard(Object? Function() f) {
  try {
    return f();
  } on CurrencyMismatchException {
    return '!mismatch';
  } on FormatException {
    return '!format';
  } on ArgumentError {
    return '!argument';
  } catch (e) {
    return '!other:${e.runtimeType}';
  }
}

List<Object?> pair(Money m) => [m.cents, m.currency];

void main(List<String> args) {
  final c = jsonDecode(File(args[0]).readAsStringSync()) as Map<String, dynamic>;
  final out = <String, Object?>{};
  out['parse'] = [for (final p in c['parse']) guard(() => pair(Money.parse(p[0], p[1])))];
  out['bad'] = [for (final s in c['bad']) guard(() => pair(Money.parse(s, 'EUR')))];
  out['fmt'] = [for (final p in c['fmt']) guard(() => Money(p[0], p[1]).toString())];
  for (final op in ['add', 'sub']) {
    out[op] = [
      for (final p in c[op])
        guard(() {
          final a = Money(p[0], p[1]), b = Money(p[2], p[3]);
          return pair(op == 'add' ? a + b : a - b);
        })
    ];
  }
  out['split'] = [
    for (final p in c['split']) guard(() => [for (final m in Money(p[0], p[2]).split(p[1])) pair(m)])
  ];
  print('${args[1]}${jsonEncode(out)}');
}
