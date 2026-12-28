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
        versionCode = 4
        versionName = "1.2.1"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
