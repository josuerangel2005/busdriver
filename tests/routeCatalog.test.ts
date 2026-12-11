import { describe, expect, it } from 'vitest';

import { hasUsableTrace, routeOptions, SIGN_CANDIDATES } from '../src/data/routeCatalog';
import type { Ruta } from '../src/types/models';

const trace: Ruta = {
  id: SIGN_CANDIDATES[0].id,
  nombre: 'VC-54 validada',
  verificada: true,
  polyline: [
    { latitude: 7.9, longitude: -72.5 },
    { latitude: 7.91, longitude: -72.51 },
  ],
};

describe('route catalog', () => {
  it('keeps a sign pending until its GPS trace contains valid points', () => {
    expect(hasUsableTrace({ ...trace, polyline: [] })).toBe(false);
    expect(hasUsableTrace({ ...trace, polyline: [trace.polyline[0]] })).toBe(false);
    expect(hasUsableTrace({ ...trace, polyline: [{ latitude: 91, longitude: -72.5 }, trace.polyline[1]] })).toBe(false);
    expect(hasUsableTrace(trace)).toBe(true);
  });

  it('merges database routes with the sign references', () => {
    const options = routeOptions([trace]);
    expect(options.find((option) => option.id === trace.id)?.nombre).toBe(trace.nombre);
    expect(options.find((option) => option.id === trace.id)?.letrero).toEqual(SIGN_CANDIDATES[0].letrero);
  });
});
