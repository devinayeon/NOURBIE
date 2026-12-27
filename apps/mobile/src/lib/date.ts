/** Nama bulan bahasa Indonesia, indeks 0 = Januari. */
export const monthNames = [
  'Januari',
  'Februari',
  'Maret',
  'April',
  'Mei',
  'Juni',
  'Juli',
  'Agustus',
  'September',
  'Oktober',
  'November',
  'Desember',
] as const;

/** Singkatan bulan untuk kotak tanggal ringkas, misalnya "23 Nov 2026". */
export const shortMonthNames = [
  'Jan',
  'Feb',
  'Mar',
  'Apr',
  'Mei',
  'Jun',
  'Jul',
  'Agu',
  'Sep',
  'Okt',
  'Nov',
  'Des',
] as const;

/** Singkatan hari, indeks 0 = Minggu (sama dengan `Date.getDay()`). */
export const shortDayNames = ['Min', 'Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab'] as const;

/** Tanggal kalender tanpa jam. `month` mulai dari 0. */
export type CalendarDate = { day: number; month: number; year: number };

function daysInMonth(year: number, month: number) {
  return new Date(year, month + 1, 0).getDate();
}

/** Benar bila tanggal ada di kalender (misalnya bukan 30 Februari). */
export function isValidCalendarDate({ day, month, year }: CalendarDate) {
  return (
    Number.isInteger(day) &&
    Number.isInteger(month) &&
    Number.isInteger(year) &&
    year >= 1900 &&
    month >= 0 &&
    month <= 11 &&
    day >= 1 &&
    day <= daysInMonth(year, month)
  );
}

export function toCalendarDate(date: Date): CalendarDate {
  return { day: date.getDate(), month: date.getMonth(), year: date.getFullYear() };
}

/** Tanggal `days` hari sesudah `date` (boleh negatif). */
export function addDays({ day, month, year }: CalendarDate, days: number): CalendarDate {
  return toCalendarDate(new Date(year, month, day + days));
}

/** Singkatan hari untuk tanggal itu, misalnya "Rab". */
export function shortDayName({ day, month, year }: CalendarDate) {
  return shortDayNames[new Date(year, month, day).getDay()];
}

/** "23 Nov 2026". */
export function formatShortDate({ day, month, year }: CalendarDate) {
  return `${day} ${shortMonthNames[month]} ${year}`;
}

/** Banyak bulan penuh dari `from` sampai `to`. */
export function monthsBetween(from: CalendarDate, to: CalendarDate) {
  let months = (to.year - from.year) * 12 + (to.month - from.month);
  if (to.day < from.day) months -= 1;
  return months;
}

/** Isian tanggal yang sedang diketik (lihat `BirthDateField`): tanggal dan tahun masih teks. */
export type DateFieldValue = { day: string; month: number; year: string };

export function fieldToDate(value: DateFieldValue): CalendarDate {
  return { day: Number(value.day), month: value.month, year: Number(value.year) };
}

export function dateToField({ day, month, year }: CalendarDate): DateFieldValue {
  return { day: String(day), month, year: String(year) };
}

/** Benar bila tanggal dan tahun sudah terisi dan tanggalnya ada di kalender. */
export function isCompleteFieldDate(value: DateFieldValue) {
  return value.day !== '' && value.year.length === 4 && isValidCalendarDate(fieldToDate(value));
}

/** "2026-12-23", untuk parameter rute. */
export function toIsoDate({ day, month, year }: CalendarDate) {
  return `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
}

/** Kebalikan `toIsoDate`; null bila teksnya bukan tanggal yang ada. */
export function parseIsoDate(text: string | undefined): CalendarDate | null {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text ?? '');
  if (!match) return null;
  const date = { year: Number(match[1]), month: Number(match[2]) - 1, day: Number(match[3]) };
  return isValidCalendarDate(date) ? date : null;
}

/** Negatif bila a sebelum b. */
export function compareDates(a: CalendarDate, b: CalendarDate) {
  return a.year - b.year || a.month - b.month || a.day - b.day;
}

/**
 * Umur dalam bulan dan hari, misalnya "10 bulan 2 hari".
 * Bulan dihitung penuh; sisa hari dihitung dari tanggal lahir di bulan terakhir.
 */
export function formatAge(birth: CalendarDate, today: CalendarDate) {
  let months = (today.year - birth.year) * 12 + (today.month - birth.month);
  if (today.day < birth.day) months -= 1;

  const anchorYear = birth.year + Math.floor((birth.month + months) / 12);
  const anchorMonth = (birth.month + months) % 12;
  const anchorDay = Math.min(birth.day, daysInMonth(anchorYear, anchorMonth));
  const anchor = Date.UTC(anchorYear, anchorMonth, anchorDay);
  const days = Math.round((Date.UTC(today.year, today.month, today.day) - anchor) / 86_400_000);

  if (months <= 0) return `${days} hari`;
  if (days === 0) return `${months} bulan`;
  return `${months} bulan ${days} hari`;
}
