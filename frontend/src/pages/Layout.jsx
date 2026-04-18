import { Outlet, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../auth";
import { Calendar, LayoutDashboard, Car, Users, Trophy, LogOut, Wrench, Monitor } from "lucide-react";
import { Button } from "../components/ui/button";

const navItems = (tipo) => [
  { to: "/", icon: Calendar, label: "Agenda", end: true },
  { to: "/dashboard", icon: LayoutDashboard, label: "Painel" },
  ...(tipo === "admin" ? [
    { to: "/veiculos", icon: Car, label: "Veículos" },
    { to: "/usuarios", icon: Users, label: "Equipe" },
    { to: "/ranking", icon: Trophy, label: "Ranking" },
  ] : []),
];

export default function Layout() {
  const { user, logout } = useAuth();
  const nav = useNavigate();
  const items = navItems(user?.tipo);
  const doLogout = () => { logout(); nav("/login"); };

  return (
    <div className="min-h-screen md:pl-64 pb-20 md:pb-0 bg-slate-50">
      {/* Desktop sidebar */}
      <aside className="hidden md:flex fixed top-0 left-0 h-full w-64 bg-slate-900 text-white flex-col border-r border-slate-800 z-40">
        <div className="p-6 flex items-center gap-3 border-b border-slate-800">
          <div className="w-10 h-10 rounded-md bg-white text-slate-900 flex items-center justify-center"><Wrench className="w-5 h-5" /></div>
          <div><div className="font-heading font-bold">Oficina Pro</div><div className="text-xs text-slate-400">Gestão de agenda</div></div>
        </div>
        <nav className="flex-1 p-3 space-y-1">
          {items.map(i => (
            <NavLink key={i.to} to={i.to} end={i.end} data-testid={`nav-${i.label.toLowerCase()}`}
              className={({isActive}) => `flex items-center gap-3 px-4 py-3 rounded-md text-sm transition-colors ${isActive ? "bg-white text-slate-900 font-semibold" : "text-slate-300 hover:bg-slate-800"}`}>
              <i.icon className="w-5 h-5" />{i.label}
            </NavLink>
          ))}
          {user?.tipo === "admin" && (
            <a href="/tv" target="_blank" rel="noreferrer" className="flex items-center gap-3 px-4 py-3 rounded-md text-sm text-slate-300 hover:bg-slate-800" data-testid="nav-tv">
              <Monitor className="w-5 h-5" />Painel TV
            </a>
          )}
        </nav>
        <div className="p-4 border-t border-slate-800">
          <div className="text-sm mb-3"><div className="font-semibold">{user?.nome}</div><div className="text-xs text-slate-400 capitalize">{user?.tipo}</div></div>
          <Button onClick={doLogout} variant="ghost" className="w-full justify-start text-slate-300 hover:bg-slate-800 hover:text-white" data-testid="logout-btn"><LogOut className="w-4 h-4 mr-2" />Sair</Button>
        </div>
      </aside>

      {/* Mobile top bar */}
      <header className="md:hidden sticky top-0 z-40 bg-white border-b border-slate-200 px-4 h-14 flex items-center justify-between">
        <div className="flex items-center gap-2"><div className="w-8 h-8 rounded-md bg-slate-900 text-white flex items-center justify-center"><Wrench className="w-4 h-4" /></div><span className="font-heading font-bold">Oficina Pro</span></div>
        <button onClick={doLogout} className="text-slate-600 p-2" data-testid="logout-mobile"><LogOut className="w-5 h-5" /></button>
      </header>

      <main className="p-4 md:p-8 max-w-7xl mx-auto"><Outlet /></main>

      {/* Mobile bottom nav */}
      <nav className="md:hidden fixed bottom-0 left-0 w-full bg-white border-t border-slate-200 pb-safe z-50 flex justify-around items-center h-16">
        {items.map(i => (
          <NavLink key={i.to} to={i.to} end={i.end} data-testid={`bnav-${i.label.toLowerCase()}`}
            className={({isActive}) => `flex flex-col items-center gap-1 px-2 py-1 text-[11px] font-medium ${isActive ? "text-slate-900" : "text-slate-500"}`}>
            <i.icon className="w-5 h-5" />{i.label}
          </NavLink>
        ))}
      </nav>
    </div>
  );
}
