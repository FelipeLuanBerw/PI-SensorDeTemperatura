import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import type { FormEvent } from "react";
import { fazendas } from "../api/endpoints";
import type { Fazenda } from "../api/types";
import { Cabecalho, Campo, Carregando, Mensagem, Modal, Vazio } from "../components/ui";

export default function Fazendas() {
  const cache = useQueryClient();
  const q = useQuery({ queryKey: ["fazendas", "todas"], queryFn: fazendas.todas });
  const [edicao, setEdicao] = useState<Fazenda | "nova" | null>(null);
  const [erro, setErro] = useState<string | null>(null);

  const atualizar = () => cache.invalidateQueries({ queryKey: ["fazendas"] });
  const alternar = useMutation({
    mutationFn: async (f: Fazenda) => {
      if (f.ativo) await fazendas.desativar(f.id);
      else await fazendas.atualizar(f.id, { ativo: true });
    },
    onSuccess: () => {
      setErro(null);
      void atualizar();
    },
    onError: (e: Error) => setErro(e.message),
  });

  return (
    <>
      <Cabecalho
        titulo="Fazendas"
        descricao="Para vincular usuários, selecione a fazenda no menu lateral e abra Usuários."
        acoes={
          <button type="button" className="primario" onClick={() => setEdicao("nova")}>
            Nova fazenda
          </button>
        }
      />
      {erro && <Mensagem>{erro}</Mensagem>}
      {q.isLoading && <Carregando />}
      {q.error && <Mensagem>{q.error.message}</Mensagem>}
      {q.data?.length === 0 && <Vazio titulo="Nenhuma fazenda cadastrada" />}
      {q.data && q.data.length > 0 && (
        <div className="tabela-rolagem">
          <table>
            <thead>
              <tr>
                <th>Nome</th>
                <th>Endereço</th>
                <th>Situação</th>
                <th className="acoes-coluna">Ações</th>
              </tr>
            </thead>
            <tbody>
              {q.data.map((f) => (
                <tr key={f.id}>
                  <td data-label="Nome">{f.nome}</td>
                  <td data-label="Endereço">{f.endereco}</td>
                  <td data-label="Situação">{f.ativo ? "Ativa" : "Inativa"}</td>
                  <td className="acoes-coluna" data-label="Ações">
                    <button type="button" onClick={() => setEdicao(f)}>
                      Editar
                    </button>
                    <button
                      type="button"
                      className={f.ativo ? "perigo" : ""}
                      disabled={alternar.isPending}
                      onClick={() => alternar.mutate(f)}
                    >
                      {f.ativo ? "Desativar" : "Reativar"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal
        aberto={edicao !== null}
        titulo={edicao === "nova" ? "Nova fazenda" : "Editar fazenda"}
        onFechar={() => setEdicao(null)}
      >
        {edicao !== null && (
          <FormFazenda
            fazenda={edicao === "nova" ? null : edicao}
            onConcluir={() => {
              setEdicao(null);
              void atualizar();
            }}
          />
        )}
      </Modal>
    </>
  );
}

function FormFazenda({ fazenda, onConcluir }: { fazenda: Fazenda | null; onConcluir: () => void }) {
  const [nome, setNome] = useState(fazenda?.nome ?? "");
  const [endereco, setEndereco] = useState(fazenda?.endereco ?? "");
  const salvar = useMutation({
    mutationFn: () => {
      const dados = { nome: nome.trim(), endereco: endereco.trim() };
      return fazenda ? fazendas.atualizar(fazenda.id, dados) : fazendas.criar(dados);
    },
    onSuccess: onConcluir,
  });
  function enviar(e: FormEvent) {
    e.preventDefault();
    salvar.mutate();
  }
  return (
    <form onSubmit={enviar}>
      <Campo rotulo="Nome">
        <input required maxLength={120} autoFocus value={nome} onChange={(e) => setNome(e.target.value)} />
      </Campo>
      <Campo rotulo="Endereço">
        <input required maxLength={255} value={endereco} onChange={(e) => setEndereco(e.target.value)} />
      </Campo>
      {salvar.error && <Mensagem>{salvar.error.message}</Mensagem>}
      <div className="rodape-modal">
        <button type="submit" className="primario" disabled={salvar.isPending}>
          {salvar.isPending ? "Salvando…" : "Salvar"}
        </button>
      </div>
    </form>
  );
}
