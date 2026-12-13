// The gateway address is fixed when the JavaScript bundle is built: Expo inlines EXPO_PUBLIC_* variables at bundle
// time, so a test APK is built with the server's HTTPS address (scripts/build-apk.mjs) and needs no settings screen.
// It is public by nature (it ships inside the APK): never put a secret in an EXPO_PUBLIC_ variable.
//
// Without it (npm run android, development): "localhost" works on the emulator through `adb reverse` (npm run ports),
// which forwards the gateway port to the PC; 10.0.2.2 timed out from inside Expo Go and .NET only listens on 127.0.0.1.
const DEV_GATEWAY_URL = "http://localhost:5000";

// the app talks to the Edge Gateway only; the gateway checks the token and forwards each path to its service
// (/auth -> Identity, /api/Profiles -> Finance Profile, /ai -> AI). The services' own ports are not used here.
export const GATEWAY_URL = (process.env.EXPO_PUBLIC_GATEWAY_URL || DEV_GATEWAY_URL).replace(/\/+$/, "");

export const REQUEST_TIMEOUT_MS = 10000;

// /ai/** runs the local language model behind the gateway: an answer can take tens of seconds on a laptop GPU
export const AI_REQUEST_TIMEOUT_MS = 70000;
