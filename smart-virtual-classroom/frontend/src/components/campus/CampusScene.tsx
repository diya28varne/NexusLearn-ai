import { Suspense, useMemo, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Stars } from "@react-three/drei";
import { useNavigate } from "react-router-dom";
import * as THREE from "three";
import { Building } from "@/components/campus/Building";
import { BUILDINGS } from "@/lib/constants";
import type { BuildingConfig } from "@/types";
import { cn } from "@/lib/utils";

function Particles() {
  const ref = useRef<THREE.Points>(null);
  const positions = useMemo(() => {
    const arr = new Float32Array(50 * 3);
    for (let i = 0; i < 50; i++) {
      arr[i * 3] = (Math.random() - 0.5) * 40;
      arr[i * 3 + 1] = Math.random() * 15 + 2;
      arr[i * 3 + 2] = (Math.random() - 0.5) * 40;
    }
    return arr;
  }, []);

  useFrame((_, delta) => {
    if (ref.current) {
      ref.current.rotation.y += delta * 0.02;
    }
  });

  return (
    <points ref={ref}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" args={[positions, 3]} />
      </bufferGeometry>
      <pointsMaterial size={0.12} color="#9990e8" transparent opacity={0.7} />
    </points>
  );
}

function GridFloor() {
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.01, 0]} receiveShadow>
        <planeGeometry args={[60, 60]} />
        <meshStandardMaterial color="#050510" />
      </mesh>
      <gridHelper args={[60, 60, "#534AB7", "#2a2850"]} position={[0, 0.01, 0]} />
    </>
  );
}

function SceneContent({
  onNavigate,
  onHover,
}: {
  onNavigate: (route: string) => void;
  onHover: (id: string | null) => void;
}) {
  const [hovered, setHovered] = useState<string | null>(null);
  const animating = useRef(false);

  const handleHover = (id: string | null) => {
    setHovered(id);
    onHover(id);
  };

  const handleClick = (config: BuildingConfig) => {
    if (animating.current) return;
    animating.current = true;
    setTimeout(() => {
      onNavigate(config.route);
      animating.current = false;
    }, 600);
  };

  return (
    <>
      <color attach="background" args={["#050510"]} />
      <fog attach="fog" args={["#050510", 25, 55]} />
      <ambientLight intensity={0.35} />
      <directionalLight position={[10, 20, 10]} intensity={0.8} castShadow />
      <pointLight position={[-10, 10, -5]} color="#534AB7" intensity={0.5} />
      <pointLight position={[10, 8, 5]} color="#1D9E75" intensity={0.3} />

      <GridFloor />
      <Particles />
      <Stars radius={80} depth={40} count={800} factor={3} saturation={0} fade speed={0.5} />

      {BUILDINGS.map((b) => (
        <Building
          key={b.id}
          config={b}
          hovered={hovered === b.id}
          onHover={handleHover}
          onClick={handleClick}
        />
      ))}

      <OrbitControls
        enablePan
        enableZoom
        minDistance={8}
        maxDistance={40}
        maxPolarAngle={Math.PI / 2.2}
        target={[0, 0, 0]}
      />
    </>
  );
}

function Minimap({ activeId }: { activeId: string | null }) {
  const navigate = useNavigate();

  return (
    <div className="pointer-events-auto absolute bottom-4 right-4 rounded-xl border border-border bg-bg-surface/90 p-3 backdrop-blur-sm">
      <p className="mb-2 text-xs font-medium text-text-sec">Campus Map</p>
      <svg viewBox="0 0 200 160" className="h-28 w-36">
        <rect width="200" height="160" fill="#0d0d1f" rx="8" />
        <line x1="100" y1="10" x2="100" y2="150" stroke="#2a2850" strokeWidth="1" />
        <line x1="10" y1="80" x2="190" y2="80" stroke="#2a2850" strokeWidth="1" />
        {BUILDINGS.map((b) => {
          const mx = b.position[0] * 4 + 100;
          const my = b.position[2] * -4 + 80;
          return (
            <g key={b.id}>
              <rect
                x={mx - 14}
                y={my - 10}
                width="28"
                height="20"
                rx="3"
                fill={b.color}
                opacity={activeId === b.id ? 1 : 0.7}
                className="cursor-pointer"
                onClick={() => navigate(b.route)}
              />
              <text
                x={mx}
                y={my + 4}
                textAnchor="middle"
                fill="#e0dff8"
                fontSize="7"
                className="pointer-events-none select-none"
              >
                {b.name.split(" ")[0]}
              </text>
            </g>
          );
        })}
        <circle cx="100" cy="80" r="3" fill="#534AB7" opacity="0.5" />
      </svg>
    </div>
  );
}

export function CampusScene() {
  const navigate = useNavigate();
  const [hovered, setHoveredLabel] = useState<string | null>(null);

  return (
    <div className={cn("relative h-full min-h-[calc(100vh-7rem)] w-full")}>
      <Canvas
        shadows
        camera={{ position: [0, 8, 20], fov: 50 }}
        onCreated={({ camera }) => camera.lookAt(0, 0, 0)}
        className="absolute inset-0"
      >
        <Suspense fallback={null}>
          <SceneContent
            onNavigate={(route) => navigate(route)}
            onHover={setHoveredLabel}
          />
        </Suspense>
      </Canvas>

      <div className="pointer-events-none absolute inset-0">
        <div className="absolute left-4 top-4 rounded-xl border border-border bg-bg-surface/90 px-4 py-3 backdrop-blur-sm">
          <h2 className="text-lg font-semibold">Virtual Campus</h2>
          <p className="text-sm text-text-sec">Click a building to enter • Drag to rotate</p>
        </div>
        <Minimap activeId={hovered} />
      </div>
    </div>
  );
}

export default CampusScene;
