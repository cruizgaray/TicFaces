plugins {
    id("com.android.application")
}

android {
    namespace = "com.ticwatch.ticforge"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.ticwatch.ticforge"
        minSdk = 33
        targetSdk = 34
        versionCode = 1
        versionName = "1.0.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
