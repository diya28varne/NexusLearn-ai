import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import { Text } from "@react-three/drei";
import * as THREE from "three";
import type { BuildingConfig } from "@/types";

interface BuildingProps {
  config: BuildingConfig;
  hovered: boolean;
  onHover: (id: string | null) => void;
  onClick: (config: BuildingConfig) => void;
}

const SHAPES: Record<string, [number, number, number]> = {
  main_tower: [3, 8, 3],
  lecture_hall: [6, 3, 4],
  tech_lab: [4, 4, 4],
  library: [5, 3.5, 5],
};

export function Building({ config, hovered, onHover, onClick }: BuildingProps) {
  const meshRef = useRef<THREE.Mesh>(null);
  const [x, , z] = config.position;
  const dims = SHAPES[config.id] ?? [3, 4, 3];
  const targetScale = hovered ? 1.05 : 1;

  useFrame(() => {
    if (!meshRef.current) return;
    meshRef.current.scale.lerp(
      new THREE.Vector3(targetScale, targetScale, targetScale),
      0.1,
    );
  });

  return (
    <group position={[x, dims[1] / 2, z]}>
      <mesh
        ref={meshRef}
        castShadow
        receiveShadow
        onPointerOver={(e) => {
          e.stopPropagation();
          onHover(config.id);
          document.body.style.cursor = "pointer";
        }}
        onPointerOut={() => {
          onHover(null);
          document.body.style.cursor = "auto";
        }}
        onClick={(e) => {
          e.stopPropagation();
          onClick(config);
        }}
      >
        <boxGeometry args={dims} />
        <meshStandardMaterial
          color={config.color}
          emissive={config.color}
          emissiveIntensity={hovered ? 0.8 : 0.45}
          metalness={0.3}
          roughness={0.4}
        />
      </mesh>

      {/* Roof accent */}
      <mesh position={[0, dims[1] / 2 + 0.15, 0]}>
        <boxGeometry args={[dims[0] + 0.2, 0.3, dims[2] + 0.2]} />
        <meshStandardMaterial
          color={config.color}
          emissive={config.color}
          emissiveIntensity={1}
          transparent
          opacity={0.6}
        />
      </mesh>

      {hovered && (
        <Text
          position={[0, dims[1] / 2 + 1.2, 0]}
          fontSize={0.5}
          color="#e0dff8"
          anchorX="center"
          anchorY="middle"
          outlineWidth={0.02}
          outlineColor="#050510"
        >
          {config.name}
        </Text>
      )}
    </group>
  );
}

export default Building;
