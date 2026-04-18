import "./App.css";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { Toaster } from "sonner";
import { AuthProvider, useAuth } from "./auth";
import Login from "./pages/Login";
import Layout from "./pages/Layout";
import Timeline from "./pages/Timeline";
import Dashboard from "./pages/Dashboard";
import Veiculos from "./pages/Veiculos";
import Usuarios from "./pages/Usuarios";
import Ranking from "./pages/Ranking";
import TvPanel from "./pages/TvPanel";

const Protected = ({ children }) => {
  const { user, loading } = useAuth();
  if (loading) return <div className="min-h-screen flex items-center justify-center text-slate-500">Carregando...</div>;
  if (!user) return <Navigate to="/login" replace />;
  return children;
};

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Toaster position="top-center" richColors />
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/tv" element={<TvPanel />} />
          <Route path="/" element={<Protected><Layout /></Protected>}>
            <Route index element={<Timeline />} />
            <Route path="dashboard" element={<Dashboard />} />
            <Route path="veiculos" element={<Veiculos />} />
            <Route path="usuarios" element={<Usuarios />} />
            <Route path="ranking" element={<Ranking />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
export default App;
