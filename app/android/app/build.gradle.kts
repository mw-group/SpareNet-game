import java.util.Properties

plugins {
    id("com.android.application")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

// Firebase reads its settings from google-services.json beside this file. Without that file the app is
// built without Firebase and runs the same.
if (file("google-services.json").exists()) {
    apply(plugin = "com.google.gms.google-services")
    apply(plugin = "com.google.firebase.crashlytics")
}

// The key a release is signed with is kept outside the repository. NENDORY_ANDROID_KEY names the file that
// describes it (storeFile, storePassword, keyAlias, keyPassword); unsaid, it is looked for in ~/keys.
val keyFile = file(System.getenv("NENDORY_ANDROID_KEY") ?: "${System.getProperty("user.home")}/keys/nendory-android/key.properties")
val keyFacts = Properties().apply { if (keyFile.exists()) keyFile.inputStream().use { load(it) } }

android {
    namespace = "group.metaware.nendory"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    defaultConfig {
        // TODO: Specify your own unique Application ID (https://developer.android.com/studio/build/application-id.html).
        applicationId = "group.metaware.nendory"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    signingConfigs {
        if (keyFile.exists()) {
            create("release") {
                storeFile = keyFile.parentFile.resolve(keyFacts.getProperty("storeFile"))
                storePassword = keyFacts.getProperty("storePassword")
                keyAlias = keyFacts.getProperty("keyAlias")
                keyPassword = keyFacts.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            // Without the key file a release is signed with the debug key: it runs on a phone, but no store takes it.
            signingConfig = signingConfigs.getByName(if (keyFile.exists()) "release" else "debug")
        }
    }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

flutter {
    source = "../.."
}
