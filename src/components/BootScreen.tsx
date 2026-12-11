import { useEffect, useState } from 'react';
import { Animated, StyleSheet, Text, useWindowDimensions, View } from 'react-native';
import { useSafeAreaInsets } from 'react-native-safe-area-context';

const BUS_WIDTH = 230;
const BUS_HEIGHT = 116;
const WHEEL_SIZE = 34;
const INK = '#111111';
const YELLOW = '#FFC82C';

export function BootScreen() {
  const { width, height } = useWindowDimensions();
  const insets = useSafeAreaInsets();
  const [trackWidth, setTrackWidth] = useState(320);
  const [progress] = useState(() => new Animated.Value(0));
  const [fillProgress] = useState(() => new Animated.Value(0));
  const [spin] = useState(() => new Animated.Value(0));
  const [bounce] = useState(() => new Animated.Value(0));

  useEffect(() => {
    const drive = Animated.loop(
      Animated.timing(progress, { toValue: 1, duration: 2200, useNativeDriver: true }),
    );
    const fill = Animated.loop(
      Animated.timing(fillProgress, { toValue: 1, duration: 2200, useNativeDriver: false }),
    );
    const wheels = Animated.loop(
      Animated.timing(spin, { toValue: 1, duration: 500, useNativeDriver: true }),
    );
    const suspension = Animated.loop(Animated.sequence([
      Animated.timing(bounce, { toValue: 1, duration: 220, useNativeDriver: true }),
      Animated.timing(bounce, { toValue: 0, duration: 220, useNativeDriver: true }),
    ]));
    drive.start();
    fill.start();
    wheels.start();
    suspension.start();
    return () => {
      drive.stop();
      fill.stop();
      wheels.stop();
      suspension.stop();
    };
  }, [progress, fillProgress, spin, bounce]);

  const travel = progress.interpolate({
    inputRange: [0, 1], outputRange: [0, Math.max(0, trackWidth - BUS_WIDTH)],
  });
  const wheelRotation = spin.interpolate({ inputRange: [0, 1], outputRange: ['0deg', '360deg'] });
  const bodyBounce = bounce.interpolate({ inputRange: [0, 1], outputRange: [0, -2] });
  const fillWidth = fillProgress.interpolate({ inputRange: [0, 1], outputRange: [0, Math.max(0, trackWidth - 4)] });

  return (
    <View style={[styles.container, { paddingTop: insets.top + 16, paddingBottom: Math.max(20, insets.bottom + 12) }]}>
      <View pointerEvents="none" style={styles.grid}>
        {Array.from({ length: Math.ceil(width / 34) }, (_, index) => (
          <View key={`v${index}`} style={[styles.gridVertical, { left: index * 34 }]} />
        ))}
        {Array.from({ length: Math.ceil(height / 34) }, (_, index) => (
          <View key={`h${index}`} style={[styles.gridHorizontal, { top: index * 34 }]} />
        ))}
      </View>

      <View style={styles.topBar}>
        <View style={styles.brand}>
          <View style={styles.brandMark}><Text style={styles.brandMarkText}>B</Text></View>
          <View>
            <Text style={styles.brandName}>RASTREO CÚCUTA</Text>
            <Text style={styles.brandDetail}>TRANSPORTE PÚBLICO</Text>
          </View>
        </View>
        <View style={styles.serviceBadge}>
          <View style={styles.serviceDot} />
          <Text style={styles.serviceText}>INICIANDO</Text>
        </View>
      </View>

      <View style={styles.main}>
        <View style={styles.eyebrow}><Text style={styles.eyebrowText}>TU CIUDAD, EN MOVIMIENTO</Text></View>
        <Text style={styles.headline}>{'BUSCANDO\nTU PRÓXIMO BUS'}</Text>
        <Text style={styles.subtitle}>Preparando buses, rutas y paradas para tu recorrido.</Text>
        <Text style={styles.loadingLabel}>PREPARANDO TU RECORRIDO…</Text>

        <View style={styles.journey} onLayout={(event) => setTrackWidth(event.nativeEvent.layout.width)}>
          <Animated.View style={[styles.vehicle, { transform: [{ translateX: travel }] }]}>
            <View style={styles.speedLines}>
              <View style={styles.speedLineShort} />
              <View style={styles.speedLineLong} />
              <View style={styles.speedLineShort} />
            </View>
            <Animated.Image
              source={require('../../assets/images/loading-bus-body.png')}
              style={[styles.busBody, { transform: [{ translateY: bodyBounce }] }]}
            />
            <Animated.Image
              source={require('../../assets/images/loading-wheel.png')}
              style={[styles.rearWheel, { transform: [{ rotate: wheelRotation }] }]}
            />
            <Animated.Image
              source={require('../../assets/images/loading-wheel.png')}
              style={[styles.frontWheel, { transform: [{ rotate: wheelRotation }] }]}
            />
          </Animated.View>
          <View style={styles.track}>
            <Animated.View
              style={[styles.trackFill, { width: fillWidth }]}
            />
            <View style={styles.roadDashes} />
            <Text style={styles.startPoint}>A</Text>
            <Text style={styles.endPoint}>B</Text>
          </View>
          <View style={styles.routeLabels}>
            <Text style={styles.routeLabel}>A (Origen)</Text>
            <Text style={styles.routeLabel}>B (Destino)</Text>
          </View>
        </View>

        <View style={styles.statusCard}>
          <View style={styles.radar}>
            <View style={styles.radarOuter} />
            <View style={styles.radarInner} />
            <Animated.View style={[styles.radarSweep, { transform: [{ rotate: wheelRotation }] }]} />
            <View style={styles.radarCenter} />
          </View>
          <View style={styles.statusCopy}>
            <Text style={styles.statusLabel}>ESTADO DE CARGA</Text>
            <Text style={styles.statusText}>Preparando la aplicación</Text>
          </View>
        </View>
      </View>

      <Text style={styles.footer}>RASTREO CÚCUTA  •  INFORMACIÓN DE TRANSPORTE PÚBLICO</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: '#F6F4EC', paddingHorizontal: 24, paddingTop: 24, paddingBottom: 20 },
  grid: { position: 'absolute', top: 0, right: 0, bottom: 0, left: 0 },
  gridVertical: { position: 'absolute', top: 0, bottom: 0, width: 1, backgroundColor: '#E9E7DF' },
  gridHorizontal: { position: 'absolute', left: 0, right: 0, height: 1, backgroundColor: '#E9E7DF' },
  topBar: { flexDirection: 'row', alignItems: 'center', justifyContent: 'space-between', gap: 8 },
  brand: { flexDirection: 'row', alignItems: 'center', gap: 8, flexShrink: 1 },
  brandMark: { width: 38, height: 38, backgroundColor: YELLOW, borderColor: INK, borderWidth: 2, borderRadius: 8, alignItems: 'center', justifyContent: 'center' },
  brandMarkText: { color: INK, fontSize: 23, fontWeight: '900' },
  brandName: { color: INK, fontSize: 18, fontWeight: '900' },
  brandDetail: { color: INK, fontSize: 9, fontWeight: '700', letterSpacing: 1 },
  serviceBadge: { flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: '#16803C', borderWidth: 2, borderColor: INK, borderRadius: 30, paddingHorizontal: 9, height: 34 },
  serviceDot: { width: 8, height: 8, borderRadius: 4, backgroundColor: '#ACDFB5' },
  serviceText: { color: '#FFFFFF', fontSize: 10, fontWeight: '900' },
  main: { flex: 1, justifyContent: 'center', gap: 14 },
  eyebrow: { alignSelf: 'flex-start', backgroundColor: YELLOW, borderWidth: 2, borderColor: INK, paddingHorizontal: 8, paddingVertical: 5 },
  eyebrowText: { color: INK, fontSize: 11, fontWeight: '900', letterSpacing: 1 },
  headline: { color: INK, fontSize: 31, lineHeight: 36, fontWeight: '900', letterSpacing: -0.5 },
  subtitle: { color: '#44443F', fontSize: 15, lineHeight: 21 },
  loadingLabel: { color: INK, textAlign: 'center', fontSize: 16, fontWeight: '900', marginTop: 20 },
  journey: { height: 180, alignSelf: 'stretch' },
  vehicle: { width: BUS_WIDTH, height: BUS_HEIGHT, position: 'absolute', bottom: 58, zIndex: 3 },
  busBody: { width: BUS_WIDTH, height: BUS_HEIGHT, resizeMode: 'contain' },
  rearWheel: { position: 'absolute', left: 42, top: 82, width: WHEEL_SIZE, height: WHEEL_SIZE },
  frontWheel: { position: 'absolute', left: 166, top: 82, width: WHEEL_SIZE, height: WHEEL_SIZE },
  speedLines: { position: 'absolute', left: -12, bottom: 28, gap: 5, alignItems: 'flex-end' },
  speedLineShort: { width: 15, height: 2, backgroundColor: '#ABB0B1' },
  speedLineLong: { width: 26, height: 2, backgroundColor: '#ABB0B1' },
  track: { position: 'absolute', left: 0, right: 0, bottom: 34, height: 24, borderWidth: 2, borderColor: INK, borderRadius: 20, overflow: 'hidden', backgroundColor: '#F4F5F3' },
  trackFill: { position: 'absolute', top: 0, bottom: 0, left: 0, backgroundColor: YELLOW },
  roadDashes: { position: 'absolute', left: 30, right: 30, top: 10, borderBottomWidth: 2, borderStyle: 'dashed', borderBottomColor: INK },
  startPoint: { position: 'absolute', left: 5, top: 1, color: INK, fontWeight: '900', fontSize: 13 },
  endPoint: { position: 'absolute', right: 5, top: 1, color: INK, fontWeight: '900', fontSize: 13 },
  routeLabels: { position: 'absolute', left: 0, right: 0, bottom: 0, flexDirection: 'row', justifyContent: 'space-between' },
  routeLabel: { color: '#66655F', fontSize: 12 },
  statusCard: { minHeight: 86, flexDirection: 'row', alignItems: 'center', gap: 14, borderWidth: 2, borderColor: INK, borderRadius: 8, backgroundColor: '#FFFFFF', padding: 14, marginTop: 4 },
  radar: { width: 52, height: 52, borderRadius: 26, borderWidth: 2, borderColor: INK, backgroundColor: '#2859D9', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' },
  radarOuter: { position: 'absolute', width: 42, height: 42, borderRadius: 21, borderWidth: 2, borderColor: '#FFFFFF66' },
  radarInner: { position: 'absolute', width: 28, height: 28, borderRadius: 14, borderWidth: 2, borderColor: '#FFFFFF66' },
  radarSweep: { position: 'absolute', width: 2, height: 22, backgroundColor: '#FFFFFF', top: 3, left: 23 },
  radarCenter: { width: 7, height: 7, borderRadius: 4, backgroundColor: '#FFFFFF' },
  statusCopy: { flexShrink: 1 },
  statusLabel: { color: '#555550', fontSize: 11, fontWeight: '800', letterSpacing: 1 },
  statusText: { color: INK, fontSize: 15, fontWeight: '800', marginTop: 3 },
  footer: { color: '#77766F', fontSize: 9, fontWeight: '800', letterSpacing: 0.5, textAlign: 'center', borderTopWidth: 1, borderTopColor: '#CBC8BD', paddingTop: 14 },
});
