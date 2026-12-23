# Added to the environment of the session's shell commands, unless the user set
# their own: a JDK that Gradle supports, whatever the system's default is, and
# the Android SDK with its tools.
export JAVA_HOME="${JAVA_HOME:-/usr/lib/jvm/java-21-openjdk}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Android/Sdk}"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/emulator:$PATH"
