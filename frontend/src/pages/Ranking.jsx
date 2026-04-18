import { useEffect, useState } from "react";
import { api } from "../api";
import { Trophy } from "lucide-react";

export default function Ranking() {
  const [rows, setRows] = useState([]);
  useEffect(() => { api.get("/ranking", { params: { dias: 30 } }).then(r => setRows(r.data)); }, []);
  const max = Math.max(1, ...rows.map(r => r.concluidos));
  return (
    <div className="space-y-4" data-testid="ranking-page">
      <div><h1 className="font-heading text-3xl md:text-4xl font-bold">Ranking de produtividade</h1><p className="text-sm text-slate-500 mt-1">Serviços concluídos nos últimos 30 dias</p></div>
      <div className="bg-white border rounded-lg p-4 space-y-3">
        {rows.length === 0 && <div className="text-sm text-slate-400 italic text-center py-6">Sem dados no período</div>}
        {rows.map((r, i) => (
          <div key={r.mecanico.id} className="p-4 border rounded-md" data-testid={`rank-${i}`}>
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-3">
                <div className={`w-10 h-10 rounded-full flex items-center justify-center font-heading font-bold ${i === 0 ? "bg-amber-100 text-amber-900" : "bg-slate-100 text-slate-700"}`}>{i === 0 ? <Trophy className="w-5 h-5" /> : i + 1}</div>
                <div><div className="font-heading font-bold">{r.mecanico.nome}</div><div className="text-xs text-slate-500">{r.mecanico.email}</div></div>
              </div>
              <div className="font-heading text-3xl font-bold">{r.concluidos}</div>
            </div>
            <div className="h-2 bg-slate-100 rounded-full overflow-hidden"><div className="h-full bg-slate-900" style={{ width: `${(r.concluidos / max) * 100}%` }} /></div>
          </div>
        ))}
      </div>
    </div>
  );
}
