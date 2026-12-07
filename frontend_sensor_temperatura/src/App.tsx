import { lazy, Suspense } from "react";
import { Navigate, Outlet, Route, Routes, useLocation } from "react-router-dom";
import { useAuth } from "./auth/AuthContext";
import Layout, { ComFazenda } from "./components/Layout";
import { Carregando, Mensagem } from "./components/ui";
import Eventos from "./pages/Eventos";
import Fazendas from "./pages/Fazendas";
import Login from "./pages/Login";
import Parametros from "./pages/Parametros";
import Sensores from "./pages/Sensores";
import Usuarios from "./pages/Usuarios";

const Painel = lazy(() => import("./pages/Painel"));

function Protegida() {
  const { usuario, carregando } = useAuth();
  const local = useLocation();
  if (carregando) return <Carregando texto="Entrando…" />;
  if (!usuario) return <Navigate to="/login" replace state={{ de: local.pathname }} />;
  return <Outlet />;
}

function SoSuperadmin() {
  const { usuario } = useAuth();
  if (!usuario?.superadmin) return <Mensagem tipo="info">Área restrita ao superadmin.</Mensagem>;
  return <Outlet />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Protegida />}>
        <Route element={<Layout />}>
          <Route element={<ComFazenda />}>
            <Route
              index
              element={
                <Suspense fallback={<Carregando />}>
                  <Painel />
                </Suspense>
              }
            />
            <Route path="sensores" element={<Sensores />} />
            <Route path="alertas" element={<Eventos tipo="alertas" />} />
            <Route path="avisos" element={<Eventos tipo="avisos" />} />
            <Route path="registros" element={<Eventos tipo="periodicos" />} />
            <Route path="usuarios" element={<Usuarios />} />
          </Route>
          <Route element={<SoSuperadmin />}>
            <Route path="fazendas" element={<Fazendas />} />
          </Route>
          <Route path="parametros" element={<Parametros />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
