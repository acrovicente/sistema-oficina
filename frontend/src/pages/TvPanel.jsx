import { useEffect, useState } from "react";
import { api } from "../api";
import { Wrench } from "lucide-react";

export default function TvPanel() {
  const [ags, setAgs] = useState([]);
  const [now, setNow] = useState(new Date());
  const today = new Date().toISOString().slice(0,10);

  const load = async () => {
    const token = localStorage.getItem("token");
    if (!token) return;
    try { const { data } = await api.get("/agendamentos", { params: { data: today } }); setAgs(data); } catch {}
  };
  useEffect(() => { load(); const i = setInterval(() => { load(); setNow(new Date()); }, 30000); return () => clearInterval(i); }, []);

  return (
    <div className="min-h-screen bg-slate-950 text-white p-8" data-testid="tv-panel">
      <header className="flex items-center justify-between mb-8">
        <div className="flex items-center gap-4"><div className="w-14 h-14 rounded-lg bg-white text-slate-900 flex items-center justify-center"><Wrench className="w-7 h-7" /></div><div><div className="font-heading text-4xl font-bold">Oficina Pro</div><div className="text-slate-400 text-sm uppercase tracking-widest">Agenda do dia</div></div></div>
        <div className="text-right"><div className="font-heading text-6xl font-bold tabular-nums">{now.toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}</div><div className="text-slate-400">{now.toLocaleDateString("pt-BR", { weekday: "long", day: "numeric", month: "long" })}</div></div>
      </header>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {ags.map(a => (
          <div key={a.id} className={`rounded-lg p-6 border-l-8 bg-slate-900 border-${a.status === "pendente" ? "amber" : a.status === "andamento" ? "blue" : a.status === "concluido" ? "emerald" : "rose"}-500`}>
            <div className="flex items-center justify-between mb-3"><div className="font-heading text-5xl font-bold tabular-nums">{a.hora_inicio}</div><div className="text-xs uppercase tracking-widest font-bold px-3 py-1 rounded-full bg-white/10">{a.status}</div></div>
            <div className="font-heading text-3xl font-bold">{a.veiculo?.cliente_nome}</div>
            <div className="text-xl text-slate-300 mt-1">{a.veiculo?.modelo} · <span className="font-mono">{a.veiculo?.placa}</span></div>
            <div className="text-lg text-slate-400 mt-2">{a.servico?.nome} · {a.mecanico?.nome}</div>
          </div>
        ))}
        {ags.length === 0 && <div className="col-span-full text-center py-20 text-slate-500 text-2xl">Nenhum agendamento hoje</div>}
      </div>
    </div>
  );
}
