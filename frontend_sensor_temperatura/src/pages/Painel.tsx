import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { Link } from "react-router-dom";
import {
  CartesianGrid,
  Line,
  LineChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { eventos, parametros, sensores } from "../api/endpoints";
import type { EventoDetalhado } from "../api/types";
import {
  Cabecalho,
  Carregando,
  formatarData,
  formatarNumero,
  Mensagem,
  parseData,
  Vazio,
} from "../components/ui";
import { useFazendaAtual } from "../farm/FarmContext";

const METRICAS = {
  itu: { rotulo: "ITU", unidade: "", campo: "indice_temperatura_umidade" },
  temperatura: { rotulo: "Temperatura", unidade: " °C", campo: "temperatura" },
  umidade: { rotulo: "Umidade", unidade: " %", campo: "umidade" },
} as const;
type Metrica = keyof typeof METRICAS;

const COR = { linha: "#2e8b6a", aviso: "#d99a1c", alerta: "#d6453d" };
const RECENTES = 100;

export default function Painel() {
  const { fazenda } = useFazendaAtual();
  const id = fazenda.id;
  const pagina = { limite: RECENTES, deslocamento: 0 };

  const qSensores = useQuery({
    queryKey: ["sensores", id],
    queryFn: () => sensores.listar(id),
  });
  const qAlertas = useQuery({
    queryKey: ["painel", "alertas", id],
    queryFn: () => eventos.listar("alertas", id, pagina),
    refetchInterval: 30_000,
  });
  const qAvisos = useQuery({
    queryKey: ["painel", "avisos", id],
    queryFn: () => eventos.listar("avisos", id, pagina),
    refetchInterval: 30_000,
  });
  const qPeriodicos = useQuery({
    queryKey: ["painel", "periodicos", id],
    queryFn: () => eventos.listar("periodicos", id, pagina),
    refetchInterval: 30_000,
  });
  const qParametros = useQuery({
    queryKey: ["parametros"],
    queryFn: parametros.buscar,
    retry: false,
  });

  const historico = useMemo(() => {
    const listas = [qPeriodicos.data, qAvisos.data, qAlertas.data].filter(
      (l): l is EventoDetalhado[] => l !== undefined,
    );
    const quando = (d: EventoDetalhado) =>
      parseData(d.evento.registrado_em).getTime();
    const inicio = Math.max(
      0,
      ...listas
        .filter((l) => l.length >= RECENTES)
        .map((l) => Math.min(...l.map(quando))),
    );
    return listas.flat().filter((d) => quando(d) >= inicio);
  }, [qPeriodicos.data, qAvisos.data, qAlertas.data]);

  const nomeSensor = (sensorId: number) =>
    qSensores.data?.find((s) => s.id === sensorId)?.localizacao ??
    `Sensor ${sensorId}`;

  const contar = (q: typeof qAlertas) =>
    q.data
      ? q.data.length >= RECENTES
        ? `${RECENTES}+`
        : String(q.data.length)
      : "…";

  const ultimo = useMemo(() => {
    const lista = qPeriodicos.data ?? [];
    return [...lista].sort(
      (a, b) =>
        parseData(b.evento.registrado_em).getTime() -
        parseData(a.evento.registrado_em).getTime(),
    )[0];
  }, [qPeriodicos.data]);

  return (
    <>
      <Cabecalho titulo={fazenda.nome} descricao={fazenda.endereco} />

      <section className="cartoes" aria-label="Resumo">
        <Resumo
          titulo="Sensores"
          valor={qSensores.data ? String(qSensores.data.length) : "…"}
        />
        <Resumo
          titulo="Alertas recentes"
          valor={contar(qAlertas)}
          tom="alerta"
        />
        <Resumo titulo="Avisos recentes" valor={contar(qAvisos)} tom="aviso" />
        <Resumo
          titulo="Última leitura periódica"
          valor={
            ultimo ? `ITU ${ultimo.medicao.indice_temperatura_umidade}` : "—"
          }
          detalhe={
            ultimo
              ? `${nomeSensor(ultimo.medicao.sensor_id)} · ${formatarData(ultimo.evento.registrado_em)}`
              : undefined
          }
        />
      </section>

      <Grafico
        dados={historico}
        carregando={
          qPeriodicos.isLoading || qAvisos.isLoading || qAlertas.isLoading
        }
        erro={qPeriodicos.error ?? qAvisos.error ?? qAlertas.error}
        nomeSensor={nomeSensor}
        aviso={qParametros.data?.indice_temperatura_umidade_aviso}
        alerta={qParametros.data?.indice_temperatura_umidade_alerta}
      />

      <div className="duas-colunas">
        <Recentes
          titulo="Últimos alertas"
          q={qAlertas}
          nomeSensor={nomeSensor}
          para="/alertas"
        />
        <Recentes
          titulo="Últimos avisos"
          q={qAvisos}
          nomeSensor={nomeSensor}
          para="/avisos"
        />
      </div>
    </>
  );
}

function Resumo({
  titulo,
  valor,
  detalhe,
  tom,
}: {
  titulo: string;
  valor: string;
  detalhe?: string;
  tom?: "alerta" | "aviso";
}) {
  return (
    <div className={`resumo ${tom ?? ""}`}>
      <span>{titulo}</span>
      <strong>{valor}</strong>
      {detalhe && <small>{detalhe}</small>}
    </div>
  );
}

function Grafico({
  dados,
  carregando,
  erro,
  nomeSensor,
  aviso,
  alerta,
}: {
  dados: EventoDetalhado[] | undefined;
  carregando: boolean;
  erro: Error | null;
  nomeSensor: (id: number) => string;
  aviso?: number;
  alerta?: number;
}) {
  const [metrica, setMetrica] = useState<Metrica>("itu");
  const [escolhido, setEscolhido] = useState<number | null>(null);

  const ids = useMemo(
    () =>
      [...new Set((dados ?? []).map((d) => d.medicao.sensor_id))].sort(
        (a, b) => a - b,
      ),
    [dados],
  );
  const sensorId =
    escolhido !== null && ids.includes(escolhido)
      ? escolhido
      : (ids[0] ?? null);

  const pontos = useMemo(() => {
    const campo = METRICAS[metrica].campo;
    return (dados ?? [])
      .filter((d) => d.medicao.sensor_id === sensorId)
      .map((d) => ({
        quando: parseData(d.evento.registrado_em).getTime(),
        valor: d.medicao[campo],
      }))
      .sort((a, b) => a.quando - b.quando);
  }, [dados, metrica, sensorId]);

  const m = METRICAS[metrica];
  return (
    <section className="cartao" aria-label="Histórico">
      <div className="grafico-topo">
        <h2>Histórico de leituras</h2>
        <div className="controles">
          <div className="segmentos" role="group" aria-label="Métrica">
            {(Object.keys(METRICAS) as Metrica[]).map((k) => (
              <button
                key={k}
                type="button"
                aria-pressed={metrica === k}
                onClick={() => setMetrica(k)}
              >
                {METRICAS[k].rotulo}
              </button>
            ))}
          </div>
          {ids.length > 1 && (
            <select
              aria-label="Sensor"
              value={sensorId ?? ""}
              onChange={(e) => setEscolhido(Number(e.target.value))}
            >
              {ids.map((i) => (
                <option key={i} value={i}>
                  {nomeSensor(i)}
                </option>
              ))}
            </select>
          )}
        </div>
      </div>

      {carregando && <Carregando />}
      {erro && <Mensagem>{erro.message}</Mensagem>}
      {!carregando && !erro && pontos.length === 0 && (
        <Vazio titulo="Sem leituras ainda">
          As leituras aparecem aqui assim que os sensores começarem a enviar
          dados.
        </Vazio>
      )}
      {pontos.length > 0 && (
        <div
          className="grafico"
          role="img"
          aria-label={`Gráfico de ${m.rotulo} ao longo do tempo`}
        >
          <ResponsiveContainer width="100%" height="100%">
            <LineChart
              data={pontos}
              margin={{ top: 8, right: 16, bottom: 0, left: 0 }}
            >
              <CartesianGrid
                strokeDasharray="3 3"
                vertical={false}
                opacity={0.4}
              />
              <XAxis
                dataKey="quando"
                type="number"
                scale="time"
                domain={["dataMin", "dataMax"]}
                tick={{ dy: 20 }}
                height={40}
                tickFormatter={(t: number) =>
                  new Date(t).toLocaleString("pt-BR", {
                    day: "2-digit",
                    month: "2-digit",
                    hour: "2-digit",
                    minute: "2-digit",
                  })
                }
                minTickGap={48}
              />
              <YAxis domain={["auto", "auto"]} width={44} />
              <Tooltip
                labelFormatter={(t: number) =>
                  new Date(t).toLocaleString("pt-BR")
                }
                formatter={(v: number) => [
                  `${formatarNumero(v, metrica === "itu" ? 0 : 1)}${m.unidade}`,
                  m.rotulo,
                ]}
              />
              {metrica === "itu" && aviso !== undefined && (
                <ReferenceLine
                  ifOverflow="extendDomain"
                  y={aviso}
                  stroke={COR.aviso}
                  strokeDasharray="6 4"
                  label={{
                    value: "Aviso",
                    fill: COR.aviso,
                    position: "insideTopRight",
                  }}
                />
              )}
              {metrica === "itu" && alerta !== undefined && (
                <ReferenceLine
                  ifOverflow="extendDomain"
                  y={alerta}
                  stroke={COR.alerta}
                  strokeDasharray="6 4"
                  label={{
                    value: "Alerta",
                    fill: COR.alerta,
                    position: "insideTopRight",
                  }}
                />
              )}
              <Line
                type="monotone"
                dataKey="valor"
                stroke={COR.linha}
                strokeWidth={2}
                dot={pontos.length < 30}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}

function Recentes({
  titulo,
  q,
  nomeSensor,
  para,
}: {
  titulo: string;
  q: { data?: EventoDetalhado[]; isLoading: boolean; error: Error | null };
  nomeSensor: (id: number) => string;
  para: string;
}) {
  const lista = (q.data ?? []).slice(0, 5);
  return (
    <section className="cartao">
      <div className="grafico-topo">
        <h2>{titulo}</h2>
        <Link to={para}>Ver todos</Link>
      </div>
      {q.isLoading && <Carregando />}
      {q.error && <Mensagem>{q.error.message}</Mensagem>}
      {!q.isLoading && !q.error && lista.length === 0 && (
        <Vazio titulo="Nada por aqui" />
      )}
      <ul className="lista">
        {lista.map((d) => (
          <li key={d.evento.id}>
            <div>
              <strong>{nomeSensor(d.medicao.sensor_id)}</strong>
              <small>{formatarData(d.evento.registrado_em)}</small>
            </div>
            <span>
              {formatarNumero(d.medicao.temperatura)} °C ·{" "}
              {formatarNumero(d.medicao.umidade, 0)} % · ITU{" "}
              {d.medicao.indice_temperatura_umidade}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}
