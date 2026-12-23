import 'package:material_ui/material_ui.dart';

void main() => runApp(const TrailsApp());

class Trail {
  const Trail(this.name, this.km, this.climb, this.difficulty, this.about);

  final String name;
  final String km;
  final int climb;
  final String difficulty;
  final String about;
}

const trails = [
  Trail('Cedar Ridge Loop', '7.2', 340, 'Moderate',
      'A shaded loop along the ridge, through old cedars, with two lookouts over the valley.'),
  Trail('Fox Hollow Path', '3.4', 80, 'Easy', 'A gentle walk through meadows and a beech wood. Good for children.'),
  Trail('Granite Falls Trail', '11.8', 720, 'Hard',
      'Steep switchbacks up to the falls, then back along the river. Wet rocks near the top.'),
  Trail('Heron Lake Circuit', '5.6', 45, 'Easy', 'Flat all the way round the lake, with a bird hide on the north shore.'),
  Trail('Lantern Peak Ascent', '14.1', 1120, 'Hard',
      'The long climb to the summit hut. Start early and carry water: there is none above the tree line.'),
  Trail('Mossy Creek Walk', '2.3', 20, 'Easy', 'A short boardwalk beside the creek, open all year.'),
  Trail('Old Mill Track', '8.9', 210, 'Moderate', 'Follows the old cart road to the ruined mill and the weir.'),
  Trail('Sunset Bluffs Route', '6.5', 390, 'Moderate', 'Out along the cliffs to the bluffs; best an hour before sunset.'),
];

class TrailsApp extends StatelessWidget {
  const TrailsApp({super.key});

  @override
  Widget build(BuildContext context) => MaterialApp(
        title: 'Trails',
        theme: ThemeData(colorSchemeSeed: Colors.green),
        home: const TrailsHome(),
      );
}

/// The trails and the selected one. The selection lives here, above the layout, so it survives a change of
/// window size: from 600 dp wide (Material's medium window size class) the list and the selected trail sit side
/// by side; below that the list and the selected trail's page take turns, and back returns to the list.
class TrailsHome extends StatefulWidget {
  const TrailsHome({super.key});

  @override
  State<TrailsHome> createState() => _TrailsHomeState();
}

class _TrailsHomeState extends State<TrailsHome> {
  Trail? _selected;

  void _select(Trail? trail) => setState(() => _selected = trail);

  @override
  Widget build(BuildContext context) {
    final selected = _selected;
    if (MediaQuery.sizeOf(context).width >= 600) {
      return Scaffold(
        appBar: AppBar(title: const Text('Trails')),
        body: SafeArea(
          top: false,
          child: Row(
            children: [
              SizedBox(width: 320, child: TrailList(selected: selected, onOpen: _select)),
              const VerticalDivider(width: 1),
              Expanded(
                child: selected == null
                    ? const Center(child: Text('Select a trail'))
                    : SingleChildScrollView(key: ValueKey(selected.name), child: TrailDetail(trail: selected)),
              ),
            ],
          ),
        ),
      );
    }
    return PopScope(
      canPop: selected == null,
      onPopInvokedWithResult: (didPop, _) {
        if (!didPop) _select(null);
      },
      child: selected == null
          ? Scaffold(
              appBar: AppBar(title: const Text('Trails')),
              body: SafeArea(top: false, child: TrailList(selected: null, onOpen: _select)),
            )
          : Scaffold(
              appBar: AppBar(leading: BackButton(onPressed: () => _select(null)), title: Text(selected.name)),
              body: SafeArea(top: false, child: SingleChildScrollView(child: TrailDetail(trail: selected))),
            ),
    );
  }
}

class TrailList extends StatelessWidget {
  const TrailList({super.key, required this.selected, required this.onOpen});

  final Trail? selected;
  final ValueChanged<Trail> onOpen;

  @override
  Widget build(BuildContext context) {
    return ListView(
      children: [
        for (final trail in trails)
          ListTile(
            leading: const Icon(Icons.terrain),
            title: Text(trail.name),
            selected: trail == selected,
            onTap: () => onOpen(trail),
          ),
      ],
    );
  }
}

class TrailDetail extends StatelessWidget {
  const TrailDetail({super.key, required this.trail});

  final Trail trail;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final colors = Theme.of(context).colorScheme;
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Container(
            height: 200,
            decoration: BoxDecoration(color: colors.primaryContainer, borderRadius: BorderRadius.circular(16)),
            child: Icon(Icons.landscape, size: 96, color: colors.onPrimaryContainer),
          ),
          const SizedBox(height: 16),
          Text(trail.name, style: text.headlineSmall),
          const SizedBox(height: 8),
          Text('Distance: ${trail.km} km', style: text.titleMedium),
          Text('Climb: ${trail.climb} m', style: text.titleMedium),
          Text('Difficulty: ${trail.difficulty}', style: text.titleMedium),
          const SizedBox(height: 12),
          Text(trail.about, style: text.bodyLarge),
        ],
      ),
    );
  }
}
