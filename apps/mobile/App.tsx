import { StatusBar } from 'expo-status-bar';
import { useState } from 'react';

import type { Org } from './src/demo';
import { CoordinatorHome } from './src/screens/CoordinatorScreen';
import { DonorHome } from './src/screens/DonorScreens';
import { FacilityHome } from './src/screens/FacilityScreens';
import { SignInScreen } from './src/screens/SignInScreen';
import { StoreProvider } from './src/store';

// Demo sign-in picks an organisation; each role gets its own screens. The store is shared,
// so food logged by a donor appears in the facility's inbox and on the coordinator dashboard.
export default function App() {
  const [org, setOrg] = useState<Org | null>(null);
  const signOut = () => setOrg(null);
  return (
    <StoreProvider>
      <StatusBar style="dark" />
      {!org && <SignInScreen onSignIn={setOrg} />}
      {org?.role === 'donor' && <DonorHome key={org.id} org={org} onSwitch={signOut} />}
      {org?.role === 'receiver' && <FacilityHome key={org.id} org={org} onSwitch={signOut} />}
      {org?.role === 'coordinator' && <CoordinatorHome org={org} onSwitch={signOut} />}
    </StoreProvider>
  );
}
