plugins {
    id("com.android.application")
}

android {
    namespace = "com.ticwatch.ticbig2"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.ticwatch.ticbig2"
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
