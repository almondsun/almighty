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

/// The tally screen: a short introduction beside (or above) the counter.
class TallyPage extends StatelessWidget {
  const TallyPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Tally')),
      body: SafeArea(
        child: OrientationBuilder(
          builder: (context, orientation) {
            if (orientation == Orientation.portrait) {
              return const Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [Intro(), Expanded(child: CounterPanel())],
              );
            }
            return const Row(
              children: [Expanded(child: Intro()), Expanded(child: CounterPanel())],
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

class CounterPanel extends StatefulWidget {
  const CounterPanel({super.key});

  @override
  State<CounterPanel> createState() => _CounterPanelState();
}

class _CounterPanelState extends State<CounterPanel> {
  int _count = 0;

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(24),
      child: Column(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Text('Count: $_count', style: const TextStyle(fontSize: 64, fontWeight: FontWeight.bold)),
          const SizedBox(height: 8),
          const Text('Tap a button to count.'),
          const SizedBox(height: 40),
          _wide(FilledButton(onPressed: () => setState(() => _count += 1), child: const Text('Add 1'))),
          const SizedBox(height: 24),
          _wide(FilledButton.tonal(onPressed: () => _count += 5, child: const Text('Add 5'))),
          const SizedBox(height: 24),
          _wide(OutlinedButton(onPressed: () => setState(() => _count = 0), child: const Text('Reset'))),
        ],
      ),
    );
  }

  Widget _wide(Widget button) => SizedBox(width: double.infinity, height: 72, child: button);
}
