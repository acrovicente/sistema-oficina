import { useState } from "react";
import { useNavigate, Navigate } from "react-router-dom";
import { useAuth } from "../auth";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { toast } from "sonner";
import { Wrench } from "lucide-react";

export default function Login() {
  const { login, user } = useAuth();
  const nav = useNavigate();
  const [email, setEmail] = useState("admin@oficina.com");
  const [senha, setSenha] = useState("admin123");
  const [loading, setLoading] = useState(false);

  if (user) return <Navigate to="/" replace />;

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try { await login(email, senha); toast.success("Bem-vindo!"); nav("/"); }
    catch { toast.error("Credenciais inválidas"); }
    finally { setLoading(false); }
  };

  return (
    <div className="min-h-screen flex" data-testid="login-page">
      <div className="hidden md:block md:w-1/2 relative">
        <img src="https://images.unsplash.com/photo-1619642751034-765dfdf7c58e?auto=format&fit=crop&q=80&w=2000" alt="" className="absolute inset-0 w-full h-full object-cover" />
        <div className="absolute inset-0 bg-slate-900/70" />
        <div className="relative z-10 p-12 flex flex-col justify-end h-full text-white">
          <div className="inline-flex items-center gap-3 bg-white/10 backdrop-blur px-4 py-2 rounded-full w-fit mb-6"><Wrench className="w-4 h-4" /><span className="text-xs uppercase tracking-widest">Oficina Pro</span></div>
          <h1 className="font-heading text-5xl font-bold leading-tight">Gestão total da sua oficina.</h1>
          <p className="mt-4 text-slate-200 max-w-md">Agenda inteligente, produtividade da equipe e histórico completo na palma da mão.</p>
        </div>
      </div>
      <div className="flex-1 flex items-center justify-center p-6 bg-white">
        <form onSubmit={submit} className="w-full max-w-sm space-y-6" data-testid="login-form">
          <div>
            <div className="inline-flex items-center gap-2 mb-2"><div className="w-9 h-9 rounded-md bg-slate-900 text-white flex items-center justify-center"><Wrench className="w-5 h-5" /></div><span className="font-heading font-bold text-lg">Oficina Pro</span></div>
            <h2 className="font-heading text-3xl font-bold">Entrar</h2>
            <p className="text-sm text-slate-500 mt-1">Use suas credenciais da oficina.</p>
          </div>
          <div className="space-y-2">
            <Label htmlFor="email">Email</Label>
            <Input id="email" type="email" value={email} onChange={e => setEmail(e.target.value)} required className="h-12" data-testid="login-email" />
          </div>
          <div className="space-y-2">
            <Label htmlFor="senha">Senha</Label>
            <Input id="senha" type="password" value={senha} onChange={e => setSenha(e.target.value)} required className="h-12" data-testid="login-senha" />
          </div>
          <Button type="submit" disabled={loading} className="w-full h-12 bg-slate-900 hover:bg-slate-800 text-white" data-testid="login-submit-button">{loading ? "Entrando..." : "Entrar"}</Button>
          <div className="text-xs text-slate-500 border-t pt-4">
            <p className="font-semibold mb-1">Contas demo:</p>
            <p>admin@oficina.com / admin123</p>
            <p>carlos@oficina.com / mec123</p>
          </div>
        </form>
      </div>
    </div>
  );
}
