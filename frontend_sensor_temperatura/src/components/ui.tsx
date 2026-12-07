import { useEffect, useRef } from "react";
import type { ReactNode } from "react";

export function parseData(valor: string): Date {
  const temFuso = /([zZ]|[+-]\d{2}:?\d{2})$/.test(valor);
  return new Date(temFuso ? valor : `${valor}Z`);
}

export const formatarData = (valor: string) =>
  parseData(valor).toLocaleString("pt-BR", { dateStyle: "short", timeStyle: "short" });

export const formatarNumero = (n: number, casas = 1) =>
  n.toLocaleString("pt-BR", { minimumFractionDigits: casas, maximumFractionDigits: casas });

export function Mensagem({
  tipo = "erro",
  children,
}: {
  tipo?: "erro" | "info" | "ok";
  children: ReactNode;
}) {
  return (
    <p className={`mensagem ${tipo}`} role={tipo === "erro" ? "alert" : "status"}>
      {children}
    </p>
  );
}

export function Carregando({ texto = "Carregando…" }: { texto?: string }) {
  return (
    <p className="carregando" role="status">
      <span className="spinner" aria-hidden="true" /> {texto}
    </p>
  );
}

export function Vazio({ titulo, children }: { titulo: string; children?: ReactNode }) {
  return (
    <div className="vazio">
      <strong>{titulo}</strong>
      {children && <p>{children}</p>}
    </div>
  );
}

export function Cabecalho({
  titulo,
  descricao,
  acoes,
}: {
  titulo: string;
  descricao?: string;
  acoes?: ReactNode;
}) {
  return (
    <header className="cabecalho">
      <div>
        <h1>{titulo}</h1>
        {descricao && <p className="suave">{descricao}</p>}
      </div>
      {acoes && <div className="acoes">{acoes}</div>}
    </header>
  );
}

export type Nivel = "alerta" | "aviso" | "normal";

const ROTULO: Record<Nivel, string> = { alerta: "Alerta", aviso: "Aviso", normal: "Normal" };

export function Selo({ nivel }: { nivel: Nivel }) {
  return <span className={`selo ${nivel}`}>{ROTULO[nivel]}</span>;
}

export function nivelDoItu(itu: number, aviso?: number, alerta?: number): Nivel {
  if (alerta !== undefined && itu >= alerta) return "alerta";
  if (aviso !== undefined && itu >= aviso) return "aviso";
  return "normal";
}

export function Modal({
  aberto,
  titulo,
  onFechar,
  children,
}: {
  aberto: boolean;
  titulo: string;
  onFechar: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialogo = ref.current;
    if (!dialogo) return;
    if (aberto && !dialogo.open) dialogo.showModal();
    if (!aberto && dialogo.open) dialogo.close();
  }, [aberto]);

  return (
    <dialog
      ref={ref}
      onClose={onFechar}
      onClick={(e) => {
        if (e.target === ref.current) onFechar();
      }}
      aria-label={titulo}
    >
      <div className="modal">
        <header>
          <h2>{titulo}</h2>
          <button type="button" className="icone" onClick={onFechar} aria-label="Fechar">
            ×
          </button>
        </header>
        {aberto && children}
      </div>
    </dialog>
  );
}

export function Campo({
  rotulo,
  dica,
  children,
}: {
  rotulo: string;
  dica?: string;
  children: ReactNode;
}) {
  return (
    <label className="campo">
      <span>{rotulo}</span>
      {children}
      {dica && <small>{dica}</small>}
    </label>
  );
}

export function Paginacao({
  pagina,
  tamanho,
  recebidos,
  onMudar,
}: {
  pagina: number;
  tamanho: number;
  recebidos: number;
  onMudar: (p: number) => void;
}) {
  return (
    <nav className="paginacao" aria-label="Paginação">
      <button type="button" disabled={pagina === 0} onClick={() => onMudar(pagina - 1)}>
        Anterior
      </button>
      <span>Página {pagina + 1}</span>
      <button type="button" disabled={recebidos < tamanho} onClick={() => onMudar(pagina + 1)}>
        Próxima
      </button>
    </nav>
  );
}
