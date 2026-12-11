import { Anton_400Regular, useFonts } from '@expo-google-fonts/anton';
import { Stack } from 'expo-router';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useEffect, useState } from 'react';
import { StyleSheet, View } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import { BootScreen } from '@/components/BootScreen';
import { useAuthStore } from '@/stores/auth';
import '@/tasks/backgroundLocation';

void SplashScreen.preventAutoHideAsync();

export default function RootLayout() {
  const hydrate = useAuthStore((state) => state.hydrate);
  const ready = useAuthStore((state) => state.ready);
  const [fontsLoaded, fontError] = useFonts({ Anton_400Regular });
  const [minimumElapsed, setMinimumElapsed] = useState(false);

  useEffect(() => {
    void hydrate();
    const timer = setTimeout(() => setMinimumElapsed(true), 2200);
    return () => clearTimeout(timer);
  }, [hydrate]);

  useEffect(() => {
    void SplashScreen.hideAsync();
  }, []);

  return (
    <SafeAreaProvider>
      <StatusBar style="dark" />
      <View style={styles.root}>
        <Stack screenOptions={{ headerShown: false }} />
        {!(ready && (fontsLoaded || fontError) && minimumElapsed) ? (
          <View style={styles.overlay}>
            <BootScreen />
          </View>
        ) : null}
      </View>
    </SafeAreaProvider>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  overlay: { position: 'absolute', top: 0, right: 0, bottom: 0, left: 0 },
});
