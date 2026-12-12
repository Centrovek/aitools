# Volume Limiter

Tiny Android app (Android 8+) that caps the tablet's media volume.
Pick a max % with the slider, tap **Start limiting**. Any attempt to raise media
volume above the cap is pushed back down. Survives reboots.

## Build
Open this folder in Android Studio and hit Run, or with the SDK + Gradle installed:

    gradle wrapper && ./gradlew assembleDebug
    adb install app/build/outputs/apk/debug/app-debug.apk

Note: a determined kid can still force-stop the app in Settings.
