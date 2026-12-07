import type { Tokens } from "./types";

const BASE = (import.meta.env.VITE_API_URL ?? "/api").replace(/\/$/, "");
const CHAVE = "monitoramento.tokens";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

export function lerTokens(): Tokens | null {
  try {
    const bruto = localStorage.getItem(CHAVE);
    return bruto ? (JSON.parse(bruto) as Tokens) : null;
  } catch {
    return null;
  }
}

export function salvarTokens(tokens: Tokens | null): void {
  try {
    if (tokens) {
      localStorage.setItem(
        CHAVE,
        JSON.stringify({
          access_token: tokens.access_token,
          refresh_token: tokens.refresh_token,
        }),
      );
    } else {
      localStorage.removeItem(CHAVE);
    }
  } catch {}
}

const ouvintes = new Set<() => void>();

export function aoExpirarSessao(fn: () => void): () => void {
  ouvintes.add(fn);
  return () => ouvintes.delete(fn);
}

function mensagemDeErro(corpo: unknown, status: number): string {
  const detalhe =
    corpo && typeof corpo === "object"
      ? (corpo as { detail?: unknown }).detail
      : undefined;
  if (typeof detalhe === "string") return detalhe;
  if (Array.isArray(detalhe)) {
    const texto = detalhe
      .map((e: { loc?: unknown[]; msg?: string }) => {
        const campo = e.loc?.[e.loc.length - 1];
        return campo && campo !== "body" ? `${String(campo)}: ${e.msg}` : e.msg;
      })
      .filter(Boolean)
      .join("; ");
    if (texto) return texto;
  }
  if (status === 403) return "Você não tem permissão para esta ação.";
  if (status === 404) return "Não encontrado.";
  if (status >= 500) return "Erro no servidor. Tente novamente.";
  return `Erro ${status}`;
}

let emAndamento: Promise<boolean> | null = null;

async function renovar(acessoRejeitado: string | null): Promise<boolean> {
  const atual = lerTokens();
  if (!atual) return false;
  if (atual.access_token !== acessoRejeitado) return true;

  emAndamento ??= (async () => {
    try {
      const r = await fetch(`${BASE}/auth/refresh`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ refresh_token: atual.refresh_token }),
      });
      if (!r.ok) {
        salvarTokens(null);
        ouvintes.forEach((fn) => fn());
        return false;
      }
      salvarTokens((await r.json()) as Tokens);
      return true;
    } catch {
      return false;
    } finally {
      emAndamento = null;
    }
  })();
  return emAndamento;
}

interface Opcoes {
  metodo?: "GET" | "POST" | "PUT" | "PATCH" | "DELETE";
  corpo?: unknown | (() => unknown);
  query?: Record<string, string | number | boolean | undefined>;
  formulario?: URLSearchParams;
  semAuth?: boolean;
}

function montarUrl(caminho: string, query: Opcoes["query"]): string {
  const params = new URLSearchParams();
  for (const [k, v] of Object.entries(query ?? {})) {
    if (v !== undefined) params.set(k, String(v));
  }
  const texto = params.toString();
  return `${BASE}${caminho}${texto ? `?${texto}` : ""}`;
}

export async function api<T>(caminho: string, opcoes: Opcoes = {}): Promise<T> {
  const url = montarUrl(caminho, opcoes.query);

  const tentar = async () => {
    const tokens = lerTokens();
    const headers: Record<string, string> = {};
    if (!opcoes.semAuth && tokens)
      headers.Authorization = `Bearer ${tokens.access_token}`;

    let body: BodyInit | undefined;
    if (opcoes.formulario) {
      body = opcoes.formulario;
    } else if (opcoes.corpo !== undefined) {
      headers["Content-Type"] = "application/json";
      const valor =
        typeof opcoes.corpo === "function" ? opcoes.corpo() : opcoes.corpo;
      body = JSON.stringify(valor);
    }
    const resposta = await fetch(url, {
      method: opcoes.metodo ?? "GET",
      headers,
      body,
    });
    return { resposta, usado: tokens?.access_token ?? null };
  };

  let { resposta, usado } = await tentar();
  if (resposta.status === 401 && !opcoes.semAuth && (await renovar(usado))) {
    ({ resposta, usado } = await tentar());
  }

  if (resposta.status === 204) return undefined as T;
  const texto = await resposta.text();
  let corpo: unknown = null;
  try {
    corpo = texto ? JSON.parse(texto) : null;
  } catch {}
  if (!resposta.ok)
    throw new ApiError(resposta.status, mensagemDeErro(corpo, resposta.status));
  return corpo as T;
}
