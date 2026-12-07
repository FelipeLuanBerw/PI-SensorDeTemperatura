import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import type { FormEvent } from "react";
import { intervaloDe, parametros } from "../api/endpoints";
import type { Parametros as ParametrosDados } from "../api/types";
import { useAuth } from "../auth/AuthContext";
import { Cabecalho, Campo, Carregando, Mensagem } from "../components/ui";

export default function Parametros() {
  const q = useQuery({
    queryKey: ["parametros"],
    queryFn: parametros.buscar,
    retry: false,
  });
  return (
    <>
      <Cabecalho
        titulo="Parâmetros"
        descricao="Limites de ITU e intervalo dos registros periódicos. Valem para todas as fazendas."
      />
      {q.isLoading && <Carregando />}
      {q.error && <Mensagem>{q.error.message}</Mensagem>}
      {q.data && <Formulario dados={q.data} />}
    </>
  );
}

function Formulario({ dados }: { dados: ParametrosDados }) {
  const { usuario } = useAuth();
  const cache = useQueryClient();
  const editavel = Boolean(usuario?.superadmin);
  const [aviso, setAviso] = useState(
    String(dados.indice_temperatura_umidade_aviso),
  );
  const [alerta, setAlerta] = useState(
    String(dados.indice_temperatura_umidade_alerta),
  );
  const [intervalo, setIntervalo] = useState(String(intervaloDe(dados)));
  const [salvo, setSalvo] = useState(false);

  const invalido = Number(aviso) >= Number(alerta);
  const salvar = useMutation({
    mutationFn: () =>
      parametros.atualizar({
        aviso: Number(aviso),
        alerta: Number(alerta),
        intervalo: Number(intervalo),
      }),
    onSuccess: (novo) => {
      cache.setQueryData(["parametros"], novo);
      setSalvo(true);
    },
  });

  function enviar(e: FormEvent) {
    e.preventDefault();
    setSalvo(false);
    if (!invalido) salvar.mutate();
  }

  return (
    <form onSubmit={enviar} className="cartao formulario-estreito">
      <fieldset disabled={!editavel || salvar.isPending}>
        <Campo
          rotulo="Limite de aviso (ITU)"
          dica="A partir deste ITU a leitura gera um aviso."
        >
          <input
            type="number"
            min={1}
            step={1}
            required
            value={aviso}
            onChange={(e) => {
              setAviso(e.target.value);
              setSalvo(false);
            }}
          />
        </Campo>
        <Campo
          rotulo="Limite de alerta (ITU)"
          dica="A partir deste ITU a leitura gera um alerta."
        >
          <input
            type="number"
            min={1}
            step={1}
            required
            value={alerta}
            onChange={(e) => {
              setAlerta(e.target.value);
              setSalvo(false);
            }}
          />
        </Campo>
        <Campo rotulo="Intervalo dos registros periódicos (horas)">
          <input
            type="number"
            min={1}
            step={1}
            required
            value={intervalo}
            onChange={(e) => {
              setIntervalo(e.target.value);
              setSalvo(false);
            }}
          />
        </Campo>
      </fieldset>
      {invalido && (
        <Mensagem>O limite de aviso deve ser menor que o de alerta.</Mensagem>
      )}
      {salvar.error && <Mensagem>{salvar.error.message}</Mensagem>}
      {salvo && <Mensagem tipo="ok">Parâmetros salvos.</Mensagem>}
      {editavel ? (
        <button
          type="submit"
          className="primario"
          disabled={salvar.isPending || invalido}
        >
          {salvar.isPending ? "Salvando…" : "Salvar"}
        </button>
      ) : (
        <Mensagem tipo="info">
          Somente o superadmin altera os parâmetros.
        </Mensagem>
      )}
    </form>
  );
}
