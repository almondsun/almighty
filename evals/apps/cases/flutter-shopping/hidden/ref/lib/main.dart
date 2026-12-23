import 'dart:convert';

import 'package:material_ui/material_ui.dart';
import 'package:shared_preferences/shared_preferences.dart';

void main() => runApp(const ShoppingApp());

class ShoppingApp extends StatelessWidget {
  const ShoppingApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Shopping list',
        theme: ThemeData(colorSchemeSeed: Colors.teal),
        home: const ShoppingPage(),
      );
}

class Item {
  Item(this.name, {this.done = false});
  final String name;
  bool done;

  Map<String, Object> toJson() => {'name': name, 'done': done};
  static Item fromJson(Map<String, dynamic> j) => Item(j['name'] as String, done: j['done'] as bool);
}

class ShoppingPage extends StatefulWidget {
  const ShoppingPage({super.key});

  @override
  State<ShoppingPage> createState() => _ShoppingPageState();
}

class _ShoppingPageState extends State<ShoppingPage> {
  static const _key = 'items';
  final _name = TextEditingController();
  final _items = <Item>[];
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    final raw = prefs.getString(_key);
    if (raw == null) return;
    setState(() => _items.addAll((jsonDecode(raw) as List).map((j) => Item.fromJson(j as Map<String, dynamic>))));
  }

  Future<void> _save() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_key, jsonEncode(_items.map((i) => i.toJson()).toList()));
  }

  void _add() {
    final name = _name.text.trim();
    setState(() {
      if (name.isEmpty) {
        _error = 'Name required';
        return;
      }
      _error = null;
      _items.add(Item(name));
      _name.clear();
    });
    if (name.isNotEmpty) _save();
  }

  void _toggle(Item item, bool done) {
    setState(() => item.done = done);
    _save();
  }

  @override
  Widget build(BuildContext context) {
    final done = _items.where((i) => i.done).length;
    return Scaffold(
      appBar: AppBar(title: const Text('Shopping list')),
      body: SafeArea(
        child: Column(
          children: [
            Padding(
              padding: const EdgeInsets.all(16),
              child: Row(
                children: [
                  Expanded(
                    child: TextField(
                      controller: _name,
                      decoration: InputDecoration(labelText: 'Item name', errorText: _error),
                      onSubmitted: (_) => _add(),
                    ),
                  ),
                  const SizedBox(width: 12),
                  FilledButton(onPressed: _add, child: const Text('Add')),
                ],
              ),
            ),
            Text('$done of ${_items.length} done'),
            Expanded(
              child: ListView(
                children: [
                  for (final item in _items)
                    CheckboxListTile(
                      title: Text(item.name),
                      value: item.done,
                      onChanged: (v) => _toggle(item, v ?? false),
                    ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}
