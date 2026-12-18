import type { ComponentType } from "react";
import {
  Boxes,
  BrainCircuit,
  Database,
  FileSearch,
  FileText,
  FlaskConical,
  Network,
  RefreshCw,
  ScanText,
  Server,
  ShieldCheck,
} from "lucide-react";
import {
  SiAnthropic,
  SiCelery,
  SiClaude,
  SiFfmpeg,
  SiGithubactions,
  SiModelcontextprotocol,
  SiRedis,
  SiRender,
  SiSelenium,
  SiSupabase,
  SiVercel,
  SiXml,
  SiCss,
  SiDocker,
  SiDotnet,
  SiExpress,
  SiFastapi,
  SiFlask,
  SiGit,
  SiGithub,
  SiGo,
  SiGooglegemini,
  SiHtml5,
  SiJavascript,
  SiJsonwebtokens,
  SiMysql,
  SiNextdotjs,
  SiNodedotjs,
  SiPostgresql,
  SiPostman,
  SiPrisma,
  SiPytest,
  SiPython,
  SiReact,
  SiSqlalchemy,
  SiTailwindcss,
  SiTypescript,
  SiVite,
} from "react-icons/si";
import {
  TbBrandCSharp,
  TbBrandOpenai,
  TbBrandPowershell,
} from "react-icons/tb";
import { IconeN8n, IconePlaywright } from "./IconesMarcas";
import { VscVscode } from "react-icons/vsc";

type Icone = ComponentType<{ size?: number; color?: string; className?: string }>;

// Ícone e cor oficial de cada tecnologia. Nomes sem entrada aparecem sem ícone.
const ICONES: Record<string, { icone: Icone; cor: string }> = {
  React: { icone: SiReact, cor: "#61DAFB" },
  "Next.js": { icone: SiNextdotjs, cor: "#FFFFFF" },
  TypeScript: { icone: SiTypescript, cor: "#3178C6" },
  JavaScript: { icone: SiJavascript, cor: "#F7DF1E" },
  HTML: { icone: SiHtml5, cor: "#E34F26" },
  HTML5: { icone: SiHtml5, cor: "#E34F26" },
  CSS: { icone: SiCss, cor: "#1572B6" },
  CSS3: { icone: SiCss, cor: "#1572B6" },
  "Tailwind CSS": { icone: SiTailwindcss, cor: "#06B6D4" },
  "Node.js": { icone: SiNodedotjs, cor: "#5FA04E" },
  Express: { icone: SiExpress, cor: "#FFFFFF" },
  Python: { icone: SiPython, cor: "#3776AB" },
  FastAPI: { icone: SiFastapi, cor: "#009688" },
  Flask: { icone: SiFlask, cor: "#FFFFFF" },
  "C#": { icone: TbBrandCSharp, cor: "#A179DC" },
  ".NET": { icone: SiDotnet, cor: "#8F6BD8" },
  Go: { icone: SiGo, cor: "#00ADD8" },
  PostgreSQL: { icone: SiPostgresql, cor: "#4169E1" },
  MySQL: { icone: SiMysql, cor: "#4479A1" },
  Prisma: { icone: SiPrisma, cor: "#FFFFFF" },
  "Prisma ORM": { icone: SiPrisma, cor: "#FFFFFF" },
  SQLAlchemy: { icone: SiSqlalchemy, cor: "#D71F00" },
  SQL: { icone: Database, cor: "#94A3B8" },
  "Modelagem de dados": { icone: Database, cor: "#94A3B8" },
  JWT: { icone: SiJsonwebtokens, cor: "#FB015B" },
  Pytest: { icone: SiPytest, cor: "#0A9EDC" },
  Docker: { icone: SiDocker, cor: "#2496ED" },
  Git: { icone: SiGit, cor: "#F05032" },
  GitHub: { icone: SiGithub, cor: "#FFFFFF" },
  Postman: { icone: SiPostman, cor: "#FF6C37" },
  "VS Code": { icone: VscVscode, cor: "#007ACC" },
  "Google Gemini": { icone: SiGooglegemini, cor: "#8E75B2" },
  "REST APIs": { icone: Server, cor: "#22D3EE" },
  "APIs REST": { icone: Server, cor: "#22D3EE" },
  "API Gateway": { icone: Network, cor: "#22D3EE" },
  "LLMs / IA": { icone: BrainCircuit, cor: "#C084FC" },
  "LLMs (Groq)": { icone: BrainCircuit, cor: "#C084FC" },
  Groq: { icone: BrainCircuit, cor: "#F55036" },
  Autenticação: { icone: ShieldCheck, cor: "#22D3EE" },
  Vite: { icone: SiVite, cor: "#9135FF" },
  "React Native": { icone: SiReact, cor: "#61DAFB" },
  Microsserviços: { icone: Boxes, cor: "#38BDF8" },
  // Automação, IA e DevOps
  Playwright: { icone: IconePlaywright, cor: "#2EAD33" },
  n8n: { icone: IconeN8n, cor: "#EA4B71" },
  RAG: { icone: FileSearch, cor: "#C084FC" },
  Selenium: { icone: SiSelenium, cor: "#43B02A" },
  "OCR (Tesseract)": { icone: ScanText, cor: "#38BDF8" },
  "Extração de PDF": { icone: FileText, cor: "#F87171" },
  "XML NF-e / NFS-e": { icone: SiXml, cor: "#F59E0B" },
  PowerShell: { icone: TbBrandPowershell, cor: "#5391FE" },
  FFmpeg: { icone: SiFfmpeg, cor: "#5CB85C" },
  Supabase: { icone: SiSupabase, cor: "#3ECF8E" },
  Redis: { icone: SiRedis, cor: "#FF4438" },
  Celery: { icone: SiCelery, cor: "#A9CC54" },
  OpenAI: { icone: TbBrandOpenai, cor: "#FFFFFF" },
  "Claude Code": { icone: SiClaude, cor: "#D97757" },
  MCP: { icone: SiModelcontextprotocol, cor: "#FFFFFF" },
  "Agentes de IA": { icone: SiAnthropic, cor: "#D97757" },
  "GitHub Actions": { icone: SiGithubactions, cor: "#2088FF" },
  "CI/CD": { icone: RefreshCw, cor: "#22D3EE" },
  Vercel: { icone: SiVercel, cor: "#FFFFFF" },
  Render: { icone: SiRender, cor: "#FFFFFF" },
  "Testes automatizados": { icone: FlaskConical, cor: "#34D399" },
  "Auditoria de dependências": { icone: ShieldCheck, cor: "#22D3EE" },
};

// Só o ícone (com a cor da marca), para usar em grupos de logos.
export function IconeTecnologia({
  nome,
  tamanho = 16,
}: {
  nome: string;
  tamanho?: number;
}) {
  const item = ICONES[nome];
  if (!item) return null;
  return <item.icone size={tamanho} color={item.cor} className="shrink-0" />;
}

export default function TechBadge({
  nome,
  className,
  tamanho = 14,
}: {
  nome: string;
  className: string;
  tamanho?: number;
}) {
  const item = ICONES[nome];

  return (
    <span className={`inline-flex items-center gap-1.5 ${className}`}>
      {item && (
        <item.icone
          size={tamanho}
          color={item.cor}
          className="shrink-0"
        />
      )}
      {nome}
    </span>
  );
}
