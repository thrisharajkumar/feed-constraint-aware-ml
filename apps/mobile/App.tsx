import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';

import type { RouteResult } from './src/api';
import { CaptureScreen } from './src/screens/CaptureScreen';
import { ResultScreen } from './src/screens/ResultScreen';

// Two screens, switched with state: Capture -> Result. Expo Router can replace this once the
// app grows (history, profile, rewards).
export default function App() {
  const [result, setResult] = useState<{ data: RouteResult; photo: string | null } | null>(null);
  return (
    <>
      <StatusBar style="dark" />
      {result ? (
        <ResultScreen result={result.data} photoUri={result.photo} onBack={() => setResult(null)} />
      ) : (
        <CaptureScreen onResult={(data, photo) => setResult({ data, photo })} />
      )}
    </>
  );
}
