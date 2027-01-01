plugins {
    id("com.android.application")
}

android {
    namespace = "com.ticwatch.ticatlas"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.ticwatch.ticatlas"
        minSdk = 33
        targetSdk = 34
        versionCode = 2
        versionName = "1.1.0"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            signingConfig = signingConfigs.getByName("debug")
        }
    }
}
