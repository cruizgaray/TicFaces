plugins {
    id("com.android.application")
}

android {
    namespace = "com.ticwatch.ticpop"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.ticwatch.ticpop"
        minSdk = 33
        targetSdk = 34
        versionCode = 2
        versionName = "1.0.1"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
