import { create } from 'zustand';

import { PILOT_ROUTE_ID } from '@/constants/config';

type RouteState = {
  selectedId: string;
  select: (id: string) => void;
};

export const useRouteStore = create<RouteState>((set) => ({
  selectedId: PILOT_ROUTE_ID,
  select: (selectedId) => set({ selectedId }),
}));
