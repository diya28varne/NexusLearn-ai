import type { LucideIcon } from "lucide-react";
import { BookOpen, Building2, FlaskConical, GraduationCap } from "lucide-react";
import type { BuildingConfig } from "@/types";

export const COURSES = ["CS301", "PH201", "NT401"] as const;

export type CourseCode = (typeof COURSES)[number];

export const MAIN_TABS = [
  { to: "/dashboard", label: "Virtual Campus", icon: "Map" as const },
  { to: "/tutor", label: "AI Tutor", icon: "Bot" as const },
  { to: "/labs", label: "Interactive Labs", icon: "Beaker" as const },
  { to: "/analytics", label: "Analytics", icon: "BarChart3" as const },
] as const;

export interface CampusLocation {
  id: string;
  name: string;
  icon: string;
  lucideIcon: LucideIcon;
  bgClass: string;
  borderClass: string;
  route: string;
  subtitle: string;
}

export const CAMPUS_LOCATIONS: CampusLocation[] = [
  {
    id: "main_tower",
    name: "Main Tower",
    icon: "🏛️",
    lucideIcon: Building2,
    bgClass: "bg-[#12122a]",
    borderClass: "border-[#2a2850]",
    route: "/tower",
    subtitle: "6 skill tracks · quest map",
  },
  {
    id: "lecture_hall",
    name: "Lecture Hall",
    icon: "🎓",
    lucideIcon: GraduationCap,
    bgClass: "bg-[#0c1f18]",
    borderClass: "border-[#1a3d30]",
    route: "/classroom/main",
    subtitle: "Live sessions • 42 seats",
  },
  {
    id: "tech_lab",
    name: "Tech Lab",
    icon: "🔬",
    lucideIcon: FlaskConical,
    bgClass: "bg-[#141028]",
    borderClass: "border-purple/60",
    route: "/labs",
    subtitle: "VR Lab • Booking open",
  },
  {
    id: "library",
    name: "Library",
    icon: "📚",
    lucideIcon: BookOpen,
    bgClass: "bg-[#1f140e]",
    borderClass: "border-[#3d2818]",
    route: "/notes",
    subtitle: "Knowledge base • Open 24/7",
  },
];

export const CAMPUS_METRICS = {
  studentsOnline: 247,
  studentsDelta: 12,
  activeSessions: 18,
  labsRunning: 3,
  aiQueries: "1.2k",
  aiResponseAvg: "4.8s",
  headerOnline: 24,
};

export const BUILDINGS: BuildingConfig[] = [
  {
    id: "main_tower",
    name: "Main Tower",
    color: "#534AB7",
    route: "/tower",
    position: [-8, 0, -4],
  },
  {
    id: "lecture_hall",
    name: "Lecture Hall",
    color: "#1D9E75",
    route: "/tutor",
    position: [8, 0, -4],
  },
  {
    id: "tech_lab",
    name: "Tech Lab",
    color: "#EF9F27",
    route: "/labs",
    position: [-8, 0, 6],
  },
  {
    id: "library",
    name: "Library",
    color: "#D85A30",
    route: "/notes",
    position: [8, 0, 6],
  },
];

export const SUBJECTS = [
  "Data Structures",
  "Algorithms",
  "Computer Networks",
  "Operating Systems",
  "DBMS",
  "OOP",
];

export const LAB_TYPES = [
  { id: "sorting", name: "Sorting Visualizer", description: "Animate bubble, merge, and quick sort", icon: "📊" },
  { id: "tree", name: "Binary Tree Lab", description: "Insert, delete, and traverse BST nodes", icon: "🌳" },
  { id: "network", name: "Network Simulator", description: "Route packets across a topology", icon: "🌐" },
  { id: "logic", name: "Logic Gate Builder", description: "Build circuits with AND, OR, NOT, XOR", icon: "⚡" },
];

export const SUGGESTED_QUESTIONS = [
  "Explain recursion",
  "What is Big O?",
  "Show me a binary tree",
  "Quiz me",
];
