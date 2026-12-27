import type { IconName } from '@/components/ui/Icon';

/** Tiga langkah S-06 (Figma 107:2643; naskah layar di plan-dev/05-user-flow.md). */
export const emergencySteps: readonly { icon: IconName; text: string }[] = [
  { icon: 'pinOnEmergency', text: 'Ke IGD atau Puskesmas terdekat.' },
  { icon: 'bowlOnEmergency', text: 'Jangan menunggu menu.' },
  { icon: 'dropOnEmergency', text: 'Tetap beri ASI bila anak bisa menyusu.' },
];
