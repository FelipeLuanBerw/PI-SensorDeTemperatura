import { useState } from "react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { useFarm } from "../farm/FarmContext";
import { Carregando, Mensagem, Vazio } from "./ui";

export default function Layout() {
  const { usuario, sair } = useAuth();
  const { fazendas, fazenda, selecionar, podeModerar } = useFarm();
  const [menuAberto, setMenuAberto] = useState(false);
  const navegar = useNavigate();
  const fechar = () => setMenuAberto(false);

  const itens: { para: string; rotulo: string; visivel?: boolean; fim?: boolean }[] = [
    { para: "/", rotulo: "Painel", fim: true },
    { para: "/sensores", rotulo: "Sensores" },
    { para: "/alertas", rotulo: "Alertas" },
    { para: "/avisos", rotulo: "Avisos" },
    { para: "/registros", rotulo: "Registros periódicos" },
    { para: "/usuarios", rotulo: "Usuários", visivel: podeModerar },
    { para: "/fazendas", rotulo: "Fazendas", visivel: usuario?.superadmin },
    { para: "/parametros", rotulo: "Parâmetros" },
  ];

  return (
    <div className="app">
      <header className="topo">
        <button
          type="button"
          className="menu-botao"
          aria-expanded={menuAberto}
          aria-controls="navegacao"
          onClick={() => setMenuAberto((v) => !v)}
        >
          Menu
        </button>
        <strong>Monitoramento</strong>
      </header>

      <aside id="navegacao" className={menuAberto ? "lateral aberta" : "lateral"}>
        <div className="marca">
          <strong>Monitoramento</strong>
          <span>Temperatura e umidade</span>
        </div>

        <label className="campo seletor">
          <span>Fazenda</span>
          <select
            value={fazenda?.id ?? ""}
            onChange={(e) => selecionar(Number(e.target.value))}
            disabled={fazendas.length === 0}
          >
            {fazendas.length === 0 && <option value="">Nenhuma</option>}
            {fazendas.map((f) => (
              <option key={f.id} value={f.id}>
                {f.nome}
              </option>
            ))}
          </select>
        </label>

        <nav aria-label="Principal">
          {itens
            .filter((i) => i.visivel !== false)
            .map((i) => (
              <NavLink key={i.para} to={i.para} end={i.fim} onClick={fechar}>
                {i.rotulo}
              </NavLink>
            ))}
        </nav>

        <div className="usuario">
          <div>
            <strong>{usuario?.nome}</strong>
            <span>{usuario?.email}</span>
          </div>
          <button
            type="button"
            onClick={() => {
              navegar("/login", { replace: true });
              void sair();
            }}
          >
            Sair
          </button>
        </div>
      </aside>

      <main>
        <Outlet />
      </main>
    </div>
  );
}

export function ComFazenda() {
  const { fazenda, carregando, erro } = useFarm();
  if (carregando) return <Carregando />;
  if (erro) {
    return (
      <Mensagem>
        Não foi possível carregar suas fazendas: {erro.message}. Se você não é superadmin, o backend
        precisa da rota <code>/fazendas/minhas</code> (veja o README).
      </Mensagem>
    );
  }
  if (!fazenda) {
    return (
      <Vazio titulo="Você ainda não está vinculado a nenhuma fazenda">
        Peça a um moderador ou ao superadmin para vincular seu usuário.
      </Vazio>
    );
  }
  return <Outlet />;
}
