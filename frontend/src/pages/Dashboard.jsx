import { useEffect, useState } from "react";
import { api } from "../api";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { CheckCircle2, Clock, AlertTriangle, Loader2 } from "lucide-react";

const CARDS = [
  { k: "pendente", label: "Pendentes", icon: Clock, cls: "bg-amber-50 text-amber-900 border-amber-300" },
  { k: "andamento", label: "Em andamento", icon: Loader2, cls: "bg-blue-50 text-blue-900 border-blue-300" },
  { k: "concluido", label: "Concluídos", icon: CheckCircle2, cls: "bg-emerald-50 text-emerald-900 border-emerald-300" },
  { k: "atrasado", label: "Atrasados", icon: AlertTriangle, cls: "bg-rose-50 text-rose-900 border-rose-300" },
];

export default function Dashboard() {
  const [data, setData] = useState(new Date().toISOString().slice(0,10));
  const [d, setD] = useState(null);
  useEffect(() => { api.get("/dashboard", { params: { data } }).then(r => setD(r.data)); }, [data]);
  return (
    <div className="space-y-6" data-testid="dashboard-page">
      <div>
        <h1 className="font-heading text-3xl md:text-4xl font-bold">Painel do dia</h1>
        <p className="text-sm text-slate-500 mt-1">Visão geral dos serviços</p>
      </div>
      <div className="bg-white border rounded-lg p-3 max-w-xs">
        <Label className="text-xs uppercase tracking-wider">Data</Label>
        <Input type="date" value={data} onChange={e => setData(e.target.value)} className="h-11" data-testid="dash-date" />
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {CARDS.map(c => (
          <div key={c.k} className={`border-l-4 rounded-md p-5 ${c.cls}`} data-testid={`card-${c.k}`}>
            <div className="flex items-center justify-between"><c.icon className="w-6 h-6" /><div className="font-heading text-4xl font-bold">{d?.por_status?.[c.k] ?? "—"}</div></div>
            <div className="text-xs uppercase tracking-wider font-semibold mt-3">{c.label}</div>
          </div>
        ))}
      </div>
      <div className="bg-white border rounded-lg p-6">
        <div className="text-xs uppercase tracking-wider text-slate-500">Total do dia</div>
        <div className="font-heading text-5xl font-bold mt-2">{d?.total ?? 0}</div>
        <div className="text-sm text-slate-500 mt-1">agendamentos</div>
      </div>
    </div>
  );
}
