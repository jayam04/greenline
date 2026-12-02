export type CashflowPreset =
  | "lastWeek"
  | "lastMonth"
  | "last30Days"
  | "last6Months"
  | "last5MonthsAndCurrent";

export interface CashflowDateRange {
  start: string;
  end: string;
}

function formatLocalDate(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function subtractMonthsClamped(date: Date, amount: number): Date {
  const targetMonth = new Date(date.getFullYear(), date.getMonth() - amount, 1);
  const lastDayOfTargetMonth = new Date(
    targetMonth.getFullYear(),
    targetMonth.getMonth() + 1,
    0,
  ).getDate();
  return new Date(
    targetMonth.getFullYear(),
    targetMonth.getMonth(),
    Math.min(date.getDate(), lastDayOfTargetMonth),
  );
}

export function getCashflowPresetRange(
  preset: CashflowPreset,
  today = new Date(),
): CashflowDateRange {
  const end = new Date(today.getFullYear(), today.getMonth(), today.getDate());
  let start: Date;
  let rangeEnd = end;

  switch (preset) {
    case "lastWeek": {
      const currentWeekMondayOffset = (today.getDay() + 6) % 7;
      start = new Date(today.getFullYear(), today.getMonth(), today.getDate() - currentWeekMondayOffset - 7);
      rangeEnd = new Date(start.getFullYear(), start.getMonth(), start.getDate() + 6);
      break;
    }
    case "lastMonth":
      start = new Date(today.getFullYear(), today.getMonth() - 1, 1);
      rangeEnd = new Date(today.getFullYear(), today.getMonth(), 0);
      break;
    case "last30Days":
      start = new Date(today.getFullYear(), today.getMonth(), today.getDate() - 29);
      break;
    case "last6Months":
      start = subtractMonthsClamped(today, 6);
      break;
    case "last5MonthsAndCurrent":
      start = new Date(today.getFullYear(), today.getMonth() - 5, 1);
      break;
  }

  return { start: formatLocalDate(start), end: formatLocalDate(rangeEnd) };
}

export function isValidCashflowDateRange(start: string, end: string): boolean {
  return Boolean(start && end && start <= end);
}
