import { useQuery } from "@tanstack/react-query";
import { createContext, useCallback, useContext, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { fazendas as apiFazendas } from "../api/endpoints";
import type { Fazenda } from "../api/types";
import { useAuth } from "../auth/AuthContext";

const CHAVE = "monitoramento.fazenda";

interface ContextoFazenda {
  fazendas: Fazenda[];
  fazenda: Fazenda | null;
  selecionar: (id: number) => void;
  podeModerar: boolean;
  carregando: boolean;
  erro: Error | null;
}

const Contexto = createContext<ContextoFazenda | null>(null);

function lerSelecionada(): number | null {
  try {
    const v = Number(localStorage.getItem(CHAVE));
    return Number.isInteger(v) && v > 0 ? v : null;
  } catch {
    return null;
  }
}

export function FarmProvider({ children }: { children: ReactNode }) {
  const { usuario } = useAuth();
  const [escolhida, setEscolhida] = useState<number | null>(lerSelecionada);

  const consulta = useQuery({
    queryKey: ["fazendas", "minhas"],
    queryFn: apiFazendas.minhas,
    enabled: usuario !== null,
  });

  const lista = useMemo(() => (consulta.data ?? []).filter((f) => f.ativo), [consulta.data]);
  const fazenda = lista.find((f) => f.id === escolhida) ?? lista[0] ?? null;

  const selecionar = useCallback((id: number) => {
    setEscolhida(id);
    try {
      localStorage.setItem(CHAVE, String(id));
    } catch {}
  }, []);

  const podeModerar =
    Boolean(usuario?.superadmin) || (fazenda !== null && fazenda.permissao !== "usuario");

  const valor = useMemo(
    () => ({
      fazendas: lista,
      fazenda,
      selecionar,
      podeModerar,
      carregando: consulta.isLoading,
      erro: consulta.error,
    }),
    [lista, fazenda, selecionar, podeModerar, consulta.isLoading, consulta.error],
  );
  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}

export function useFarm(): ContextoFazenda {
  const ctx = useContext(Contexto);
  if (!ctx) throw new Error("useFarm fora do FarmProvider");
  return ctx;
}

export function useFazendaAtual(): { fazenda: Fazenda; podeModerar: boolean } {
  const { fazenda, podeModerar } = useFarm();
  if (!fazenda) throw new Error("Nenhuma fazenda selecionada");
  return { fazenda, podeModerar };
}
