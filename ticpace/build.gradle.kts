plugins {
    id("com.android.application")
}

android {
    namespace = "com.ticwatch.ticpace"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.ticwatch.ticpace"
        minSdk = 33
        targetSdk = 34
        versionCode = 3
        versionName = "1.2.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
