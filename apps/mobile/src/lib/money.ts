/**
 * "Rp18.000": titik ribuan, tanpa spasi (naskah layar di plan-dev).
 * Ditulis manual, tidak memakai `toLocaleString`, supaya hasilnya sama di semua mesin JavaScript.
 */
export function formatRupiah(value: number) {
  const digits = String(Math.round(Math.abs(value)));
  const grouped = digits.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
  return `${value < 0 ? '-' : ''}Rp${grouped}`;
}
