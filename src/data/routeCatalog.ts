import { PILOT_ROUTE_ID, USE_MOCK } from '@/constants/config';
import type { Ruta } from '@/types/models';

export type RouteCandidate = {
  id: string;
  nombre: string;
  letrero?: string[];
};

// These names are transcribed from the supplied signs. They are not street traces.
export const SIGN_CANDIDATES: RouteCandidate[] = [
  {
    id: 'vc54-terminal-parada',
    nombre: 'VC-54 · Terminal / La Parada',
    letrero: ['Av. 4A', 'Calle 7A', 'Parque Colón', 'Av. 2A', 'San Rafael', 'La Floresta', 'Rosario', 'La Parada'],
  },
  {
    id: 'vc54-rosario-colon',
    nombre: 'VC-54 · Rosario / Parque Colón',
    letrero: ['Rosario', 'Navarro', 'Wolf', 'La Floresta', 'Pinar del Río', 'San Rafael', 'Av. 3A', 'Parque Colón'],
  },
  {
    id: 'letrero-ventura-niza',
    nombre: 'Letrero · Ventura Plaza / Niza',
    letrero: ['Calle 11A', 'Av. 8A', 'Calle 13', 'Av. 6A', 'Calle 15', 'Av. 1A', 'Clínica San José', 'Ventura Plaza', 'Palacio de Justicia', 'Uni Pamplona', 'CASD Niza', 'Calle 24', 'Edif. Lisboa'],
  },
];

export function hasUsableTrace(ruta: Ruta | undefined | null): boolean {
  if (!ruta || !Array.isArray(ruta.polyline) || ruta.polyline.length < 2) return false;
  if (!USE_MOCK && ruta.verificada !== true) return false;
  return ruta.polyline.every(({ latitude, longitude }) =>
    Number.isFinite(latitude) && Number.isFinite(longitude) &&
    Math.abs(latitude) <= 90 && Math.abs(longitude) <= 180,
  );
}

export function routeOptions(rutas: Ruta[]): RouteCandidate[] {
  const byId = new Map<string, RouteCandidate>();
  if (USE_MOCK) {
    byId.set(PILOT_ROUTE_ID, { id: PILOT_ROUTE_ID, nombre: 'Recorrido de prueba' });
  }
  for (const sign of SIGN_CANDIDATES) byId.set(sign.id, sign);
  for (const ruta of rutas) {
    const sign = byId.get(ruta.id);
    byId.set(ruta.id, { ...sign, id: ruta.id, nombre: ruta.nombre });
  }
  return [...byId.values()];
}
