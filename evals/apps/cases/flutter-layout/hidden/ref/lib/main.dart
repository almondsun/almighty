import 'package:material_ui/material_ui.dart';

void main() => runApp(const TallyApp());

class TallyApp extends StatelessWidget {
  const TallyApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Tally',
        theme: ThemeData(colorSchemeSeed: Colors.indigo),
        home: const TallyPage(),
      );
}

/// The tally screen: a short introduction beside (or above) the counter. The count lives here, above the
/// layout that changes with the orientation, so turning the phone keeps it.
class TallyPage extends StatefulWidget {
  const TallyPage({super.key});

  @override
  State<TallyPage> createState() => _TallyPageState();
}

class _TallyPageState extends State<TallyPage> {
  int _count = 0;

  void _set(int value) => setState(() => _count = value);

  @override
  Widget build(BuildContext context) {
    final panel = CounterPanel(count: _count, onChanged: _set);
    return Scaffold(
      appBar: AppBar(title: const Text('Tally')),
      body: SafeArea(
        child: OrientationBuilder(
          builder: (context, orientation) {
            if (orientation == Orientation.portrait) {
              return Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [const Intro(), Expanded(child: panel)],
              );
            }
            return Row(
              children: [const Expanded(child: Intro()), Expanded(child: panel)],
            );
          },
        ),
      ),
    );
  }
}

class Intro extends StatelessWidget {
  const Intro({super.key});

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisSize: MainAxisSize.min,
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Keep count', style: text.headlineSmall),
          const SizedBox(height: 8),
          Text('Count people at the door, laps, cups of coffee: anything.', style: text.bodyMedium),
        ],
      ),
    );
  }
}

class CounterPanel extends StatelessWidget {
  const CounterPanel({super.key, required this.count, required this.onChanged});

  final int count;
  final ValueChanged<int> onChanged;

  @override
  Widget build(BuildContext context) {
    return LayoutBuilder(
      builder: (context, constraints) => SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: ConstrainedBox(
          constraints: BoxConstraints(minHeight: constraints.maxHeight - 32),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Text('Count: $count', style: const TextStyle(fontSize: 40, fontWeight: FontWeight.bold)),
              const SizedBox(height: 12),
              _wide(FilledButton(onPressed: () => onChanged(count + 1), child: const Text('Add 1'))),
              const SizedBox(height: 8),
              _wide(FilledButton.tonal(onPressed: () => onChanged(count + 5), child: const Text('Add 5'))),
              const SizedBox(height: 8),
              _wide(OutlinedButton(onPressed: () => onChanged(0), child: const Text('Reset'))),
            ],
          ),
        ),
      ),
    );
  }

  Widget _wide(Widget button) => SizedBox(width: double.infinity, height: 52, child: button);
}
