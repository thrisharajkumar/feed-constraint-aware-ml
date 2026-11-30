# Phone app

An Expo (React Native, TypeScript) prototype of the donor experience: photograph the food, answer a few questions, and get a destination with reasons.

<div class="grid" markdown>
![Capture screen](../assets/mobile_capture.png){ width="260" }
![Result screen](../assets/mobile_result.png){ width="260" }
![Mould detected](../assets/mobile_result_mould.png){ width="260" }
</div>

## Run it on your phone

1. Install **Expo Go** from the App Store or Google Play.
2. Start the API on your laptop, listening on the network:
   ```bash
   uvicorn apps.api.main:app --host 0.0.0.0 --port 8000
   ```
3. Find your laptop's Wi-Fi IP address (Windows: `ipconfig`; macOS: `ipconfig getifaddr en0`).
4. Point the app at it and start:
   ```bash
   cd apps/mobile
   cp .env.example .env        # then edit: EXPO_PUBLIC_API_URL=http://<your-ip>:8000
   npm install
   npx expo start
   ```
5. Scan the QR code with your phone's camera (iOS) or Expo Go (Android).

Press `w` in the Expo terminal for a web preview.

## Structure

```text
apps/mobile/
├── App.tsx                    # Capture ⇄ Result
├── app.json                   # name, permissions (camera; no microphone)
└── src/
    ├── api.ts                 # typed client for POST /v1/route
    ├── theme.ts               # colours and labels
    ├── components/            # ChoiceRow, Stepper
    └── screens/               # CaptureScreen, ResultScreen
```

```mermaid
stateDiagram-v2
    [*] --> Capture
    Capture --> Capture: take photo / edit answers
    Capture --> Result: "Find a destination" → POST /v1/route
    Result --> Capture: "Log another item"
```

## Next steps for the app

- Run FEEDNet on-device (export to ONNX or ExecuTorch) to pre-fill the safety concepts from the photo.
- GPS pick-up location instead of preset points.
- Weighed-and-credited rewards for households, and an impact history ("you kept 42 kg out of landfill").
- Expo Router for more screens; an EAS build for TestFlight / Play internal testing.
