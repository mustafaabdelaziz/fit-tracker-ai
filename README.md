# FitTrack AI — MVP 0.1

A Fitbit-inspired Android-ready nutrition and fitness tracker. The current frontend is an installable PWA and a Capacitor Android wrapper source project.

## Included now
- Daily calorie and macro dashboard.
- Meal diary with AI nutrition estimate endpoint.
- Egyptian Arabic voice dictation via Android Chrome/Web Speech Recognition (browser support varies).
- Review/edit AI estimates before saving.
- Weight and goal tracking; prefilled with the starting values supplied for this project (79.8 kg current, 75 kg goal).
- Workout log and water counter.
- Offline-first local persistence using browser localStorage and static asset caching.
- FastAPI endpoint that calls OpenAI from the server, keeping the secret key out of the APK.

## Run the API
1. Install Docker Engine / Docker Desktop.
2. Copy `.env.example` to `.env` and add your OpenAI API key.
3. Run `docker compose up --build -d`.
4. Check `http://localhost:8000/health` and API docs at `http://localhost:8000/docs`.
5. Deploy the API to a public HTTPS host before using it from your phone outside your local network.

## Preview the frontend
Serve the `web` folder over HTTP (not file://), for example:

```bash
python -m http.server 5173 --directory web
```

Open `http://localhost:5173`. Set the deployed API URL in Profile → AI connection.

## Build an Android APK (requires Android Studio + Android SDK)
This workspace does not include Android SDK / Gradle build tools, so a signed or installable APK cannot be compiled in this environment. The source is prepared for Capacitor:

```bash
npm install
npx cap add android
npx cap sync android
npx cap open android
```

In Android Studio:
- Install Android SDK Platform 35 (or the version requested by the generated project) and Android Build Tools.
- Build → Build Bundle(s) / APK(s) → Build APK(s).
- For a release APK, generate a signing key using Build → Generate Signed Bundle / APK.

The generated debug APK is normally under `android/app/build/outputs/apk/debug/app-debug.apk`.

## Important security and product notes
- Never commit `.env`, API keys, or signing keys.
- AI macro and calorie values are estimates; verify portions and edit them before adding to the diary.
- Local data currently lives on this device/browser profile. Cloud backup, user accounts, cross-device sync, barcode scanning, Health Connect and wearable sync are not included in this MVP yet.
- Calorie and macro targets are editable starting defaults, not a personalized prescription. Confirm targets using your age, height, sex, activity and goals.

## Build APK automatically with GitHub Actions

This repository includes `.github/workflows/build-apk.yml`. To create an installable debug APK without installing Python or Android Studio on your phone:

1. Upload this project folder to a GitHub repository (the repository must contain `package.json` at its root).
2. Open the repository's **Actions** tab and run **Build FitTrack AI APK** (or push to `main`).
3. When the workflow finishes, open its run and download the `FitTrack-AI-debug-apk` artifact.
4. Extract `app-debug.apk` and install it on Android. Android may ask you to allow installs from that source.

The debug APK is for personal testing. A production release should be signed with a private release key. The OpenAI API backend must also be deployed to HTTPS and configured in the app before AI meal analysis works outside a local development environment.
