import type { TowerFloor } from "@/types/tower";

export const TOWER_FLOORS: TowerFloor[] = [
  {
    id: "foundation",
    level: 1,
    name: "Foundation Hall",
    tagline: "Build your base — logic, queries & reasoning",
    icon: "🌱",
    accent: "#1D9E75",
    subjects: ["aptitude", "sql"],
    rooms: [
      { name: "Logic Gym", status: "Open", online: 34 },
      { name: "Query Lab", status: "Open", online: 28 },
      { name: "Reasoning Arena", status: "2 seats left", online: 27 },
    ],
    totalOnline: 89,
  },
  {
    id: "core",
    level: 2,
    name: "Engineering Core",
    tagline: "Master CS fundamentals — code, systems & data",
    icon: "⚙️",
    accent: "#534AB7",
    subjects: ["dsa", "os", "cn", "dbms"],
    rooms: [
      { name: "Code Arena", status: "Active", online: 42 },
      { name: "Kernel Lab", status: "Open", online: 31 },
      { name: "Network Hub", status: "Open", online: 26 },
      { name: "Data Vault", status: "Booking open", online: 25 },
    ],
    totalOnline: 124,
  },
  {
    id: "summit",
    level: 3,
    name: "Summit Arena",
    tagline: "Placement prep — boss fights & mock interviews",
    icon: "👑",
    accent: "#EF9F27",
    subjects: ["dsa", "os", "cn", "dbms", "sql", "aptitude"],
    rooms: [
      { name: "Mock Interview Portal", status: "Live now", online: 12 },
      { name: "Boss Fight Chamber", status: "Queue: 3", online: 11 },
      { name: "Revision Lounge", status: "Open", online: 11 },
    ],
    totalOnline: 34,
  },
];
