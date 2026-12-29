import type { SummaryReceiptProps } from '@/components/blocks/SummaryReceipt';

/**
 * Ringkasan petugas S-21, DATA DUMMY sesuai Figma 107:2745.
 * Jawaban S-02 belum disimpan di mana pun (penyimpanan data belum dibangun), jadi layar ini
 * belum mencerminkan jawaban yang baru diisi. Pertanyaan sesudah tanda pertama tertulis
 * "Belum ditanya" (plan-dev/05-user-flow.md, "Pertanyaan S-02").
 */
export const dummySummary: SummaryReceiptProps = {
  tier: 'red',
  tierLabel: 'Tingkat merah',
  headline: 'Kejang',
  answeredAt: 'Rabu 23 Des 2026, 09.10',
  child: { name: 'Naya, perempuan', age: '10 bulan' },
  measurements: [{ label: 'Berat 23 Des', value: '7,68 kg' }],
  answers: [
    { question: 'Bisa minum atau menyusu', answer: 'Bisa', tone: 'safe' },
    { question: 'Semua dimuntahkan', answer: 'Tidak', tone: 'safe' },
    { question: 'Kejang', answer: 'Ya', tone: 'sign' },
    { question: 'Sangat lemas', answer: 'Belum ditanya', tone: 'notAsked' },
    { question: 'Sesak napas', answer: 'Belum ditanya', tone: 'notAsked' },
    { question: 'Kaki bengkak', answer: 'Belum ditanya', tone: 'notAsked' },
  ],
};
