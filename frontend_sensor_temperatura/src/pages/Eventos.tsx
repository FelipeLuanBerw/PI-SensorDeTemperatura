import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { eventos, parametros, sensores } from "../api/endpoints";
import type { TipoEvento } from "../api/types";
import {
  Cabecalho,
  Carregando,
  formatarData,
  formatarNumero,
  Mensagem,
  nivelDoItu,
  Paginacao,
  Selo,
  Vazio,
} from "../components/ui";
import type { Nivel } from "../components/ui";
import { useFazendaAtual } from "../farm/FarmContext";

const TAMANHO = 20;

const TEXTOS: Record<TipoEvento, { titulo: string; descricao: string; vazio: string; nivel?: Nivel }> = {
  alertas: {
    titulo: "Alertas",
    descricao: "Leituras em que o ITU atingiu o limite de alerta.",
    vazio: "Nenhum alerta registrado.",
    nivel: "alerta",
  },
  avisos: {
    titulo: "Avisos",
    descricao: "Leituras em que o ITU atingiu o limite de aviso.",
    vazio: "Nenhum aviso registrado.",
    nivel: "aviso",
  },
  periodicos: {
    titulo: "Registros periódicos",
    descricao: "Leituras normais, gravadas no intervalo configurado.",
    vazio: "Nenhum registro periódico ainda.",
  },
};

export default function Eventos({ tipo }: { tipo: TipoEvento }) {
  const { fazenda } = useFazendaAtual();
  const texto = TEXTOS[tipo];
  const [pagina, setPagina] = useState(0);
  useEffect(() => setPagina(0), [tipo, fazenda.id]);

  const q = useQuery({
    queryKey: ["eventos", tipo, fazenda.id, pagina],
    queryFn: () => eventos.listar(tipo, fazenda.id, { limite: TAMANHO, deslocamento: pagina * TAMANHO }),
    placeholderData: keepPreviousData,
    refetchInterval: 30_000,
  });
  const qSensores = useQuery({
    queryKey: ["sensores", fazenda.id],
    queryFn: () => sensores.listar(fazenda.id),
  });
  const qParametros = useQuery({ queryKey: ["parametros"], queryFn: parametros.buscar, retry: false });

  const nomeSensor = (id: number) =>
    qSensores.data?.find((s) => s.id === id)?.localizacao ?? `Sensor ${id}`;

  const lista = q.data ?? [];
  return (
    <>
      <Cabecalho titulo={texto.titulo} descricao={texto.descricao} />
      {q.isLoading && <Carregando />}
      {q.error && <Mensagem>{q.error.message}</Mensagem>}
      {!q.isLoading && !q.error && lista.length === 0 && <Vazio titulo={texto.vazio} />}
      {lista.length > 0 && (
        <div className="tabela-rolagem">
          <table>
            <thead>
              <tr>
                <th>Data e hora</th>
                <th>Sensor</th>
                <th className="num">Temperatura</th>
                <th className="num">Umidade</th>
                <th className="num">ITU</th>
                <th>Situação</th>
              </tr>
            </thead>
            <tbody>
              {lista.map(({ evento, medicao }) => (
                <tr key={evento.id}>
                  <td data-label="Data e hora">{formatarData(evento.registrado_em)}</td>
                  <td data-label="Sensor">{nomeSensor(medicao.sensor_id)}</td>
                  <td className="num" data-label="Temperatura">{formatarNumero(medicao.temperatura)} °C</td>
                  <td className="num" data-label="Umidade">{formatarNumero(medicao.umidade, 0)} %</td>
                  <td className="num" data-label="ITU">{medicao.indice_temperatura_umidade}</td>
                  <td data-label="Situação">
                    <Selo
                      nivel={
                        texto.nivel ??
                        nivelDoItu(
                          medicao.indice_temperatura_umidade,
                          qParametros.data?.indice_temperatura_umidade_aviso,
                          qParametros.data?.indice_temperatura_umidade_alerta,
                        )
                      }
                    />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {(pagina > 0 || lista.length >= TAMANHO) && (
        <Paginacao pagina={pagina} tamanho={TAMANHO} recebidos={lista.length} onMudar={setPagina} />
      )}
    </>
  );
}
