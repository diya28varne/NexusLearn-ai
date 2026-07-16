import type { BuildingConfig } from "@/types";

export const BUILDINGS: BuildingConfig[] = [
  {
    id: "main_tower",
    name: "Main Tower",
    color: "#534AB7",
    route: "/classroom/main",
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
