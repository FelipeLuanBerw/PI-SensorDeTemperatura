import { useQueryClient } from "@tanstack/react-query";
import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import type { ReactNode } from "react";
import { autenticacao } from "../api/endpoints";
import { aoExpirarSessao, lerTokens } from "../api/client";
import type { Usuario } from "../api/types";

interface ContextoAuth {
  usuario: Usuario | null;
  carregando: boolean;
  entrar: (email: string, senha: string) => Promise<void>;
  sair: () => Promise<void>;
}

const Contexto = createContext<ContextoAuth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const cache = useQueryClient();
  const [usuario, setUsuario] = useState<Usuario | null>(null);
  const [carregando, setCarregando] = useState(() => lerTokens() !== null);

  useEffect(() => {
    if (!lerTokens()) return;
    autenticacao
      .eu()
      .then(setUsuario)
      .catch(() => setUsuario(null))
      .finally(() => setCarregando(false));
  }, []);

  useEffect(
    () =>
      aoExpirarSessao(() => {
        setUsuario(null);
        cache.clear();
      }),
    [cache],
  );

  const entrar = useCallback(async (email: string, senha: string) => {
    setUsuario(await autenticacao.entrar(email.trim(), senha));
  }, []);

  const sair = useCallback(async () => {
    await autenticacao.sair();
    setUsuario(null);
    cache.clear();
  }, [cache]);

  const valor = useMemo(
    () => ({ usuario, carregando, entrar, sair }),
    [usuario, carregando, entrar, sair],
  );
  return <Contexto.Provider value={valor}>{children}</Contexto.Provider>;
}

export function useAuth(): ContextoAuth {
  const ctx = useContext(Contexto);
  if (!ctx) throw new Error("useAuth fora do AuthProvider");
  return ctx;
}
