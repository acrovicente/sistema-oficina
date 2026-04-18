import { useEffect, useState } from "react";
import { api } from "../api";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from "../components/ui/dialog";
import { Plus, Search } from "lucide-react";
import { toast } from "sonner";

export default function Veiculos() {
  const [list, setList] = useState([]);
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);
  const load = () => api.get("/veiculos", { params: q ? { q } : {} }).then(r => setList(r.data));
  useEffect(() => { load(); }, [q]);
  return (
    <div className="space-y-4" data-testid="veiculos-page">
      <div className="flex items-end justify-between gap-3 flex-wrap">
        <div><h1 className="font-heading text-3xl md:text-4xl font-bold">Clientes & Veículos</h1><p className="text-sm text-slate-500 mt-1">{list.length} cadastros</p></div>
        <Button onClick={() => setOpen(true)} className="h-12 bg-slate-900 hover:bg-slate-800" data-testid="new-veiculo-btn"><Plus className="w-4 h-4 mr-2" />Novo</Button>
      </div>
      <div className="relative max-w-md"><Search className="w-4 h-4 absolute left-3 top-3.5 text-slate-400" /><Input value={q} onChange={e => setQ(e.target.value)} placeholder="Buscar por cliente, modelo ou placa" className="h-11 pl-9" data-testid="search-veiculo" /></div>
      <div className="bg-white border rounded-lg divide-y">
        {list.map(v => (
          <div key={v.id} className="p-4 flex justify-between items-center" data-testid={`veiculo-${v.id}`}>
            <div><div className="font-heading font-bold">{v.cliente_nome}</div><div className="text-sm text-slate-600">{v.modelo} · <span className="font-mono">{v.placa}</span></div></div>
            <div className="text-xs text-slate-500">{v.telefone}</div>
          </div>
        ))}
        {list.length === 0 && <div className="p-6 text-sm text-slate-400 italic text-center">Nenhum veículo</div>}
      </div>
      {open && <NewVeic onClose={() => setOpen(false)} onDone={() => { setOpen(false); load(); }} />}
    </div>
  );
}

function NewVeic({ onClose, onDone }) {
  const [f, setF] = useState({ cliente_nome: "", telefone: "", modelo: "", placa: "" });
  const save = async () => { try { await api.post("/veiculos", f); toast.success("Cadastrado"); onDone(); } catch { toast.error("Erro"); } };
  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent data-testid="new-veic-dialog">
        <DialogHeader><DialogTitle className="font-heading">Novo veículo / cliente</DialogTitle></DialogHeader>
        <div className="space-y-3">
          {["cliente_nome","telefone","modelo","placa"].map(k => (
            <div key={k}><Label className="text-xs uppercase tracking-wider">{k.replace("_"," ")}</Label><Input value={f[k]} onChange={e => setF({...f, [k]: e.target.value})} className="h-11" data-testid={`new-veic-${k}`} /></div>
          ))}
        </div>
        <DialogFooter><Button variant="outline" onClick={onClose}>Cancelar</Button><Button onClick={save} className="bg-slate-900 hover:bg-slate-800" data-testid="save-veic-btn">Salvar</Button></DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
