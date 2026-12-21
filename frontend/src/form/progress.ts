import { STEPS } from './steps';

// The step a researcher last opened, per case. Kept in this browser (single local user
// for the demo); the case data itself is saved on the server at every step.
const key = (caseId: string) => `case-step:${caseId}`;

export function lastStep(caseId: string): number {
  const n = Number(localStorage.getItem(key(caseId)));
  return Number.isInteger(n) && n >= 1 && n <= STEPS.length ? n : 1;
}

export function rememberStep(caseId: string, step: number): void {
  localStorage.setItem(key(caseId), String(step));
}

export function forgetSteps(caseId: string): void {
  localStorage.removeItem(key(caseId));
}
