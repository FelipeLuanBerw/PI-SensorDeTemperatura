import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import type { FormEvent } from "react";
import { sensores } from "../api/endpoints";
import type { Sensor } from "../api/types";
import {
  Cabecalho,
  Campo,
  Carregando,
  Mensagem,
  Modal,
  Vazio,
} from "../components/ui";
import { useFazendaAtual } from "../farm/FarmContext";

export default function Sensores() {
  const { fazenda, podeModerar } = useFazendaAtual();
  const cache = useQueryClient();
  const chave = ["sensores", fazenda.id];
  const q = useQuery({
    queryKey: chave,
    queryFn: () => sensores.listar(fazenda.id),
  });

  const [edicao, setEdicao] = useState<Sensor | "novo" | null>(null);
  const [exclusao, setExclusao] = useState<Sensor | null>(null);
  const atualizar = () => cache.invalidateQueries({ queryKey: chave });

  return (
    <>
      <Cabecalho
        titulo="Sensores"
        descricao="O ID de cada sensor é o dispositivo_id que o equipamento envia ao monitoramento."
        acoes={
          podeModerar && (
            <button
              type="button"
              className="primario"
              onClick={() => setEdicao("novo")}
            >
              Novo sensor
            </button>
          )
        }
      />
      {q.isLoading && <Carregando />}
      {q.error && <Mensagem>{q.error.message}</Mensagem>}
      {q.data?.length === 0 && (
        <Vazio titulo="Nenhum sensor cadastrado">
          {podeModerar
            ? "Cadastre o primeiro sensor desta fazenda."
            : "Peça a um moderador para cadastrar."}
        </Vazio>
      )}
      {q.data && q.data.length > 0 && (
        <div className="tabela-rolagem">
          <table>
            <thead>
              <tr>
                <th className="num">ID</th>
                <th>Localização</th>
                {podeModerar && <th className="acoes-coluna">Ações</th>}
              </tr>
            </thead>
            <tbody>
              {q.data.map((s) => (
                <tr key={s.id}>
                  <td className="num" data-label="ID do dispositivo">
                    {s.id}
                  </td>
                  <td data-label="Localização">{s.localizacao}</td>
                  {podeModerar && (
                    <td className="acoes-coluna" data-label="Ações">
                      <button type="button" onClick={() => setEdicao(s)}>
                        Editar
                      </button>
                      <button
                        type="button"
                        className="perigo"
                        onClick={() => setExclusao(s)}
                      >
                        Excluir
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal
        aberto={edicao !== null}
        titulo={edicao === "novo" ? "Novo sensor" : "Editar sensor"}
        onFechar={() => setEdicao(null)}
      >
        {edicao !== null && (
          <FormSensor
            fazendaId={fazenda.id}
            sensor={edicao === "novo" ? null : edicao}
            onConcluir={() => {
              setEdicao(null);
              void atualizar();
            }}
          />
        )}
      </Modal>

      <Modal
        aberto={exclusao !== null}
        titulo="Excluir sensor"
        onFechar={() => setExclusao(null)}
      >
        {exclusao && (
          <ConfirmarExclusao
            fazendaId={fazenda.id}
            sensor={exclusao}
            onConcluir={() => {
              setExclusao(null);
              void atualizar();
            }}
            onCancelar={() => setExclusao(null)}
          />
        )}
      </Modal>
    </>
  );
}

function FormSensor({
  fazendaId,
  sensor,
  onConcluir,
}: {
  fazendaId: number;
  sensor: Sensor | null;
  onConcluir: () => void;
}) {
  const [localizacao, setLocalizacao] = useState(sensor?.localizacao ?? "");
  const salvar = useMutation({
    mutationFn: () =>
      sensor
        ? sensores.atualizar(fazendaId, sensor.id, localizacao.trim())
        : sensores.criar(fazendaId, localizacao.trim()),
    onSuccess: onConcluir,
  });

  function enviar(e: FormEvent) {
    e.preventDefault();
    salvar.mutate();
  }

  return (
    <form onSubmit={enviar}>
      <Campo rotulo="Localização" dica="Ex.: Galpão 2, baia 4">
        <input
          required
          maxLength={255}
          autoFocus
          value={localizacao}
          onChange={(e) => setLocalizacao(e.target.value)}
        />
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

function ConfirmarExclusao({
  fazendaId,
  sensor,
  onConcluir,
  onCancelar,
}: {
  fazendaId: number;
  sensor: Sensor;
  onConcluir: () => void;
  onCancelar: () => void;
}) {
  const excluir = useMutation({
    mutationFn: () => sensores.remover(fazendaId, sensor.id),
    onSuccess: onConcluir,
  });
  return (
    <div>
      <p>
        Excluir o sensor <strong>{sensor.localizacao}</strong>? Todas as
        medições, alertas e avisos dele também serão apagados. Esta ação não
        pode ser desfeita.
      </p>
      {excluir.error && <Mensagem>{excluir.error.message}</Mensagem>}
      <div className="rodape-modal">
        <button type="button" onClick={onCancelar}>
          Cancelar
        </button>
        <button
          type="button"
          className="perigo-solido"
          disabled={excluir.isPending}
          onClick={() => excluir.mutate()}
        >
          {excluir.isPending ? "Excluindo…" : "Excluir"}
        </button>
      </div>
    </div>
  );
}
