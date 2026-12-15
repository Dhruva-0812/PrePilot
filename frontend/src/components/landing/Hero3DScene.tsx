import React, { useEffect, useMemo, useRef, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { Float, Html, RoundedBox, Sparkles } from "@react-three/drei";
import * as THREE from "three";

function AuroraRig({ mouse }: { mouse: React.MutableRefObject<{ x: number; y: number }> }) {
  const groupRef = useRef<THREE.Group>(null);
  const coreRef = useRef<THREE.Mesh>(null);
  const ringRef = useRef<THREE.Mesh>(null);

  useFrame((state, delta) => {
    if (groupRef.current) {
      groupRef.current.rotation.y = THREE.MathUtils.lerp(
        groupRef.current.rotation.y,
        mouse.current.x * 0.28 + Math.sin(state.clock.elapsedTime * 0.35) * 0.08,
        0.05
      );
      groupRef.current.rotation.x = THREE.MathUtils.lerp(
        groupRef.current.rotation.x,
        -mouse.current.y * 0.18 + Math.cos(state.clock.elapsedTime * 0.25) * 0.04,
        0.05
      );
    }
    if (coreRef.current) {
      coreRef.current.rotation.y += delta * 0.35;
      coreRef.current.rotation.z += delta * 0.2;
    }
    if (ringRef.current) {
      ringRef.current.rotation.z -= delta * 0.25;
      ringRef.current.rotation.x = Math.PI / 3 + Math.sin(state.clock.elapsedTime * 0.5) * 0.08;
    }
  });

  return (
    <group ref={groupRef}>
      {/* Central Glowing Knowledge Core */}
      <Float speed={2} rotationIntensity={0.4} floatIntensity={0.6}>
        <mesh ref={coreRef} position={[0, 0.15, 0]}>
          <icosahedronGeometry args={[1.05, 1]} />
          <meshStandardMaterial
            color="#7865F5"
            emissive="#4c38d9"
            emissiveIntensity={0.65}
            roughness={0.22}
            metalness={0.75}
            wireframe={false}
          />
        </mesh>
        <mesh position={[0, 0.15, 0]} scale={1.16}>
          <icosahedronGeometry args={[1.05, 1]} />
          <meshBasicMaterial color="#35D6C0" wireframe transparent opacity={0.28} />
        </mesh>
      </Float>

      {/* Orbital Ring */}
      <mesh ref={ringRef} position={[0, 0.15, 0]}>
        <torusGeometry args={[2.15, 0.032, 16, 100]} />
        <meshStandardMaterial color="#35D6C0" emissive="#35D6C0" emissiveIntensity={0.7} />
      </mesh>

      {/* Stylized 3D Book Stack (Bottom Left) */}
      <Float speed={1.6} rotationIntensity={0.25} floatIntensity={0.45}>
        <group position={[-1.85, -1.05, 0.4]} rotation={[0.15, 0.45, -0.08]}>
          <RoundedBox args={[1.1, 0.18, 0.78]} radius={0.04} position={[0, 0, 0]}>
            <meshStandardMaterial color="#18243A" roughness={0.35} metalness={0.3} />
          </RoundedBox>
          <RoundedBox args={[1.0, 0.16, 0.72]} radius={0.04} position={[0.04, 0.18, 0.02]}>
            <meshStandardMaterial color="#7865F5" roughness={0.3} metalness={0.4} />
          </RoundedBox>
          <RoundedBox args={[0.92, 0.14, 0.68]} radius={0.04} position={[-0.02, 0.34, 0]}>
            <meshStandardMaterial color="#35D6C0" roughness={0.3} metalness={0.4} />
          </RoundedBox>
        </group>
      </Float>

      {/* Geometric Amber & Teal Nodes */}
      <Float speed={2.2} floatIntensity={0.8}>
        <mesh position={[2.0, 1.25, -0.3]}>
          <octahedronGeometry args={[0.38, 0]} />
          <meshStandardMaterial color="#FFB86B" emissive="#FFB86B" emissiveIntensity={0.45} metalness={0.5} roughness={0.2} />
        </mesh>
      </Float>

      <Float speed={1.9} floatIntensity={0.7}>
        <mesh position={[-2.1, 1.35, -0.5]}>
          <sphereGeometry args={[0.32, 24, 24]} />
          <meshStandardMaterial color="#35D6C0" emissive="#35D6C0" emissiveIntensity={0.4} roughness={0.2} />
        </mesh>
      </Float>

      {/* Translucent Floating UI Cards (Code, Math, Progress) */}
      <Float speed={1.5} floatIntensity={0.4}>
        <Html position={[-2.1, 0.65, 0.65]} center transform distanceFactor={6}>
          <div className="pointer-events-none w-48 rounded-xl border border-white/15 bg-[#18243A]/90 px-3.5 py-2.5 text-left shadow-xl backdrop-blur-md">
            <div className="mb-1 flex items-center justify-between text-[10px] font-mono text-[#35D6C0]">
              <span>binary_search.py</span>
              <span>O(log n)</span>
            </div>
            <pre className="font-mono text-[10px] leading-tight text-slate-200">
{`mid = l + (r - l) // 2
if a[mid] == k:
  return mid`}
            </pre>
          </div>
        </Html>
      </Float>

      <Float speed={1.8} floatIntensity={0.45}>
        <Html position={[2.05, -0.25, 0.7]} center transform distanceFactor={6}>
          <div className="pointer-events-none w-44 rounded-xl border border-white/15 bg-[#18243A]/90 px-3.5 py-2.5 text-left shadow-xl backdrop-blur-md">
            <div className="mb-1 flex items-center justify-between text-[10px] font-semibold text-slate-200">
              <span>GATE + DSA Ready</span>
              <span className="text-[#35D6C0]">88%</span>
            </div>
            <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-700/80">
              <div className="h-full w-[88%] rounded-full bg-gradient-to-r from-[#7865F5] to-[#35D6C0]" />
            </div>
            <div className="mt-1.5 flex items-center justify-between text-[9px] text-slate-400 font-mono">
              <span>Σ T(n)=2T(n/2)+n</span>
              <span className="text-[#FFB86B]">14d streak</span>
            </div>
          </div>
        </Html>
      </Float>

      <Float speed={1.4} floatIntensity={0.35}>
        <Html position={[0.4, 1.85, 0.2]} center transform distanceFactor={6}>
          <div className="pointer-events-none flex items-center gap-2 rounded-full border border-[#7865F5]/40 bg-[#101827]/90 px-3.5 py-1.5 text-[11px] font-mono text-slate-100 shadow-lg backdrop-blur-md">
            <span className="h-2 w-2 rounded-full bg-[#35D6C0]" />
            <span>∇L(w) · Python + C · AI/ML</span>
          </div>
        </Html>
      </Float>

      <Sparkles count={45} scale={5.5} size={2.2} speed={0.35} color="#7865F5" />
    </group>
  );
}

export default function Hero3DScene() {
  const mouse = useRef({ x: 0, y: 0 });
  const [reducedMotion, setReducedMotion] = useState(false);
  const [webglOk, setWebglOk] = useState(true);

  useEffect(() => {
    const mq = window.matchMedia("(prefers-reduced-motion: reduce)");
    setReducedMotion(mq.matches);
    try {
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl") || canvas.getContext("experimental-webgl");
      if (!gl) setWebglOk(false);
    } catch {
      setWebglOk(false);
    }
  }, []);

  const handlePointerMove = (e: React.PointerEvent<HTMLDivElement>) => {
    const rect = e.currentTarget.getBoundingClientRect();
    mouse.current = {
      x: ((e.clientX - rect.left) / rect.width) * 2 - 1,
      y: ((e.clientY - rect.top) / rect.height) * 2 - 1,
    };
  };

  if (!webglOk || reducedMotion) {
    return (
      <div className="relative flex h-[400px] w-full items-center justify-center overflow-hidden rounded-2xl border border-white/10 bg-[#18243A]/70 p-6">
        <div className="absolute -left-10 -top-10 h-44 w-44 rounded-full bg-[#7865F5]/25 blur-3xl" />
        <div className="absolute -bottom-10 -right-10 h-44 w-44 rounded-full bg-[#35D6C0]/20 blur-3xl" />
        <div className="relative z-10 grid gap-3 text-center">
          <div className="mx-auto flex h-16 w-16 items-center justify-center rounded-2xl bg-[#7865F5]/20 font-mono text-2xl font-bold text-[#35D6C0]">
            {"</>"}
          </div>
          <p className="font-display text-lg font-semibold text-white">Python · C · DSA · GATE CS · AI/ML</p>
          <p className="font-mono text-xs text-[#A7B2C5]">Interactive Knowledge Workspace</p>
        </div>
      </div>
    );
  }

  return (
    <div
      onPointerMove={handlePointerMove}
      className="relative h-[430px] w-full cursor-grab active:cursor-grabbing sm:h-[490px]"
    >
      <div className="pointer-events-none absolute inset-6 rounded-full bg-gradient-to-tr from-[#7865F5]/20 via-[#35D6C0]/10 to-[#FFB86B]/15 blur-3xl" />
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 0.2, 6.2], fov: 44 }}>
        <ambientLight intensity={0.85} />
        <directionalLight position={[5, 6, 5]} intensity={1.3} color="#ffffff" />
        <pointLight position={[-4, -2, 3]} intensity={1.1} color="#7865F5" />
        <pointLight position={[4, 2, 2]} intensity={0.9} color="#35D6C0" />
        <AuroraRig mouse={mouse} />
      </Canvas>
    </div>
  );
}
