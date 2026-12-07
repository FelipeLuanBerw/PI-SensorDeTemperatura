import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import type { FormEvent } from "react";
import { fazendas, usuarios } from "../api/endpoints";
import type { Permissao, Usuario } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import {
  Cabecalho,
  Campo,
  Carregando,
  Mensagem,
  Modal,
  Vazio,
} from "../components/ui";
import { useFazendaAtual } from "../farm/FarmContext";

type Filtro = "todos" | "na" | "fora";

const ROTULO_PAPEL: Record<Permissao, string> = {
  moderador: "Moderador",
  usuario: "Usuário",
};

export default function Usuarios() {
  const { usuario: eu } = useAuth();
  const { fazenda, podeModerar } = useFazendaAtual();
  const cache = useQueryClient();
  const chaveUsuarios = ["usuarios", fazenda.id];
  const chaveMembros = ["membros", fazenda.id];

  const qUsuarios = useQuery({
    queryKey: chaveUsuarios,
    queryFn: () => usuarios.listar(fazenda.id),
    enabled: podeModerar,
  });
  const qMembros = useQuery({
    queryKey: chaveMembros,
    queryFn: () => fazendas.membros(fazenda.id),
    enabled: podeModerar,
  });

  const [filtro, setFiltro] = useState<Filtro>("todos");
  const [busca, setBusca] = useState("");
  const [novo, setNovo] = useState(false);
  const [vinculando, setVinculando] = useState<{
    usuario: Usuario;
    papelAtual?: Permissao;
  } | null>(null);
  const [erroAcao, setErroAcao] = useState<string | null>(null);

  const atualizarMembros = () =>
    cache.invalidateQueries({ queryKey: chaveMembros });

  const desvincular = useMutation({
    mutationFn: (u: Usuario) => fazendas.desvincular(fazenda.id, u.id),
    onSuccess: () => {
      setErroAcao(null);
      void atualizarMembros();
    },
    onError: (e: Error) => setErroAcao(e.message),
  });
  const alternarAtivo = useMutation({
    mutationFn: (u: Usuario) => usuarios.atualizar(u.id, { ativo: !u.ativo }),
    onSuccess: () => {
      setErroAcao(null);
      void cache.invalidateQueries({ queryKey: chaveUsuarios });
    },
    onError: (e: Error) => setErroAcao(e.message),
  });

  const papelDe = useMemo(
    () =>
      new Map((qMembros.data ?? []).map((m) => [m.usuario_id, m.permissao])),
    [qMembros.data],
  );

  const todos = qUsuarios.data ?? [];
  const contagem = useMemo(() => {
    const dentro = todos.filter((u) => papelDe.has(u.id)).length;
    return { todos: todos.length, na: dentro, fora: todos.length - dentro };
  }, [todos, papelDe]);

  const visiveis = useMemo(() => {
    const termo = busca.trim().toLowerCase();
    return todos.filter((u) => {
      const membro = papelDe.has(u.id);
      if (filtro === "na" && !membro) return false;
      if (filtro === "fora" && membro) return false;
      return (
        !termo ||
        u.nome.toLowerCase().includes(termo) ||
        u.email.toLowerCase().includes(termo)
      );
    });
  }, [todos, papelDe, filtro, busca]);

  if (!podeModerar) {
    return (
      <Mensagem tipo="info">
        Somente moderadores desta fazenda gerenciam usuários.
      </Mensagem>
    );
  }

  const carregando = qUsuarios.isLoading || qMembros.isLoading;
  const erro = qUsuarios.error ?? qMembros.error;
  const pronto = qUsuarios.data !== undefined && qMembros.data !== undefined;

  const FILTROS: { id: Filtro; rotulo: string }[] = [
    { id: "todos", rotulo: "Todos" },
    { id: "na", rotulo: "Na fazenda" },
    { id: "fora", rotulo: "Fora da fazenda" },
  ];

  return (
    <>
      <Cabecalho
        titulo="Usuários"
        descricao={`Quem tem acesso à fazenda ${fazenda.nome}. Adicione quem ainda não está nela ou remova quem já está.`}
        acoes={
          <button
            type="button"
            className="primario"
            onClick={() => setNovo(true)}
          >
            Novo usuário
          </button>
        }
      />
      {erroAcao && <Mensagem>{erroAcao}</Mensagem>}
      {carregando && <Carregando />}
      {erro && <Mensagem>{erro.message}</Mensagem>}

      {pronto && (
        <>
          <div className="filtros">
            <div
              className="segmentos"
              role="group"
              aria-label="Filtrar por vínculo"
            >
              {FILTROS.map((f) => (
                <button
                  key={f.id}
                  type="button"
                  aria-pressed={filtro === f.id}
                  onClick={() => setFiltro(f.id)}
                >
                  {f.rotulo} ({contagem[f.id]})
                </button>
              ))}
            </div>
            <input
              type="search"
              aria-label="Buscar por nome ou e-mail"
              placeholder="Buscar por nome ou e-mail"
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
            />
          </div>

          {todos.length === 0 && <Vazio titulo="Nenhum usuário cadastrado" />}
          {todos.length > 0 && visiveis.length === 0 && (
            <Vazio titulo="Nenhum usuário encontrado">
              Ajuste o filtro ou a busca.
            </Vazio>
          )}
          {visiveis.length > 0 && (
            <div className="tabela-rolagem">
              <table>
                <thead>
                  <tr>
                    <th>Nome</th>
                    <th>E-mail</th>
                    <th>Situação</th>
                    <th>Nesta fazenda</th>
                    <th className="acoes-coluna">Ações</th>
                  </tr>
                </thead>
                <tbody>
                  {visiveis.map((u) => {
                    const papel = papelDe.get(u.id);
                    const ehEu = u.id === eu?.id;
                    return (
                      <tr key={u.id}>
                        <td data-label="Nome">{u.nome}</td>
                        <td data-label="E-mail">{u.email}</td>
                        <td data-label="Situação">
                          <span>
                            {u.ativo ? "Ativo" : "Inativo"}
                            {eu?.superadmin && !ehEu && (
                              <>
                                {" · "}
                                <button
                                  type="button"
                                  className="link"
                                  onClick={() => alternarAtivo.mutate(u)}
                                >
                                  {u.ativo ? "desativar" : "ativar"}
                                </button>
                              </>
                            )}
                          </span>
                        </td>
                        <td data-label="Nesta fazenda">
                          {papel ? (
                            <span className="selo neutro">
                              {ROTULO_PAPEL[papel]}
                            </span>
                          ) : (
                            <span className="suave">Não vinculado</span>
                          )}
                        </td>
                        <td className="acoes-coluna" data-label="Ações">
                          {ehEu ? (
                            <span className="suave">Seu usuário</span>
                          ) : papel ? (
                            <>
                              <button
                                type="button"
                                onClick={() =>
                                  setVinculando({
                                    usuario: u,
                                    papelAtual: papel,
                                  })
                                }
                              >
                                Alterar papel
                              </button>
                              <button
                                type="button"
                                className="perigo"
                                disabled={desvincular.isPending}
                                onClick={() => desvincular.mutate(u)}
                              >
                                Remover da fazenda
                              </button>
                            </>
                          ) : (
                            <button
                              type="button"
                              onClick={() => setVinculando({ usuario: u })}
                            >
                              Adicionar à fazenda
                            </button>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      <Modal
        aberto={novo}
        titulo="Novo usuário"
        onFechar={() => setNovo(false)}
      >
        <FormUsuario
          fazendaId={fazenda.id}
          onConcluir={() => {
            setNovo(false);
            void cache.invalidateQueries({ queryKey: chaveUsuarios });
          }}
        />
      </Modal>

      <Modal
        aberto={vinculando !== null}
        titulo={
          vinculando?.papelAtual
            ? `Alterar papel de ${vinculando.usuario.nome}`
            : `Adicionar ${vinculando?.usuario.nome ?? ""}`
        }
        onFechar={() => setVinculando(null)}
      >
        {vinculando && (
          <FormVinculo
            fazendaId={fazenda.id}
            usuario={vinculando.usuario}
            papelInicial={vinculando.papelAtual ?? "usuario"}
            onConcluir={() => {
              setVinculando(null);
              setErroAcao(null);
              void atualizarMembros();
            }}
          />
        )}
      </Modal>
    </>
  );
}

function FormUsuario({
  fazendaId,
  onConcluir,
}: {
  fazendaId: number;
  onConcluir: () => void;
}) {
  const [nome, setNome] = useState("");
  const [email, setEmail] = useState("");
  const [senha, setSenha] = useState("");
  const criar = useMutation({
    mutationFn: () =>
      usuarios.criar(fazendaId, {
        nome: nome.trim(),
        email: email.trim(),
        senha,
      }),
    onSuccess: onConcluir,
  });
  function enviar(e: FormEvent) {
    e.preventDefault();
    criar.mutate();
  }
  return (
    <form onSubmit={enviar}>
      <Campo rotulo="Nome">
        <input
          required
          maxLength={120}
          autoFocus
          value={nome}
          onChange={(e) => setNome(e.target.value)}
        />
      </Campo>
      <Campo rotulo="E-mail">
        <input
          type="email"
          required
          autoComplete="off"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />
      </Campo>
      <Campo rotulo="Senha inicial" dica="Mínimo de 8 caracteres.">
        <input
          type="password"
          required
          minLength={8}
          maxLength={128}
          autoComplete="new-password"
          value={senha}
          onChange={(e) => setSenha(e.target.value)}
        />
      </Campo>
      {criar.error && <Mensagem>{criar.error.message}</Mensagem>}
      <div className="rodape-modal">
        <button type="submit" className="primario" disabled={criar.isPending}>
          {criar.isPending ? "Criando…" : "Criar usuário"}
        </button>
      </div>
    </form>
  );
}

function FormVinculo({
  fazendaId,
  usuario,
  papelInicial,
  onConcluir,
}: {
  fazendaId: number;
  usuario: Usuario;
  papelInicial: Permissao;
  onConcluir: () => void;
}) {
  const [permissao, setPermissao] = useState<Permissao>(papelInicial);
  const vincular = useMutation({
    mutationFn: () => fazendas.vincular(fazendaId, usuario.id, permissao),
    onSuccess: onConcluir,
  });
  function enviar(e: FormEvent) {
    e.preventDefault();
    vincular.mutate();
  }
  return (
    <form onSubmit={enviar}>
      <Campo
        rotulo="Papel nesta fazenda"
        dica="Moderador gerencia sensores e usuários; usuário apenas consulta."
      >
        <select
          value={permissao}
          onChange={(e) => setPermissao(e.target.value as Permissao)}
        >
          <option value="usuario">Usuário</option>
          <option value="moderador">Moderador</option>
        </select>
      </Campo>
      {vincular.error && <Mensagem>{vincular.error.message}</Mensagem>}
      <div className="rodape-modal">
        <button
          type="submit"
          className="primario"
          disabled={vincular.isPending}
        >
          {vincular.isPending ? "Salvando…" : "Salvar"}
        </button>
      </div>
    </form>
  );
}
