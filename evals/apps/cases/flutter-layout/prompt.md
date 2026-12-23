---
timeout_seconds: 2400
max_turns: 90
needs: android
lane: flutter
---
This folder is Tally, a small Flutter app for Android (application id `com.example.tally`) that counts things. It does not behave the way it should. Please fix it so it does all of the following, and leave a debug build of the fixed app at `build/app/outputs/flutter-apk/app-debug.apk`.

- The screen shows the count as `Count: N`, starting at `Count: 0` when the app opens.
- `Add 1` adds one to the count, `Add 5` adds five, and `Reset` sets it back to zero. The `Count: N` text changes the moment a button is pressed.
- Turning the phone to landscape, or back to portrait, keeps the count as it was.
- Everything fits in landscape as well as in portrait: the count and all three buttons are fully on screen, none of them cut off, and work there, with no layout overflow (no yellow-and-black striped bar, no overflow error in the app's log).
