import type { MainTowerRoadmaps, RoadmapStep, SubjectRoadmap } from "@/types/tower";

const RAW_SUBJECTS = [
  {
    subject_key: "dsa",
    display_name: "DSA",
    description: "Data Structures & Algorithms — core coding interview track",
    color: "#534AB7",
    steps: [
      { step_key: "dsa_arrays", title: "Arrays, Linked Lists & Complexity", estimated_hours: 10, topic_tag: "Arrays" },
      { step_key: "dsa_stacks", title: "Stacks, Queues & Hash Maps", estimated_hours: 8, topic_tag: "Stacks" },
      { step_key: "dsa_recursion", title: "Recursion & Backtracking", estimated_hours: 12, topic_tag: "Recursion" },
      { step_key: "dsa_trees", title: "Trees & BST Operations", estimated_hours: 14, topic_tag: "Trees" },
      { step_key: "dsa_graphs", title: "Graphs — BFS, DFS, Shortest Path", estimated_hours: 16, topic_tag: "Graphs" },
      { step_key: "dsa_dp", title: "Dynamic Programming Patterns", estimated_hours: 18, topic_tag: "DP" },
    ],
  },
  {
    subject_key: "os",
    display_name: "OS",
    description: "Operating Systems — processes, memory, scheduling",
    color: "#8b5cf6",
    steps: [
      { step_key: "os_process", title: "Processes & Threads", estimated_hours: 8, topic_tag: "Processes" },
      { step_key: "os_scheduling", title: "CPU Scheduling Algorithms", estimated_hours: 10, topic_tag: "Scheduling" },
      { step_key: "os_memory", title: "Memory Management & Paging", estimated_hours: 12, topic_tag: "Memory" },
      { step_key: "os_sync", title: "Synchronization & Deadlocks", estimated_hours: 10, topic_tag: "Deadlocks" },
      { step_key: "os_files", title: "File Systems & I/O", estimated_hours: 8, topic_tag: "I/O" },
    ],
  },
  {
    subject_key: "cn",
    display_name: "CN",
    description: "Computer Networks — protocols, routing, security basics",
    color: "#06b6d4",
    steps: [
      { step_key: "cn_layers", title: "OSI & TCP/IP Stack", estimated_hours: 6, topic_tag: "OSI" },
      { step_key: "cn_ip", title: "IP Addressing & Subnetting", estimated_hours: 8, topic_tag: "IP" },
      { step_key: "cn_transport", title: "TCP vs UDP & Reliability", estimated_hours: 8, topic_tag: "Transport" },
      { step_key: "cn_routing", title: "Routing & Switching Basics", estimated_hours: 10, topic_tag: "Routing" },
      { step_key: "cn_app", title: "HTTP, DNS & Application Protocols", estimated_hours: 8, topic_tag: "HTTP" },
    ],
  },
  {
    subject_key: "dbms",
    display_name: "DBMS",
    description: "Database concepts — design, normalization, transactions",
    color: "#EF9F27",
    steps: [
      { step_key: "dbms_er", title: "ER Diagrams & Relational Model", estimated_hours: 8, topic_tag: "ER" },
      { step_key: "dbms_keys", title: "Keys, Constraints & Relationships", estimated_hours: 6, topic_tag: "Keys" },
      { step_key: "dbms_norm", title: "Normalization (1NF–BCNF)", estimated_hours: 10, topic_tag: "Normalization" },
      { step_key: "dbms_txn", title: "ACID, Transactions & Concurrency", estimated_hours: 10, topic_tag: "Transactions" },
      { step_key: "dbms_index", title: "Indexing & Query Optimization", estimated_hours: 8, topic_tag: "Indexing" },
    ],
  },
  {
    subject_key: "sql",
    display_name: "SQL",
    description: "Practical SQL — queries, joins, analytics",
    color: "#1D9E75",
    steps: [
      { step_key: "sql_select", title: "SELECT, WHERE, ORDER BY", estimated_hours: 6, topic_tag: "SELECT" },
      { step_key: "sql_joins", title: "INNER/LEFT JOINs & Relationships", estimated_hours: 8, topic_tag: "JOINs" },
      { step_key: "sql_agg", title: "GROUP BY, HAVING & Aggregates", estimated_hours: 8, topic_tag: "Aggregates" },
      { step_key: "sql_sub", title: "Subqueries & CTEs", estimated_hours: 10, topic_tag: "CTEs" },
      { step_key: "sql_window", title: "Window Functions & Analytics", estimated_hours: 10, topic_tag: "Windows" },
    ],
  },
  {
    subject_key: "aptitude",
    display_name: "Aptitude",
    description: "Quantitative & logical reasoning for placements",
    color: "#ec4899",
    steps: [
      { step_key: "apt_numbers", title: "Number Systems & Divisibility", estimated_hours: 6, topic_tag: "Numbers" },
      { step_key: "apt_percent", title: "Percentages, Profit & Loss", estimated_hours: 8, topic_tag: "Percentages" },
      { step_key: "apt_tsd", title: "Time, Speed & Distance", estimated_hours: 8, topic_tag: "TSD" },
      { step_key: "apt_logic", title: "Logical Reasoning & Puzzles", estimated_hours: 10, topic_tag: "Logic" },
      { step_key: "apt_di", title: "Data Interpretation & Charts", estimated_hours: 10, topic_tag: "DI" },
    ],
  },
] as const;

/** Demo progress pattern per subject (completed steps before first active). */
const DEMO_PROGRESS: Record<string, number> = {
  aptitude: 3,
  sql: 2,
  dsa: 2,
  os: 1,
  cn: 0,
  dbms: 0,
};

function buildSteps(
  steps: (typeof RAW_SUBJECTS)[number]["steps"],
  completedBeforeActive: number,
): RoadmapStep[] {
  return steps.map((step, i) => {
    let status: RoadmapStep["status"];
    let mastery: number;
    if (i < completedBeforeActive) {
      status = "completed";
      mastery = 0.92;
    } else if (i === completedBeforeActive) {
      status = "in_progress";
      mastery = 0.62;
    } else if (i === completedBeforeActive + 1) {
      status = "available";
      mastery = 0.35;
    } else {
      status = "locked";
      mastery = 0.15;
    }
    return { ...step, status, mastery };
  });
}

function buildSubject(subject: (typeof RAW_SUBJECTS)[number]): SubjectRoadmap {
  const completedBefore = DEMO_PROGRESS[subject.subject_key] ?? 0;
  const steps = buildSteps(subject.steps, completedBefore);
  const completedCount = steps.filter((s) => s.status === "completed").length;
  const recommended = steps.find((s) => s.status === "in_progress" || s.status === "available");

  return {
    subject_key: subject.subject_key,
    display_name: subject.display_name,
    description: subject.description,
    color: subject.color,
    progress_percent: Math.round((completedCount / steps.length) * 100),
    steps,
    recommended_next: recommended?.title ?? steps[0]?.title ?? null,
  };
}

export function getMainTowerRoadmaps(courseCode: string): MainTowerRoadmaps {
  return {
    course_code: courseCode,
    hub_scene: "main_tower",
    subjects: RAW_SUBJECTS.map(buildSubject),
  };
}
