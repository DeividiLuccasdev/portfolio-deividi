"use client";

import { useCallback, useRef } from "react";

// Mantém as transições de hover que o card já tinha (Tailwind).
const OUTRAS =
  "translate 300ms ease, border-color 300ms ease, background-color 300ms ease, box-shadow 300ms ease";

// Inclina o card em perspectiva conforme o mouse passa por cima.
// Só reage a mouse (não ao toque) e respeita "reduzir movimento".
// Mexe direto no estilo do elemento, sem re-renderizar o React.
export function useInclinacao3D<T extends HTMLElement>(grausMaximos = 6) {
  const ref = useRef<T>(null);

  const onPointerMove = useCallback(
    (evento: React.PointerEvent<T>) => {
      const elemento = ref.current;
      if (!elemento || evento.pointerType !== "mouse") return;
      if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

      const caixa = elemento.getBoundingClientRect();
      const x = (evento.clientX - caixa.left) / caixa.width - 0.5;
      const y = (evento.clientY - caixa.top) / caixa.height - 0.5;

      elemento.style.transition = `transform 80ms ease-out, ${OUTRAS}`;
      elemento.style.transform = `perspective(1000px) rotateX(${(-y * grausMaximos).toFixed(2)}deg) rotateY(${(x * grausMaximos).toFixed(2)}deg)`;
    },
    [grausMaximos],
  );

  const onPointerLeave = useCallback(() => {
    const elemento = ref.current;
    if (!elemento) return;
    elemento.style.transition = `transform 500ms ease, ${OUTRAS}`;
    elemento.style.transform = "";
  }, []);

  return { ref, onPointerMove, onPointerLeave };
}
