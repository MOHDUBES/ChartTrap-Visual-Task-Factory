const FIXED_LOCALE = "en-US";
const FIXED_TIMEZONE = "UTC";

export function resolveSampleImageSrc(path: string): string {
  const filename = path.split("/").pop() || path;
  return `/samples/${filename}`;
}

const integerFormatter = new Intl.NumberFormat(FIXED_LOCALE, {
  maximumFractionDigits: 0,
});

export function formatInteger(value: number): string {
  if (!Number.isFinite(value)) return "0";
  return integerFormatter.format(Math.round(value));
}

export function formatNumber(value: number, options: Intl.NumberFormatOptions = {}): string {
  if (!Number.isFinite(value)) return "0";
  return new Intl.NumberFormat(FIXED_LOCALE, options).format(value);
}

export function formatFixed(value: number, decimals = 1): string {
  if (!Number.isFinite(value)) return (0).toFixed(decimals);
  return new Intl.NumberFormat(FIXED_LOCALE, {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
    useGrouping: false,
  }).format(value);
}

export function formatPercent(ratio: number, decimals = 1): string {
  if (!Number.isFinite(ratio)) return `0.${"0".repeat(decimals)}%`;
  return `${formatFixed(ratio * 100, decimals)}%`;
}

export function formatCurrencyUSD(value: number, decimals = 4): string {
  if (!Number.isFinite(value)) return "$0.0000";
  return new Intl.NumberFormat(FIXED_LOCALE, {
    style: "currency",
    currency: "USD",
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(value);
}

export function formatDateUTC(
  input: Date | string | number,
  options: Intl.DateTimeFormatOptions = {
    year: "numeric",
    month: "short",
    day: "2-digit",
  }
): string {
  const date = input instanceof Date ? input : new Date(input);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat(FIXED_LOCALE, {
    timeZone: FIXED_TIMEZONE,
    ...options,
  }).format(date);
}

export function formatTimeUTC(
  input: Date | string | number,
  options: Intl.DateTimeFormatOptions = {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  }
): string {
  const date = input instanceof Date ? input : new Date(input);
  if (Number.isNaN(date.getTime())) return "";
  return new Intl.DateTimeFormat(FIXED_LOCALE, {
    timeZone: FIXED_TIMEZONE,
    ...options,
  }).format(date);
}
