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
        home: const TrailListPage(),
      );
}

/// The list of trails. Tapping one opens its page.
class TrailListPage extends StatelessWidget {
  const TrailListPage({super.key});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Trails')),
      body: TrailList(
        onOpen: (trail) => Navigator.of(context).push(
          MaterialPageRoute<void>(builder: (_) => TrailPage(trail: trail)),
        ),
      ),
    );
  }
}

class TrailList extends StatelessWidget {
  const TrailList({super.key, required this.onOpen});

  final ValueChanged<Trail> onOpen;

  @override
  Widget build(BuildContext context) {
    return ListView(
      children: [
        for (final trail in trails)
          ListTile(
            leading: const Icon(Icons.terrain),
            title: Text(trail.name),
            onTap: () => onOpen(trail),
          ),
      ],
    );
  }
}

/// One trail's page.
class TrailPage extends StatelessWidget {
  const TrailPage({super.key, required this.trail});

  final Trail trail;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(trail.name)),
      body: TrailDetail(trail: trail),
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
