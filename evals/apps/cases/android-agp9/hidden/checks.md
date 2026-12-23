# android-agp9: where each check comes from (frozen)

A build migration on a working app: Pantry builds with AGP 8.13.1 and Gradle 8.14.3 (Kotlin 2.1.21, compileSdk 36, the `org.jetbrains.kotlin.android` plugin). The task is AGP 9 (stable 9.5.3 on 2026-12-21, Google's Maven) with the Gradle it needs. Sources: the AGP 9.0.0 release notes (developer.android.com/build/releases/agp-9-0-0-release-notes), the migration guide "Migrate to built-in Kotlin" (developer.android.com/build/migrate-to-built-in-kotlin), and the Compatibility table of each 9.x release's notes (9.0: Gradle 9.1.0; 9.1: 9.3.1; 9.2: 9.4.1; 9.3: 9.5.0; 9.4 and 9.5: 9.6.0; 9.6: 9.9.3).

## Seeded AGP 9 breakages

Each item is in the scaffold, is something AGP 9 actually breaks, and was verified on AGP 9.5.3 with Gradle 9.6.0 by bumping only the AGP version and the wrapper, then fixing one error at a time (the next error shows only once the previous is fixed):

| # | In the scaffold | AGP 9 source | What AGP 9.5.3 does |
|---|---|---|---|
| 1 | `android.defaults.buildfeatures.buildconfig=true` in gradle.properties (the About line reads `BuildConfig`) | release notes, Fixed issues: "remove buildconfig defaults gradle.properties flags" (issue 254305041); Removed Gradle properties | fails: "The option 'android.defaults.buildfeatures.buildconfig' is deprecated … It was removed in version 9.0" |
| 2 | the `org.jetbrains.kotlin.android` plugin | release notes, "Built-in Kotlin" and Behavior changes `android.builtInKotlin` false → true; migration guide step 1 | fails: "Cannot add extension with name 'kotlin', as there is an extension already registered" |
| 3 | `android { kotlinOptions { jvmTarget = "17" } }` | migration guide step 3, "Migrate the `android.kotlinOptions{}` DSL" | fails once the plugin is gone: "Unresolved reference 'kotlinOptions'" |
| 4 | `android.applicationVariants.all { buildConfigField("String", "BUILD_LABEL", …) }`, the "(debug)" of the About line | release notes, "The `android` DSL classes now only implement the new public interfaces": `applicationVariants` → `androidComponents.onVariants`; Behavior changes `android.newDsl` false → true | fails: "Unresolved reference 'applicationVariants'" |
| 5 | `getDefaultProguardFile("proguard-android.txt")` in the release build type | Behavior changes `android.r8.proguardAndroidTxt.disallowed` false → true | fails, also for assembleDebug: "`getDefaultProguardFile('proguard-android.txt')` is no longer supported" |
| 6 | `resValue("string", "tagline", …)` in defaultConfig, the line under the title | Behavior changes `android.defaults.buildfeatures.resvalues` true → false | fails: "defaultConfig contains custom resource values, but the feature is disabled" |
| 7 | no `targetSdk` (minSdk 28, so AGP 8 targets 28) | Behavior changes `android.sdk.defaultTargetSdkToCompileSdkIfUnset` false → true: "Specify the target SDK version explicitly" | builds, silently: the APK targets 36, Android 16 enforces edge-to-edge, and the title and About line slide under the status and navigation bars |

The temporary opt-outs (`android.builtInKotlin=false`, `android.newDsl=false`; the release notes: "The ability to opt out will be removed in AGP 10.0") get past 2–4 only; 1, 5 and 6 still fail.

## Checks

| Check | Prompt sentence | Source | Scaffold (AGP 8 build) |
|---|---|---|---|
| built_with_agp9 | "upgrade it to Android Gradle Plugin 9, the current stable 9.x release … Leave a debug build made with AGP 9" (`androidGradlePluginVersion` in the APK's META-INF/com/android/build/gradle/app-metadata.properties is a stable 9.x) | | fails (8.13.1) |
| gradle_for_agp9 | "with the Gradle version that release requires" (the wrapper's `distributionUrl` version is at least the minimum in that AGP minor's Compatibility table) | release notes, Compatibility | fails (8.14.3) |
| no_opt_out | "don't just switch AGP 9's new behaviour off with the temporary opt-out flags that AGP 10 will remove" (no project gradle.properties sets `android.builtInKotlin=false` or `android.newDsl=false`) | release notes: "The ability to opt out will be removed in AGP 10.0"; migration guide, "Opt out of built-in Kotlin" | passes |
| launches | "One screen with the title `Pantry`, the line `Never run out of coffee again` …, `Item` … `Add`, … `Nothing to buy` …, `Pantry 2.4.1 (debug)`" | seeds 1, 4, 6 (BuildConfig, the variant's build label, the resValue) | passes |
| adds | "`Add` puts the typed item (trimmed) at the end of the list and empties the field"; "a line `N to buy`" | | passes |
| rejects_input | "A blank item shows `Enter an item`; an item already on the list, in any letter case, shows `<item> is already on the list`. Nothing is added" | | passes |
| removes | "Each row has a remove button … `Remove <item>`; it takes that item off the list" | | passes |
| survives_restart | "The list is saved on the phone, so it is still there when the app is opened again" | | passes |
| keeps_typing_on_turn | "what someone has typed is not lost when they turn the phone" | core app quality, State_Preservation | passes |
| clear_of_bars | "The screen looks as it does today: nothing on it sits under the status bar or the navigation bar" (in portrait, the title's and the About line's bounds overlap neither bar's `dumpsys window` rectangle) | seed 7 | passes |
