/** Stage ⑦: Station Points from the IPPT tables (generated from src/ippt/points_tables). */
import pushUp from "./data/push_up.json";
import sitUp from "./data/sit_up.json";
import type { Station } from "./config";

interface Table {
  groups: { max_age: number; points_by_reps: Record<string, number> }[];
}
const TABLES: Record<Station, Table> = { push_up: pushUp as Table, sit_up: sitUp as Table };

export function ageGroup(age: number): number {
  if (age < 18) throw new Error(`IPPT starts at age 18, got ${age}`);
  const groups = TABLES.push_up.groups;
  const i = groups.findIndex((g) => age <= g.max_age);
  return i === -1 ? groups.length - 1 : i;
}

export function stationPoints(station: Station, age: number, validReps: number) {
  const byReps = new Map(
    Object.entries(TABLES[station].groups[ageGroup(age)].points_by_reps).map(([r, p]) => [Number(r), p]),
  );
  const keys = [...byReps.keys()].sort((a, b) => a - b);
  const points = validReps > 0 ? (byReps.get(Math.min(validReps, keys[keys.length - 1])) ?? 0) : 0;
  const next = keys.find((r) => r > validReps && byReps.get(r)! > points);
  return { points, repsToNext: next === undefined ? null : next - validReps };
}
