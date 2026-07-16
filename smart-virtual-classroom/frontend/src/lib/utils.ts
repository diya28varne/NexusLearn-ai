import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(d: Date): string {
  return d.toISOString().slice(0, 10);
}

export function uid(): string {
  return crypto.randomUUID();
}
