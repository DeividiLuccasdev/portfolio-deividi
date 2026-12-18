// Ícones desenhados à mão para tecnologias que não existem no react-icons.

type Props = { size?: number; color?: string; className?: string };

// Playwright: duas máscaras de teatro, uma vermelha atrás e uma verde na frente.
export function IconePlaywright({ size = 14, className }: Props) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      className={className}
      aria-hidden="true"
    >
      <g transform="rotate(-12 8 10)">
        <path
          d="M2.5 4.5c3.4-1.5 7.2-1.5 10.6 0v5.6c0 3.7-2.4 6.6-5.3 6.6s-5.3-2.9-5.3-6.6z"
          fill="#E2574C"
        />
        <ellipse cx="5.6" cy="8" rx="1.1" ry="0.8" fill="#020617" />
        <ellipse cx="10" cy="8" rx="1.1" ry="0.8" fill="#020617" />
        <path d="M5.4 12.6c1.4-1.2 3.4-1.2 4.8 0" stroke="#020617" strokeWidth="1" fill="none" strokeLinecap="round" />
      </g>
      <g transform="rotate(10 16 14)">
        <path
          d="M10.4 8.2c3.4-1.5 7.2-1.5 10.6 0v5.6c0 3.7-2.4 6.6-5.3 6.6s-5.3-2.9-5.3-6.6z"
          fill="#2EAD33"
          stroke="#020617"
          strokeWidth="0.8"
        />
        <ellipse cx="13.5" cy="11.7" rx="1.1" ry="0.8" fill="#020617" />
        <ellipse cx="17.9" cy="11.7" rx="1.1" ry="0.8" fill="#020617" />
        <path d="M13.3 15c1.4 1.3 3.4 1.3 4.8 0" stroke="#020617" strokeWidth="1" fill="none" strokeLinecap="round" />
      </g>
    </svg>
  );
}

// n8n: nós de um fluxo ligados em sequência, com uma ramificação.
export function IconeN8n({ size = 14, color = "#EA4B71", className }: Props) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke={color}
      strokeWidth="2"
      strokeLinecap="round"
      className={className}
      aria-hidden="true"
    >
      <circle cx="3.5" cy="12" r="2" />
      <circle cx="11" cy="12" r="2" />
      <circle cx="20" cy="6.5" r="2" />
      <circle cx="20" cy="17.5" r="2" />
      <path d="M5.5 12H9M13 12h1.5c1.5 0 2-1 2.5-2.5S18 6.5 18 6.5M14.5 12c1.5 0 2 1 2.5 2.5s1 3 1 3" />
    </svg>
  );
}
