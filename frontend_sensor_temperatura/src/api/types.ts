export type Permissao = "moderador" | "usuario";

export interface Tokens {
  access_token: string;
  refresh_token: string;
  token_type?: string;
}

export interface Usuario {
  id: number;
  nome: string;
  email: string;
  ativo: boolean;
  superadmin?: boolean;
}

export interface Fazenda {
  id: number;
  nome: string;
  endereco: string;
  ativo: boolean;
  permissao?: Permissao;
}

export interface Sensor {
  id: number;
  fazenda_id: number;
  localizacao: string;
}

export interface Medicao {
  temperatura: number;
  umidade: number;
  indice_temperatura_umidade: number;
  sensor_id: number;
}

export interface Evento {
  id: number;
  medicao_id: number;
  registrado_em: string;
}

export interface EventoDetalhado {
  evento: Evento;
  medicao: Medicao;
}

export type TipoEvento = "alertas" | "avisos" | "periodicos";

export interface Vinculo {
  id: number;
  usuario_id: number;
  fazenda_id: number;
  permissao: Permissao;
}

export interface Membro {
  usuario_id: number;
  nome: string;
  email: string;
  ativo: boolean;
  permissao: Permissao;
}

export interface Parametros {
  id: number;
  indice_temperatura_umidade_aviso: number;
  indice_temperatura_umidade_alerta: number;
  intervalo_envio_periodico?: number;
  send_interval?: number;
}

export type Pagina = {
  limite: number;
  deslocamento: number;
};
