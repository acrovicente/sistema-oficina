import { useEffect, useState, useMemo } from "react";
import { api } from "../api";
import { useAuth } from "../auth";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Textarea } from "../components/ui/textarea";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "../components/ui/select";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from "../components/ui/dialog";
import { Plus, Search, Clock, Phone, Car, User as UserIcon } from "lucide-react";
import { toast } from "sonner";

const BLOCKS = [["08:00","10:00"],["10:00","12:00"],["12:00","14:00"],["14:00","16:00"],["16:00","18:00"]];
const STATUS = [
  { v: "pendente", label: "Pendente" },
  { v: "andamento", label: "Em andamento" },
  { v: "concluido", label: "Concluído" },
  { v: "atrasado", label: "Atrasado" },
];

export default function Timeline() {
  const { user } = useAuth();
  const [data, setData] = useState(new Date().toISOString().slice(0,10));
  const [mecanicoId, setMecanicoId] = useState("all");
  const [q, setQ] = useState("");
  const [ags, setAgs] = useState([]);
  const [mecanicos, setMecanicos] = useState([]);
  const [veiculos, setVeiculos] = useState([]);
  const [servicos, setServicos] = useState([]);
  const [sel, setSel] = useState(null);
  const [showNew, setShowNew] = useState(false);

  const load = async () => {
    const params = { data };
    if (user.tipo === "admin" && mecanicoId !== "all") params.mecanico_id = mecanicoId;
    if (q) params.q = q;
    const { data: d } = await api.get("/agendamentos", { params });
    setAgs(d);
  };

  useEffect(() => {
    api.get("/usuarios").then(r => setMecanicos(r.data.filter(u => u.tipo === "mecanico" && u.ativo)));
    api.get("/veiculos").then(r => setVeiculos(r.data));
    api.get("/servicos").then(r => setServicos(r.data));
  }, []);
  useEffect(() => { load(); }, [data, mecanicoId, q]);

  const byBlock = useMemo(() => {
    return BLOCKS.map(([ini, fim]) => ({
      ini, fim,
      items: ags.filter(a => a.hora_inicio >= ini && a.hora_inicio < fim),
    }));
  }, [ags]);

  const updateStatus = async (id, status) => {
    try { await api.put(`/agendamentos/${id}`, { status }); toast.success("Status atualizado"); setSel(null); load(); }
    catch { toast.error("Erro ao atualizar"); }
  };

  return (
    <div className="space-y-4" data-testid="timeline-page">
      <div className="flex flex-col md:flex-row md:items-end gap-3 md:gap-4">
        <div className="flex-1">
          <h1 className="font-heading text-3xl md:text-4xl font-bold">Agenda do dia</h1>
          <p className="text-sm text-slate-500 mt-1">{user.tipo === "admin" ? "Visão completa da oficina" : "Seus serviços agendados"}</p>
        </div>
        {user.tipo === "admin" && (
          <Button onClick={() => setShowNew(true)} className="h-12 bg-slate-900 hover:bg-slate-800 text-white" data-testid="new-agendamento-btn"><Plus className="w-4 h-4 mr-2" />Novo agendamento</Button>
        )}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3 bg-white border rounded-lg p-3">
        <div>
          <Label className="text-xs uppercase tracking-wider">Data</Label>
          <Input type="date" value={data} onChange={e => setData(e.target.value)} className="h-11" data-testid="filter-date" />
        </div>
        {user.tipo === "admin" && (
          <div>
            <Label className="text-xs uppercase tracking-wider">Mecânico</Label>
            <Select value={mecanicoId} onValueChange={setMecanicoId}>
              <SelectTrigger className="h-11" data-testid="filter-mechanic"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="all">Todos</SelectItem>
                {mecanicos.map(m => <SelectItem key={m.id} value={m.id}>{m.nome}</SelectItem>)}
              </SelectContent>
            </Select>
          </div>
        )}
        <div>
          <Label className="text-xs uppercase tracking-wider">Buscar cliente/placa</Label>
          <div className="relative"><Search className="w-4 h-4 absolute left-3 top-3.5 text-slate-400" /><Input value={q} onChange={e => setQ(e.target.value)} placeholder="Nome ou placa" className="h-11 pl-9" data-testid="filter-search" /></div>
        </div>
      </div>

      <div className="bg-white border rounded-lg p-3 md:p-6">
        {byBlock.map(({ ini, fim, items }) => (
          <div key={ini} className="flex gap-3 md:gap-6 py-4 border-b last:border-b-0">
            <div className="w-16 md:w-24 shrink-0 pt-1">
              <div className="font-heading font-bold text-lg md:text-xl text-slate-900">{ini}</div>
              <div className="text-xs text-slate-400">até {fim}</div>
            </div>
            <div className="flex-1 space-y-2 min-h-[96px]">
              {items.length === 0 && <div className="text-xs text-slate-400 italic py-4">Livre</div>}
              {items.map(a => (
                <button key={a.id} onClick={() => setSel(a)} data-testid={`ag-card-${a.id}`}
                  className={`w-full text-left border-l-4 rounded-md p-3 md:p-4 transition-all hover:-translate-y-[2px] hover:shadow-md status-${a.status}`}>
                  <div className="flex items-start justify-between gap-3">
                    <div className="min-w-0 flex-1">
                      <div className="font-heading font-bold text-base md:text-lg truncate">{a.veiculo?.cliente_nome}</div>
                      <div className="text-sm text-slate-700 truncate">{a.veiculo?.modelo} · <span className="font-mono font-semibold">{a.veiculo?.placa}</span></div>
                      <div className="text-xs mt-1 text-slate-600">{a.servico?.nome}</div>
                    </div>
                    <div className="text-right shrink-0">
                      <div className="text-xs font-semibold uppercase tracking-wider">{a.status}</div>
                      <div className="text-xs text-slate-500 mt-1 flex items-center gap-1"><Clock className="w-3 h-3" />{a.hora_inicio}–{a.hora_fim}</div>
                    </div>
                  </div>
                </button>
              ))}
            </div>
          </div>
        ))}
      </div>

      <DetailDialog ag={sel} onClose={() => setSel(null)} onUpdate={updateStatus} canDelete={user.tipo === "admin"} onDelete={async (id) => { await api.delete(`/agendamentos/${id}`); toast.success("Removido"); setSel(null); load(); }} />
      {showNew && <NewDialog onClose={() => setShowNew(false)} onCreated={() => { setShowNew(false); load(); }} mecanicos={mecanicos} veiculos={veiculos} servicos={servicos} defaultDate={data} />}
    </div>
  );
}

function DetailDialog({ ag, onClose, onUpdate, canDelete, onDelete }) {
  if (!ag) return null;
  return (
    <Dialog open={!!ag} onOpenChange={onClose}>
      <DialogContent className="max-w-lg" data-testid="detail-dialog">
        <DialogHeader><DialogTitle className="font-heading text-2xl">{ag.veiculo?.cliente_nome}</DialogTitle></DialogHeader>
        <div className="space-y-3 text-sm">
          <Row icon={Phone} label="Telefone" value={ag.veiculo?.telefone} />
          <Row icon={Car} label="Veículo" value={`${ag.veiculo?.modelo} · ${ag.veiculo?.placa}`} />
          <Row icon={Clock} label="Horário" value={`${ag.data} · ${ag.hora_inicio}–${ag.hora_fim}`} />
          <Row icon={UserIcon} label="Mecânico" value={ag.mecanico?.nome} />
          <div><div className="text-xs uppercase tracking-wider text-slate-500">Serviço</div><div className="font-semibold">{ag.servico?.nome}</div></div>
          {ag.descricao && <div><div className="text-xs uppercase tracking-wider text-slate-500">Reclamação</div><div>{ag.descricao}</div></div>}
          <div className="text-xs text-slate-500 pt-2 border-t">Criado por <span className="font-semibold">{ag.criador?.nome}</span></div>
          <div>
            <div className="text-xs uppercase tracking-wider text-slate-500 mb-2">Status atual: <span className="font-bold">{ag.status}</span></div>
            <div className="grid grid-cols-2 gap-2">
              {STATUS.map(s => (
                <Button key={s.v} variant={ag.status === s.v ? "default" : "outline"} onClick={() => onUpdate(ag.id, s.v)} className="h-11" data-testid={`status-${s.v}`}>{s.label}</Button>
              ))}
            </div>
          </div>
        </div>
        {canDelete && <DialogFooter><Button variant="destructive" onClick={() => onDelete(ag.id)} data-testid="delete-ag-btn">Excluir agendamento</Button></DialogFooter>}
      </DialogContent>
    </Dialog>
  );
}

const Row = ({ icon: Icon, label, value }) => (
  <div className="flex items-start gap-3"><Icon className="w-4 h-4 text-slate-400 mt-0.5" /><div><div className="text-xs uppercase tracking-wider text-slate-500">{label}</div><div className="font-semibold">{value}</div></div></div>
);

function NewDialog({ onClose, onCreated, mecanicos, veiculos, servicos, defaultDate }) {
  const [f, setF] = useState({ veiculo_id: "", mecanico_id: "", servico_id: "", data: defaultDate, slot: "", descricao: "" });
  const [saving, setSaving] = useState(false);
  const [busyAgs, setBusyAgs] = useState([]);
  const [loadingSlots, setLoadingSlots] = useState(false);

  useEffect(() => {
    if (!f.mecanico_id || !f.data) { setBusyAgs([]); return; }
    setLoadingSlots(true);
    api.get("/agendamentos", { params: { data: f.data, mecanico_id: f.mecanico_id } })
      .then(r => setBusyAgs(r.data))
      .catch(() => setBusyAgs([]))
      .finally(() => setLoadingSlots(false));
  }, [f.mecanico_id, f.data]);

  const toMin = (hm) => { const [h, m] = hm.split(":"); return +h * 60 + +m; };
  const isBlockBusy = (ini, fim) => {
    const ni = toMin(ini), nf = toMin(fim);
    return busyAgs.some(a => { const ai = toMin(a.hora_inicio), af = toMin(a.hora_fim); return ni < af && nf > ai; });
  };
  const availableSlots = BLOCKS.map(([ini, fim]) => ({ ini, fim, busy: isBlockBusy(ini, fim) }));
  const hasMecData = f.mecanico_id && f.data;
  const freeCount = availableSlots.filter(s => !s.busy).length;

  const submit = async () => {
    if (!f.slot) { toast.error("Selecione um horário disponível"); return; }
    const [hora_inicio, hora_fim] = f.slot.split("|");
    setSaving(true);
    try { await api.post("/agendamentos", { ...f, hora_inicio, hora_fim }); toast.success("Agendamento criado"); onCreated(); }
    catch (e) { toast.error(e.response?.data?.detail || "Erro"); }
    finally { setSaving(false); }
  };

  return (
    <Dialog open onOpenChange={onClose}>
      <DialogContent className="max-w-lg max-h-[90vh] overflow-y-auto" data-testid="new-dialog">
        <DialogHeader><DialogTitle className="font-heading text-2xl">Novo agendamento</DialogTitle></DialogHeader>
        <div className="space-y-3">
          <Field label="Veículo / Cliente"><Select value={f.veiculo_id} onValueChange={v => setF({...f, veiculo_id: v})}><SelectTrigger className="h-11" data-testid="new-veiculo"><SelectValue placeholder="Selecionar" /></SelectTrigger><SelectContent>{veiculos.map(v => <SelectItem key={v.id} value={v.id}>{v.cliente_nome} · {v.placa}</SelectItem>)}</SelectContent></Select></Field>
          <Field label="Serviço"><Select value={f.servico_id} onValueChange={v => setF({...f, servico_id: v})}><SelectTrigger className="h-11" data-testid="new-servico"><SelectValue placeholder="Selecionar" /></SelectTrigger><SelectContent>{servicos.map(s => <SelectItem key={s.id} value={s.id}>{s.nome}</SelectItem>)}</SelectContent></Select></Field>
          <div className="grid grid-cols-2 gap-2">
            <Field label="Data"><Input type="date" value={f.data} onChange={e => setF({...f, data: e.target.value, slot: ""})} className="h-11" data-testid="new-data" /></Field>
            <Field label="Mecânico"><Select value={f.mecanico_id} onValueChange={v => setF({...f, mecanico_id: v, slot: ""})}><SelectTrigger className="h-11" data-testid="new-mecanico"><SelectValue placeholder="Selecionar" /></SelectTrigger><SelectContent>{mecanicos.map(m => <SelectItem key={m.id} value={m.id}>{m.nome}</SelectItem>)}</SelectContent></Select></Field>
          </div>
          <Field label={hasMecData ? `Horários disponíveis ${loadingSlots ? "(carregando...)" : `(${freeCount} livres)`}` : "Horário (escolha o mecânico e a data primeiro)"}>
            <div className="grid grid-cols-2 gap-2" data-testid="slots-grid">
              {!hasMecData && <div className="col-span-2 text-xs text-slate-400 italic p-3 border rounded-md text-center">Selecione data e mecânico acima</div>}
              {hasMecData && availableSlots.map(s => {
                const val = `${s.ini}|${s.fim}`;
                const selected = f.slot === val;
                return (
                  <button key={val} type="button" disabled={s.busy} onClick={() => setF({...f, slot: val})}
                    data-testid={`slot-${s.ini}`}
                    className={`h-12 rounded-md border text-sm font-medium transition-all ${s.busy ? "bg-slate-100 text-slate-400 border-slate-200 cursor-not-allowed line-through" : selected ? "bg-slate-900 text-white border-slate-900" : "bg-white border-slate-300 hover:border-slate-900"}`}>
                    {s.ini}–{s.fim}{s.busy && " · ocupado"}
                  </button>
                );
              })}
              {hasMecData && freeCount === 0 && !loadingSlots && <div className="col-span-2 text-xs text-rose-600 p-2 text-center">Este mecânico não tem horários livres nesta data.</div>}
            </div>
          </Field>
          <Field label="Descrição / Reclamação"><Textarea value={f.descricao} onChange={e => setF({...f, descricao: e.target.value})} data-testid="new-desc" /></Field>
        </div>
        <DialogFooter><Button variant="outline" onClick={onClose}>Cancelar</Button><Button onClick={submit} disabled={saving || !f.veiculo_id || !f.mecanico_id || !f.servico_id || !f.slot} className="bg-slate-900 hover:bg-slate-800" data-testid="save-new-btn">{saving ? "Salvando..." : "Salvar"}</Button></DialogFooter>
      </DialogContent>
    </Dialog>
  );
}

const Field = ({ label, children }) => (<div><Label className="text-xs uppercase tracking-wider mb-1 block">{label}</Label>{children}</div>);
