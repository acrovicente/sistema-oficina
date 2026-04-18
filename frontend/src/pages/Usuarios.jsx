import { useEffect, useState } from "react";
import { api } from "../api";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from "../components/ui/dialog";
import { Plus } from "lucide-react";
import { toast } from "sonner";

export default function Usuarios() {
  const [list, setList] = useState([]);
  const [open, setOpen] = useState(false);
  const load = () => api.get("/usuarios").then(r => setList(r.data));
  useEffect(() => { load(); }, []);
  return (
    <div className="space-y-4" data-testid="usuarios-page">
      <div className="flex justify-between items-end"><div><h1 className="font-heading text-3xl md:text-4xl font-bold">Equipe</h1><p className="text-sm text-slate-500 mt-1">{list.length} usuários</p></div><Button onClick={() => setOpen(true)} className="h-12 bg-slate-900 hover:bg-slate-800" data-testid="new-user-btn"><Plus className="w-4 h-4 mr-2" />Novo</Button></div>
      <div className="bg-white border rounded-lg divide-y">
        {list.map(u => (
          <div key={u.id} className="p-4 flex items-center justify-between">
            <div><div className="font-heading font-bold">{u.nome}</div><div className="text-sm text-slate-600">{u.email}</div></div>
            <div className={`text-xs uppercase tracking-wider font-bold px-3 py-1 rounded-full ${u.tipo === "admin" ? "bg-slate-900 text-white" : "bg-blue-100 text-blue-900"}`}>{u.tipo}</div>
          </div>
        ))}
      </div>
      {open && <NewUser onClose={() => setOpen(false)} onDone={() => { setOpen(false); load(); }} />}
    </div>
  );
}

function NewUser({ onClose, onDone }) {
  const [f, setF] = useState({ nome: "", email: "", senha: "", tipo: "mecanico" });
  const save = async () => { try { await api.post("/usuarios", f); toast.success("Criado"); onDone(); } catch (e) { toast.error(e.response?.data?.detail || "Erro"); } };
  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent data-testid="new-user-dialog">
        <DialogHeader><DialogTitle className="font-heading">Novo usuário</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <div><Label className="text-xs uppercase tracking-wider">Nome</Label><Input value={f.nome} onChange={e => setF({...f, nome: e.target.value})} className="h-11" data-testid="new-user-nome" /></div>
          <div><Label className="text-xs uppercase tracking-wider">Email</Label><Input type="email" value={f.email} onChange={e => setF({...f, email: e.target.value})} className="h-11" data-testid="new-user-email" /></div>
          <div><Label className="text-xs uppercase tracking-wider">Senha</Label><Input type="password" value={f.senha} onChange={e => setF({...f, senha: e.target.value})} className="h-11" data-testid="new-user-senha" /></div>
          <div><Label className="text-xs uppercase tracking-wider">Tipo</Label><Select value={f.tipo} onValueChange={v => setF({...f, tipo: v})}><SelectTrigger className="h-11" data-testid="new-user-tipo"><SelectValue /></SelectTrigger><SelectContent><SelectItem value="admin">Admin</SelectItem><SelectItem value="mecanico">Mecânico</SelectItem></SelectContent></Select></div>
        </div>
        <DialogFooter><Button variant="outline" onClick={onClose}>Cancelar</Button><Button onClick={save} className="bg-slate-900 hover:bg-slate-800" data-testid="save-user-btn">Salvar</Button></DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
