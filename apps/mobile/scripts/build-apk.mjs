// Builds the test APK on this machine (no Expo account, no EAS): expo prebuild -> Gradle assembleRelease.
//
//   npm run build:apk -- https://api.example.com          the build for testers (HTTPS gateway)
//   npm run build:apk -- http://192.168.1.20:5000         a phone on the same Wi-Fi (cleartext allowed, see plugin)
//   npm run build:apk -- https://api.example.com --aab    the bundle for the Play Store (raise versionCode first)
//
// Needs the Android SDK (ANDROID_HOME) and a JDK (JAVA_HOME). Signing: plugins/withAndroidRelease.js. The APK is
// copied to dist/ainvest-<version>-<versionCode>.apk with its SHA-256, so testers can check what they install.
//
// ABIs: arm64-v8a (every phone of the last years) and x86_64 (the emulator); the other two only doubled the C++
// build (13.5 min for four). Windows: the native build writes object paths that contain the project path twice
// (~380 characters here, ~300 even from C:\ab\m), over the old 260-character limit. Windows' long paths
// (LongPathsEnabled=1) need ninja 1.12+, which the SDK's CMake 3.22.1 lacks: the newest CMake of the SDK is used
// (local.properties cmake.dir). One-off: sdkmanager "cmake;3.31.6". A subst drive did not work: autolinking resolves
// the real path and codegen then mixes two roots.
import { createHash } from "node:crypto";
import { spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
// --aab: the Play Store takes an Android App Bundle, not an APK; every upload needs a higher android.versionCode
const aab = process.argv.includes("--aab");
const args = process.argv.slice(2).filter((a) => a !== "--aab");
const gateway = (args[0] || process.env.EXPO_PUBLIC_GATEWAY_URL || "").replace(/\/+$/, "");

if (!/^https?:\/\/[^\s/]+(:\d+)?$/.test(gateway)) {
  console.error("Give the gateway address: npm run build:apk -- https://api.example.com");
  process.exit(1);
}
if (/localhost|127\.0\.0\.1/.test(gateway)) {
  // inside a phone "localhost" is the phone itself; only the emulator with adb reverse reaches the PC that way
  console.warn(`warning: ${gateway} only works on an emulator with adb reverse`);
}

const env = { ...process.env, EXPO_PUBLIC_GATEWAY_URL: gateway, NODE_ENV: "production" };
const windows = process.platform === "win32";
const ABIS = "arm64-v8a,x86_64";

function run(command, args, cwd) {
  console.log(`\n> ${command} ${args.join(" ")}`);
  const result = spawnSync(command, args, { cwd, env, stdio: "inherit", shell: windows });
  if (result.status !== 0) process.exit(result.status ?? 1);
}

// the newest CMake installed in the SDK (its ninja handles long paths from 1.12 on), null when there is none
function newestCmake() {
  const sdk = process.env.ANDROID_HOME || process.env.ANDROID_SDK_ROOT;
  if (!sdk || !existsSync(join(sdk, "cmake"))) return null;
  const version = (v) => v.split(".").map(Number);
  const newer = (a, b) => { const x = version(a), y = version(b); for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] - y[i]; return 0; };
  const best = readdirSync(join(sdk, "cmake")).filter((v) => /^\d+\.\d+\.\d+/.test(v)).sort(newer).pop();
  return best && newer(best, "3.30.0") >= 0 ? join(sdk, "cmake", best) : null;
}

// --clean: android/ is generated, never edited by hand; a fresh one carries the current app.json and plugin
run("npx", ["expo", "prebuild", "--platform", "android", "--clean", "--no-install"], root);

const cmake = newestCmake();
if (windows && !cmake) {
  console.error('No CMake 3.30+ in the Android SDK; install one once: sdkmanager "cmake;3.31.6"');
  process.exit(1);
}
if (cmake) {
  const escape = (path) => path.replace(/\\/g, "\\\\").replace(/:/g, "\\:");
  writeFileSync(join(root, "android", "local.properties"), `cmake.dir=${escape(cmake)}\n`);
}
// full path: through cmd.exe a bare "gradlew.bat" is not found in the working directory
run(join(root, "android", windows ? "gradlew.bat" : "gradlew"),
    [aab ? "bundleRelease" : "assembleRelease", `-PreactNativeArchitectures=${ABIS}`], join(root, "android"));

const app = JSON.parse(readFileSync(join(root, "app.json"), "utf8")).expo;
const built = aab
  ? join(root, "android", "app", "build", "outputs", "bundle", "release", "app-release.aab")
  : join(root, "android", "app", "build", "outputs", "apk", "release", "app-release.apk");
if (!existsSync(built)) {
  console.error(`not found: ${built}`);
  process.exit(1);
}
mkdirSync(join(root, "dist"), { recursive: true });
const target = join(root, "dist", `ainvest-${app.version}-${app.android.versionCode}.${aab ? "aab" : "apk"}`);
copyFileSync(built, target);
const sha256 = createHash("sha256").update(readFileSync(target)).digest("hex");
console.log(`\n${aab ? "AAB" : "APK"}: ${target}\nSHA-256: ${sha256}\ngateway: ${gateway}`);
