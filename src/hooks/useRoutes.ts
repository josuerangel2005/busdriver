import { useEffect, useState } from 'react';

import { getRepository } from '@/services/repository';
import type { Ruta } from '@/types/models';

export function useRoutes(): Ruta[] {
  const [routes, setRoutes] = useState<Ruta[]>([]);
  useEffect(() => getRepository().subscribeRoutes(setRoutes), []);
  return routes;
}
