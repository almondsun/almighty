import com.android.build.api.variant.BuildConfigField

plugins {
  alias(libs.plugins.android.application)
  alias(libs.plugins.compose.compiler)
}

android {
  namespace = "com.example.pantry"
  compileSdk = 36

  defaultConfig {
    applicationId = "com.example.pantry"
    minSdk = 28
    // AGP 8 defaulted the target SDK to minSdk; AGP 9 defaults it to compileSdk. Kept as it was.
    targetSdk = 28
    versionCode = 24
    versionName = "2.4.1"
    resValue("string", "tagline", "Never run out of coffee again")
  }

  buildTypes {
    release {
      isMinifyEnabled = false
      proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
    }
  }
  compileOptions {
    sourceCompatibility = JavaVersion.VERSION_17
    targetCompatibility = JavaVersion.VERSION_17
  }
  buildFeatures {
    compose = true
    buildConfig = true
    resValues = true
  }
}

// The About line names the build: "debug" or "release".
androidComponents {
  onVariants { variant ->
    variant.buildConfigFields?.put("BUILD_LABEL", BuildConfigField("String", "\"${variant.buildType}\"", null))
  }
}

dependencies {
  implementation(platform(libs.androidx.compose.bom))
  implementation(libs.androidx.core.ktx)
  implementation(libs.androidx.activity.compose)
  implementation(libs.androidx.lifecycle.runtime.compose)
  implementation(libs.androidx.lifecycle.viewmodel.compose)
  implementation(libs.androidx.compose.ui)
  implementation(libs.androidx.compose.material3)
}
