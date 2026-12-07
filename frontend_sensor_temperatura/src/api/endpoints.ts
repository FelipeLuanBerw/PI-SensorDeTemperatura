import { api, ApiError, lerTokens, salvarTokens } from "./client";
import type {
  EventoDetalhado,
  Fazenda,
  Membro,
  Pagina,
  Parametros,
  Permissao,
  Sensor,
  TipoEvento,
  Tokens,
  Usuario,
  Vinculo,
} from "./types";

const PAGINA_MAX: Pagina = { limite: 200, deslocamento: 0 };

export const autenticacao = {
  async entrar(email: string, senha: string): Promise<Usuario> {
    const tokens = await api<Tokens>("/auth/login", {
      metodo: "POST",
      formulario: new URLSearchParams({ username: email, password: senha }),
      semAuth: true,
    });
    salvarTokens(tokens);
    return autenticacao.eu();
  },
  eu: () => api<Usuario>("/auth/me"),
  async sair(): Promise<void> {
    try {
      await api<void>("/auth/logout", {
        metodo: "POST",
        corpo: () => ({ refresh_token: lerTokens()?.refresh_token ?? "" }),
      });
    } catch {} finally {
      salvarTokens(null);
    }
  },
};

export const fazendas = {
  async minhas(): Promise<Fazenda[]> {
    try {
      return await api<Fazenda[]>("/fazendas/minhas");
    } catch (erro) {
      if (erro instanceof ApiError && [404, 405, 422].includes(erro.status)) {
        return api<Fazenda[]>("/fazendas", { query: PAGINA_MAX });
      }
      throw erro;
    }
  },
  todas: () => api<Fazenda[]>("/fazendas", { query: PAGINA_MAX }),
  criar: (dados: { nome: string; endereco: string }) =>
    api<Fazenda>("/fazendas", { metodo: "POST", corpo: dados }),
  atualizar: (
    id: number,
    dados: Partial<Pick<Fazenda, "nome" | "endereco" | "ativo">>,
  ) => api<Fazenda>(`/fazendas/${id}`, { metodo: "PATCH", corpo: dados }),
  desativar: (id: number) => api<void>(`/fazendas/${id}`, { metodo: "DELETE" }),

  membros: (fazendaId: number) =>
    api<Membro[]>(`/fazendas/${fazendaId}/usuarios`, { query: PAGINA_MAX }),
  vincular: (fazendaId: number, usuarioId: number, permissao: Permissao) =>
    api<Vinculo>(`/fazendas/${fazendaId}/usuarios/${usuarioId}`, {
      metodo: "PUT",
      corpo: { permissao },
    }),
  desvincular: (fazendaId: number, usuarioId: number) =>
    api<void>(`/fazendas/${fazendaId}/usuarios/${usuarioId}`, {
      metodo: "DELETE",
    }),
};

export const sensores = {
  listar: (fazendaId: number) =>
    api<Sensor[]>("/sensores", {
      query: { fazenda_id: fazendaId, ...PAGINA_MAX },
    }),
  criar: (fazendaId: number, localizacao: string) =>
    api<Sensor>("/sensores", {
      metodo: "POST",
      query: { fazenda_id: fazendaId },
      corpo: { fazenda_id: fazendaId, localizacao },
    }),
  atualizar: (fazendaId: number, id: number, localizacao: string) =>
    api<Sensor>(`/sensores/${id}`, {
      metodo: "PATCH",
      query: { fazenda_id: fazendaId },
      corpo: { localizacao },
    }),
  remover: (fazendaId: number, id: number) =>
    api<void>(`/sensores/${id}`, {
      metodo: "DELETE",
      query: { fazenda_id: fazendaId },
    }),
};

export const eventos = {
  listar: (tipo: TipoEvento, fazendaId: number, pagina: Pagina) =>
    api<EventoDetalhado[]>(`/${tipo}`, {
      query: {
        fazenda_id: fazendaId,
        limite: pagina.limite,
        deslocamento: pagina.deslocamento,
      },
    }),
};

export const usuarios = {
  listar: (fazendaId: number) =>
    api<Usuario[]>("/usuarios", {
      query: { fazenda_id: fazendaId, ...PAGINA_MAX },
    }),
  criar: (
    fazendaId: number,
    dados: { nome: string; email: string; senha: string },
  ) =>
    api<Usuario>("/usuarios", {
      metodo: "POST",
      query: { fazenda_id: fazendaId },
      corpo: dados,
    }),
  atualizar: (id: number, dados: { nome?: string; ativo?: boolean }) =>
    api<Usuario>(`/usuarios/${id}`, { metodo: "PATCH", corpo: dados }),
};

export function intervaloDe(p: Parametros): number {
  return p.intervalo_envio_periodico ?? p.send_interval ?? 0;
}

export const parametros = {
  buscar: () => api<Parametros>("/parametros"),
  atualizar: (v: { aviso: number; alerta: number; intervalo: number }) =>
    api<Parametros>("/parametros", {
      metodo: "PATCH",
      corpo: {
        indice_temperatura_umidade_aviso: v.aviso,
        indice_temperatura_umidade_alerta: v.alerta,
        send_interval: v.intervalo,
        intervalo_envio_periodico: v.intervalo,
      },
    }),
};
