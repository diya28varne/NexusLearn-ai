import { useCallback, useState } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

interface TreeNode {
  value: number;
  left: TreeNode | null;
  right: TreeNode | null;
  id: string;
}

function insertNode(root: TreeNode | null, value: number): TreeNode {
  if (!root) return { value, left: null, right: null, id: crypto.randomUUID() };
  if (value < root.value) return { ...root, left: insertNode(root.left, value) };
  if (value > root.value) return { ...root, right: insertNode(root.right, value) };
  return root;
}

function deleteNode(root: TreeNode | null, value: number): TreeNode | null {
  if (!root) return null;
  if (value < root.value) return { ...root, left: deleteNode(root.left, value) };
  if (value > root.value) return { ...root, right: deleteNode(root.right, value) };
  if (!root.left) return root.right;
  if (!root.right) return root.left;
  let succ = root.right;
  while (succ.left) succ = succ.left;
  return { ...root, value: succ.value, right: deleteNode(root.right, succ.value) };
}

function traverse(root: TreeNode | null, order: "in" | "pre" | "post"): number[] {
  if (!root) return [];
  if (order === "pre") return [root.value, ...traverse(root.left, order), ...traverse(root.right, order)];
  if (order === "post") return [...traverse(root.left, order), ...traverse(root.right, order), root.value];
  return [...traverse(root.left, order), root.value, ...traverse(root.right, order)];
}

interface LayoutNode {
  node: TreeNode;
  x: number;
  y: number;
}

function layoutTree(root: TreeNode | null, depth = 0, x = 0, spacing = 80): { nodes: LayoutNode[]; width: number } {
  if (!root) return { nodes: [], width: 0 };
  const leftLayout = layoutTree(root.left, depth + 1, x, spacing / 1.5);
  const rightLayout = layoutTree(root.right, depth + 1, x + leftLayout.width + spacing, spacing / 1.5);
  const nodeX = leftLayout.width > 0 ? leftLayout.nodes[leftLayout.nodes.length - 1]?.x ?? x : x;
  const cx = rightLayout.width > 0
    ? (nodeX + (rightLayout.nodes[0]?.x ?? x + spacing)) / 2
    : nodeX + spacing / 2;
  const nodes: LayoutNode[] = [
    { node: root, x: cx, y: depth * 70 + 40 },
    ...leftLayout.nodes,
    ...rightLayout.nodes,
  ];
  return { nodes, width: leftLayout.width + spacing + rightLayout.width };
}

interface TreeLabProps {
  onAskAI?: () => void;
}

export function TreeLab({ onAskAI }: TreeLabProps) {
  const [root, setRoot] = useState<TreeNode | null>(null);
  const [inputVal, setInputVal] = useState("");
  const [highlight, setHighlight] = useState<number[]>([]);
  const [highlightIdx, setHighlightIdx] = useState(0);

  const { nodes } = layoutTree(root);
  const svgWidth = Math.max(400, ...nodes.map((n) => n.x + 60));
  const svgHeight = Math.max(300, ...nodes.map((n) => n.y + 60));

  const handleInsert = () => {
    const v = parseInt(inputVal, 10);
    if (isNaN(v)) return;
    setRoot((r) => insertNode(r, v));
    setInputVal("");
  };

  const handleDelete = () => {
    const v = parseInt(inputVal, 10);
    if (isNaN(v)) return;
    setRoot((r) => deleteNode(r, v));
    setInputVal("");
  };

  const runTraversal = useCallback((order: "in" | "pre" | "post") => {
    const path = traverse(root, order);
    setHighlight(path);
    setHighlightIdx(0);
    let i = 0;
    const interval = window.setInterval(() => {
      i++;
      setHighlightIdx(i);
      if (i >= path.length) clearInterval(interval);
    }, 300);
  }, [root]);

  const highlightedValue = highlight[highlightIdx];

  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center gap-2">
        <Input
          type="number"
          placeholder="Value"
          value={inputVal}
          onChange={(e) => setInputVal(e.target.value)}
          className="w-24"
        />
        <Button size="sm" onClick={handleInsert}>Insert</Button>
        <Button size="sm" variant="secondary" onClick={handleDelete}>Delete</Button>
        <Button size="sm" variant="ghost" onClick={() => runTraversal("in")} disabled={!root}>Inorder</Button>
        <Button size="sm" variant="ghost" onClick={() => runTraversal("pre")} disabled={!root}>Preorder</Button>
        <Button size="sm" variant="ghost" onClick={() => runTraversal("post")} disabled={!root}>Postorder</Button>
        {onAskAI && <Button size="sm" variant="outline" onClick={onAskAI}>Ask AI</Button>}
      </div>

      <div className="overflow-auto rounded-xl border border-border bg-bg-deep p-4">
        <svg width={svgWidth} height={svgHeight}>
          {nodes.map(({ node, x, y }) => {
            const leftChild = nodes.find((n) => n.node === node.left);
            const rightChild = nodes.find((n) => n.node === node.right);
            return (
              <g key={node.id}>
                {leftChild && (
                  <line x1={x} y1={y} x2={leftChild.x} y2={leftChild.y} stroke="#2a2850" strokeWidth={2} />
                )}
                {rightChild && (
                  <line x1={x} y1={y} x2={rightChild.x} y2={rightChild.y} stroke="#2a2850" strokeWidth={2} />
                )}
              </g>
            );
          })}
          {nodes.map(({ node, x, y }) => (
            <g key={node.id}>
              <circle
                cx={x}
                cy={y}
                r={22}
                className={cn(
                  "transition-all duration-300",
                  highlightedValue === node.value ? "fill-amber" : "fill-purple/60",
                )}
                stroke={highlightedValue === node.value ? "#EF9F27" : "#534AB7"}
                strokeWidth={2}
              />
              <text x={x} y={y + 5} textAnchor="middle" fill="#e0dff8" fontSize={14}>
                {node.value}
              </text>
            </g>
          ))}
        </svg>
        {!root && <p className="py-12 text-center text-text-muted">Insert values to build a binary search tree</p>}
      </div>
    </div>
  );
}

export default TreeLab;
