"use client";

import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";

// Gerador pseudoaleatório com semente: as partículas ficam sempre no mesmo
// lugar e o componente continua puro (sem Math.random na renderização).
function aleatorio(semente: number) {
  let s = semente;
  return () => {
    s = (s * 16807) % 2147483647;
    return (s - 1) / 2147483646;
  };
}

function criarParticulas(quantidade: number, raioMin: number, raioMax: number) {
  const sorteia = aleatorio(42);
  const posicoes = new Float32Array(quantidade * 3);

  for (let i = 0; i < quantidade; i++) {
    const theta = sorteia() * Math.PI * 2;
    const phi = Math.acos(2 * sorteia() - 1);
    const raio = raioMin + sorteia() * (raioMax - raioMin);

    posicoes[i * 3] = raio * Math.sin(phi) * Math.cos(theta);
    posicoes[i * 3 + 1] = raio * Math.sin(phi) * Math.sin(theta);
    posicoes[i * 3 + 2] = raio * Math.cos(phi);
  }

  return posicoes;
}

// Textura de um ponto redondo com borda suave (sem ela os pontos saem quadrados).
function criarTexturaPonto() {
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 64;
  const ctx = canvas.getContext("2d")!;
  const gradiente = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  gradiente.addColorStop(0, "rgba(255,255,255,1)");
  gradiente.addColorStop(0.4, "rgba(255,255,255,0.8)");
  gradiente.addColorStop(1, "rgba(255,255,255,0)");
  ctx.fillStyle = gradiente;
  ctx.fillRect(0, 0, 64, 64);
  return new THREE.CanvasTexture(canvas);
}

type Mouse ={ x: number; y: number };

function Nucleo({ mouse, animar }: { mouse: React.RefObject<Mouse>; animar: boolean }) {
  const grupo = useRef<THREE.Group>(null);
  const malha = useRef<THREE.Mesh>(null);
  const interno = useRef<THREE.Mesh>(null);
  const anel1 = useRef<THREE.Mesh>(null);
  const anel2 = useRef<THREE.Mesh>(null);
  const nuvem = useRef<THREE.Points>(null);

  const { size, viewport } = useThree();
  const telaLarga = size.width >= 1280;
  // Centro da coluna direita do topo (conteúdo limitado a 1280 px).
  const deslocamentoPx = Math.min(size.width, 1280) * 0.33;
  const posicaoX = telaLarga ? (deslocamentoPx / size.width) * viewport.width : 0;

  const particulas = useMemo(
    () => criarParticulas(telaLarga ? 700 : 350, 2.4, 4.2),
    [telaLarga],
  );
  const texturaPonto = useMemo(() => criarTexturaPonto(), []);
  useEffect(() => () => texturaPonto.dispose(), [texturaPonto]);

  useFrame((_, delta) => {
    if (!grupo.current) return;
    const d = animar ? Math.min(delta, 0.05) : 0;

    if (malha.current) {
      malha.current.rotation.x += d * 0.12;
      malha.current.rotation.y += d * 0.18;
    }
    if (interno.current) {
      interno.current.rotation.x -= d * 0.2;
      interno.current.rotation.y -= d * 0.1;
    }
    if (anel1.current) anel1.current.rotation.z += d * 0.25;
    if (anel2.current) anel2.current.rotation.z -= d * 0.18;
    if (nuvem.current) nuvem.current.rotation.y += d * 0.04;

    // O conjunto inclina devagar na direção do mouse.
    const alvoX = mouse.current.y * 0.35;
    const alvoY = mouse.current.x * 0.5;
    grupo.current.rotation.x += (alvoX - grupo.current.rotation.x) * 0.04;
    grupo.current.rotation.y += (alvoY - grupo.current.rotation.y) * 0.04;
  });

  // No desktop o objeto fica na coluna da direita, atrás do card de código;
  // em telas menores ele fica centralizado e menor, como pano de fundo.
  const escala = telaLarga ? 1 : 0.8;

  return (
    <group ref={grupo} position={[posicaoX, 0.2, 0]} scale={escala}>
      <mesh ref={malha}>
        <icosahedronGeometry args={[1.9, 1]} />
        <meshBasicMaterial color="#22d3ee" wireframe transparent opacity={0.45} />
      </mesh>

      <mesh ref={interno}>
        <icosahedronGeometry args={[1.15, 0]} />
        <meshStandardMaterial
          color="#0e7490"
          emissive="#1d4ed8"
          emissiveIntensity={0.45}
          metalness={0.6}
          roughness={0.25}
          flatShading
          transparent
          opacity={0.85}
        />
      </mesh>

      <mesh ref={anel1} rotation={[Math.PI / 2.4, 0.3, 0]}>
        <torusGeometry args={[2.6, 0.012, 8, 160]} />
        <meshBasicMaterial color="#a855f7" transparent opacity={0.6} />
      </mesh>

      <mesh ref={anel2} rotation={[Math.PI / 1.7, -0.5, 0]}>
        <torusGeometry args={[3.05, 0.01, 8, 160]} />
        <meshBasicMaterial color="#3b82f6" transparent opacity={0.45} />
      </mesh>

      <points ref={nuvem}>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[particulas, 3]} />
        </bufferGeometry>
        <pointsMaterial
          color="#67e8f9"
          map={texturaPonto}
          alphaTest={0.01}
          size={0.06}
          sizeAttenuation
          transparent
          opacity={0.7}
          depthWrite={false}
        />
      </points>
    </group>
  );
}

export default function Cena3D() {
  const container = useRef<HTMLDivElement>(null);
  const mouse = useRef<Mouse>({ x: 0, y: 0 });
  const [visivel, setVisivel] = useState(true);
  const [animar, setAnimar] = useState(true);

  useEffect(() => {
    const consulta = window.matchMedia("(prefers-reduced-motion: reduce)");
    const atualizar = () => setAnimar(!consulta.matches);
    atualizar();
    consulta.addEventListener("change", atualizar);

    function mover(evento: PointerEvent) {
      mouse.current.x = (evento.clientX / window.innerWidth) * 2 - 1;
      mouse.current.y = (evento.clientY / window.innerHeight) * 2 - 1;
    }
    window.addEventListener("pointermove", mover, { passive: true });

    // Para de desenhar quando o topo sai da tela, para poupar bateria.
    const observador = new IntersectionObserver(([entrada]) =>
      setVisivel(entrada.isIntersecting),
    );
    if (container.current) observador.observe(container.current);

    return () => {
      consulta.removeEventListener("change", atualizar);
      window.removeEventListener("pointermove", mover);
      observador.disconnect();
    };
  }, []);

  return (
    <div ref={container} className="absolute inset-0">
      <Canvas
        camera={{ position: [0, 0, 8], fov: 50 }}
        dpr={[1, 1.5]}
        gl={{ antialias: true, alpha: true, powerPreference: "low-power" }}
        frameloop={visivel ? "always" : "never"}
      >
        <ambientLight intensity={0.4} />
        <pointLight position={[5, 4, 6]} intensity={40} color="#22d3ee" />
        <pointLight position={[-6, -3, 2]} intensity={25} color="#a855f7" />
        <Nucleo mouse={mouse} animar={animar} />
      </Canvas>
    </div>
  );
}
