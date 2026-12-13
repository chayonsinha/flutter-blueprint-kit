# Platforms, packages and toolchain

Populate only after checking the selected installed SDK and current official compatibility docs.
Do not copy version numbers from another app or from this template, and do not equate an SDK constraint with the installed version.
Use [PROJECT_HEALTH.md](PROJECT_HEALTH.md) to verify readiness and
[DEPENDENCY_UPGRADES.md](DEPENDENCY_UPGRADES.md) before changing this toolchain.

Kit last field-tested with Flutter 3.50.0 / Dart 3.14.0, Xcode 27.2, AGP 9.3.1, Gradle 9.5.0,
Kotlin 2.4.20 and JDK 21 on macOS (2026-11-18, iOS/Android only). This is evidence about the kit, not
a requirement for the project; record the project's own versions below.

## Toolchain record

| Tool | Exact selected/resolved version | Source/date | Verified command/build |
| --- | --- | --- | --- |
| Flutter channel/revision | UNRESOLVED | | |
| Dart SDK and language constraint | UNRESOLVED | | |
| Xcode/Apple SDK, deployment targets | if selected | | |
| Android AGP/Gradle/Kotlin/JDK/SDK/NDK | if selected | | |
| Node/npm/Firebase CLI/FlutterFire CLI/Java emulator runtime | if selected | | |
| Windows compiler/SDK, Linux compiler/CMake/GTK, macOS tools | if selected | | |

Capture flutter --version, flutter doctor -v, selected native tool versions and resolved lockfiles.
Use a documented exact SDK selection mechanism where needed; commit app pubspec.lock, backend
package-lock.json and native package lockfiles intended for reproducible builds. Do not commit
machine-specific SDK paths, generated caches or signing secrets. Update records with upgrades.

## Capability matrix

For every selected integration list package/resolved version, official support for each selected
platform, minimum OS/toolchain, required native setup, fallback and test evidence. Include auth,
database, secure storage, push, crash reporting, maps, file picking/sharing, export and updates as
applicable. A package's pub.dev platform badge alone does not prove all its features work there.

Do not assume !kIsWeb means iOS/Android or that desktop-target Firebase initialization works.
Use explicit supported-platform adapters/conditional imports to keep dart:io out of web builds.
Unsupported required capabilities need a user decision, not silent no-ops.

## Apple targets

Selected iOS/macOS targets use Flutter's Swift Package Manager integration only. CocoaPods is being
retired and is not a fallback: no Podfile, no `pod install`, no mixed configuration.
Enable it using the selected Flutter release's supported configuration. When the global
`flutter config` disables SPM, enable it for this project only in `pubspec.yaml`:

```yaml
flutter:
  config:
    enable-swift-package-manager: true
```

Set this right after `flutter create`, before the first `pub add` or build. Global config stays untouched. Verify every native plugin's actual Swift package support and
dependency compatibility before adding it. A plugin without Swift package support is unsupported on
Apple targets: present an SPM-capable alternative, dropping the capability, or deferring the platform
for the owner to choose. Never add it through CocoaPods.

After the first iOS/macOS build, verify that no `Podfile`, `Podfile.lock` or `Pods/` exists. If one
appeared, remove the integration (`pod deintegrate`, the Pods xcconfig
includes and the workspace's Pods reference), apply the SPM setting and rebuild.

Choose minimum OS from product needs plus the highest required SDK/plugin minimum. Preserve generated
plugin package ownership; don't manually patch generated files. Commit and synchronize the native
Package.resolved files the generated project actually uses. Do not invent a second copy if only one
exists. After dependency upgrades perform targeted clean/package resolution and selected-platform
builds; remove only project-relevant caches, not broad machine directories.

iOS archive/IPA and macOS signing/notarization need supported Apple hosts, Xcode, provisioning and
capabilities. An unsigned compile proves compilation, not distribution signing or device behavior.
Do not infer current compiler version from SWIFT_VERSION or LastUpgradeCheck metadata.

## Flutter template changes

Flutter 3.50+ app templates import `package:material_ui/material_ui.dart` and add a `material_ui`
dependency instead of importing `package:flutter/material.dart`. Keep the generated import style
the selected SDK produces; don't rewrite it to match older examples. Record template differences
you rely on here.

## Android

Use Kotlin DSL and Flutter-generated native structure. Check the AGP/Gradle/Kotlin/Flutter matrix
as a set. Gradle daemon JDK and Java/Kotlin bytecode targets are different settings; record both.
Choose compile/target/min SDK and NDK compatible with product, plugins and distribution requirements.
Do not independently upgrade every tool to its newest release. Apply Google Services/Crashlytics,
desugaring and permissions only when selected integrations require them.

Release builds must fail without proper signing configuration; no release debug-key fallback.
Keep keystores/passwords outside Git. Verify artifact application ID, version name/code and certificate.

## Web and native desktop

Web needs direct-route reloads, selected Hosting rewrites, OAuth-compatible headers, service-worker
strategy, accessible keyboard behavior and cache testing across a release. Only content-addressed/
versioned asset paths may be immutable. Public config injected at build time is visible to users.

Windows, macOS and Linux each need their native project, compatible build host/toolchain, package
matrix and explicit distribution/update strategy. Record installer/signing/notarization choices.
Generate PowerShell tooling or document WSL/Bash explicitly on Windows. A shell choice does not
replace the native Windows SDK/compiler requirement; invoke and verify the Windows toolchain. Never claim a Linux build
was verified by a successful macOS or web build. CI runner selection follows selected targets.
