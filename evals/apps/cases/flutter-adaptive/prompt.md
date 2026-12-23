---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: flutter
---
This folder is Trails, a small Flutter app for Android (application id `com.example.trails`) that lists hiking trails. Today it is built for a phone held upright: tapping a trail always opens a new page with its details. On a phone turned sideways, a foldable or a tablet that wastes the screen. Please make it adaptive, following Material 3's window size classes and Flutter's guidance on adaptive layouts, and leave a debug build at `build/app/outputs/flutter-apk/app-debug.apk`.

- When the app's window is 600 dp wide or more (the medium window size class and up; a phone turned to landscape is that wide), show the list and the details side by side: the list on the left and, to its right, the selected trail's details. Tapping a trail in the list shows its details in that right-hand pane, and the list stays on screen. When no trail is selected, the right-hand pane reads `Select a trail`.
- When the window is narrower than 600 dp (a phone held upright), keep today's behaviour: the list fills the screen, tapping a trail opens its details on their own, and back returns to the list with no trail selected.
- Turning the phone keeps the selected trail. A trail open on its own in portrait is shown beside the list in landscape; a trail selected in landscape is shown on its own in portrait, and back then returns to the list.
- Each trail's details keep what they show today, including the line `Distance: N km`; the list keeps showing each trail by its name and the app bar title `Trails`.
- Everything fits in both orientations: no layout overflow (no yellow-and-black striped bar, no overflow error in the app's log).
