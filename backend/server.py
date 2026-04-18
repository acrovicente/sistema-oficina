from fastapi import FastAPI, APIRouter, HTTPException, Depends, Header
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os, logging, uuid, jwt, bcrypt
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Literal
from datetime import datetime, timezone, date, time, timedelta

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

JWT_SECRET = os.environ.get('JWT_SECRET', 'oficina-secret-change-me-2026')
JWT_ALG = 'HS256'

app = FastAPI(title="Oficina API")
api = APIRouter(prefix="/api")

# ============= MODELS =============
class LoginIn(BaseModel):
    email: EmailStr
    senha: str

class UsuarioCreate(BaseModel):
    nome: str
    email: EmailStr
    senha: str
    tipo: Literal['admin', 'mecanico']

class UsuarioOut(BaseModel):
    id: str
    nome: str
    email: str
    tipo: str
    ativo: bool = True

class VeiculoIn(BaseModel):
    cliente_nome: str
    telefone: str
    modelo: str
    placa: str

class VeiculoOut(VeiculoIn):
    id: str

class ServicoIn(BaseModel):
    nome: str
    cor: str = "#3b82f6"

class ServicoOut(ServicoIn):
    id: str

class AgendamentoIn(BaseModel):
    veiculo_id: str
    mecanico_id: str
    servico_id: str
    descricao: str = ""
    data: str  # YYYY-MM-DD
    hora_inicio: str  # HH:MM
    hora_fim: str  # HH:MM

class AgendamentoUpdate(BaseModel):
    status: Optional[Literal['pendente', 'andamento', 'concluido', 'atrasado']] = None
    descricao: Optional[str] = None
    hora_inicio: Optional[str] = None
    hora_fim: Optional[str] = None
    servico_id: Optional[str] = None
    mecanico_id: Optional[str] = None

# ============= AUTH =============
def hash_pw(pw: str) -> str:
    return bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()

def verify_pw(pw: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(pw.encode(), hashed.encode())
    except Exception:
        return False

def create_token(user_id: str, tipo: str) -> str:
    payload = {"sub": user_id, "tipo": tipo, "exp": datetime.now(timezone.utc) + timedelta(days=7)}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALG)

async def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Token ausente")
    token = authorization.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALG])
    except jwt.PyJWTError:
        raise HTTPException(401, "Token inválido")
    user = await db.usuarios.find_one({"id": payload["sub"]}, {"_id": 0, "senha": 0})
    if not user:
        raise HTTPException(401, "Usuário não encontrado")
    return user

def require_admin(user=Depends(get_current_user)):
    if user["tipo"] != "admin":
        raise HTTPException(403, "Apenas admin")
    return user

# ============= SEED =============
@app.on_event("startup")
async def seed_data():
    if await db.usuarios.count_documents({}) == 0:
        users = [
            {"id": str(uuid.uuid4()), "nome": "Administrador", "email": "admin@oficina.com", "senha": hash_pw("admin123"), "tipo": "admin", "ativo": True, "criado_em": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "nome": "Carlos Silva", "email": "carlos@oficina.com", "senha": hash_pw("mec123"), "tipo": "mecanico", "ativo": True, "criado_em": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "nome": "João Souza", "email": "joao@oficina.com", "senha": hash_pw("mec123"), "tipo": "mecanico", "ativo": True, "criado_em": datetime.now(timezone.utc).isoformat()},
        ]
        await db.usuarios.insert_many([u.copy() for u in users])
    if await db.servicos.count_documents({}) == 0:
        servicos = [
            {"id": str(uuid.uuid4()), "nome": "Troca de Óleo", "cor": "#f59e0b"},
            {"id": str(uuid.uuid4()), "nome": "Revisão Completa", "cor": "#3b82f6"},
            {"id": str(uuid.uuid4()), "nome": "Alinhamento/Balanceamento", "cor": "#10b981"},
            {"id": str(uuid.uuid4()), "nome": "Freios", "cor": "#ef4444"},
            {"id": str(uuid.uuid4()), "nome": "Suspensão", "cor": "#8b5cf6"},
            {"id": str(uuid.uuid4()), "nome": "Elétrica", "cor": "#06b6d4"},
        ]
        await db.servicos.insert_many([s.copy() for s in servicos])
    if await db.veiculos.count_documents({}) == 0:
        veiculos = [
            {"id": str(uuid.uuid4()), "cliente_nome": "Maria Oliveira", "telefone": "(11) 99999-1234", "modelo": "VW Gol 2020", "placa": "ABC-1D23", "criado_em": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "cliente_nome": "Pedro Santos", "telefone": "(11) 98888-5678", "modelo": "Fiat Uno 2018", "placa": "XYZ-4E56", "criado_em": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "cliente_nome": "Ana Costa", "telefone": "(11) 97777-9012", "modelo": "Chevrolet Onix 2022", "placa": "QWE-7R89", "criado_em": datetime.now(timezone.utc).isoformat()},
        ]
        await db.veiculos.insert_many([v.copy() for v in veiculos])
    if await db.agendamentos.count_documents({}) == 0:
        admin = await db.usuarios.find_one({"tipo": "admin"}, {"_id": 0})
        mecanicos = await db.usuarios.find({"tipo": "mecanico"}, {"_id": 0}).to_list(10)
        veiculos = await db.veiculos.find({}, {"_id": 0}).to_list(10)
        servicos = await db.servicos.find({}, {"_id": 0}).to_list(10)
        hoje = date.today().isoformat()
        if admin and mecanicos and veiculos and servicos:
            agendamentos = [
                {"id": str(uuid.uuid4()), "veiculo_id": veiculos[0]["id"], "mecanico_id": mecanicos[0]["id"], "servico_id": servicos[0]["id"], "criado_por": admin["id"], "descricao": "Troca de óleo e filtro", "data": hoje, "hora_inicio": "08:00", "hora_fim": "10:00", "status": "andamento", "criado_em": datetime.now(timezone.utc).isoformat()},
                {"id": str(uuid.uuid4()), "veiculo_id": veiculos[1]["id"], "mecanico_id": mecanicos[0]["id"], "servico_id": servicos[3]["id"], "criado_por": admin["id"], "descricao": "Barulho no freio dianteiro", "data": hoje, "hora_inicio": "10:00", "hora_fim": "12:00", "status": "pendente", "criado_em": datetime.now(timezone.utc).isoformat()},
                {"id": str(uuid.uuid4()), "veiculo_id": veiculos[2]["id"], "mecanico_id": mecanicos[1]["id"], "servico_id": servicos[1]["id"], "criado_por": admin["id"], "descricao": "Revisão de 40.000 km", "data": hoje, "hora_inicio": "14:00", "hora_fim": "16:00", "status": "pendente", "criado_em": datetime.now(timezone.utc).isoformat()},
            ]
            await db.agendamentos.insert_many([a.copy() for a in agendamentos])

# ============= AUTH ROUTES =============
@api.post("/auth/login")
async def login(data: LoginIn):
    user = await db.usuarios.find_one({"email": data.email}, {"_id": 0})
    if not user or not verify_pw(data.senha, user["senha"]):
        raise HTTPException(401, "Credenciais inválidas")
    if not user.get("ativo", True):
        raise HTTPException(403, "Usuário inativo")
    token = create_token(user["id"], user["tipo"])
    return {"token": token, "user": {"id": user["id"], "nome": user["nome"], "email": user["email"], "tipo": user["tipo"]}}

@api.get("/auth/me")
async def me(user=Depends(get_current_user)):
    return user

# ============= USUARIOS =============
@api.get("/usuarios", response_model=List[UsuarioOut])
async def list_usuarios(user=Depends(get_current_user)):
    users = await db.usuarios.find({}, {"_id": 0, "senha": 0}).to_list(500)
    return users

@api.post("/usuarios", response_model=UsuarioOut)
async def create_usuario(data: UsuarioCreate, admin=Depends(require_admin)):
    if await db.usuarios.find_one({"email": data.email}):
        raise HTTPException(400, "Email já cadastrado")
    doc = {"id": str(uuid.uuid4()), "nome": data.nome, "email": data.email, "senha": hash_pw(data.senha), "tipo": data.tipo, "ativo": True, "criado_em": datetime.now(timezone.utc).isoformat()}
    await db.usuarios.insert_one(doc.copy())
    return {"id": doc["id"], "nome": doc["nome"], "email": doc["email"], "tipo": doc["tipo"], "ativo": True}

@api.delete("/usuarios/{uid}")
async def delete_usuario(uid: str, admin=Depends(require_admin)):
    await db.usuarios.update_one({"id": uid}, {"$set": {"ativo": False}})
    return {"ok": True}

# ============= VEICULOS =============
@api.get("/veiculos", response_model=List[VeiculoOut])
async def list_veiculos(q: Optional[str] = None, user=Depends(get_current_user)):
    filt = {}
    if q:
        filt = {"$or": [{"cliente_nome": {"$regex": q, "$options": "i"}}, {"placa": {"$regex": q, "$options": "i"}}, {"modelo": {"$regex": q, "$options": "i"}}]}
    vs = await db.veiculos.find(filt, {"_id": 0}).to_list(500)
    return vs

@api.post("/veiculos", response_model=VeiculoOut)
async def create_veiculo(data: VeiculoIn, user=Depends(get_current_user)):
    doc = data.model_dump()
    doc["id"] = str(uuid.uuid4())
    doc["criado_em"] = datetime.now(timezone.utc).isoformat()
    await db.veiculos.insert_one(doc.copy())
    return {"id": doc["id"], **data.model_dump()}

# ============= SERVICOS =============
@api.get("/servicos", response_model=List[ServicoOut])
async def list_servicos(user=Depends(get_current_user)):
    return await db.servicos.find({}, {"_id": 0}).to_list(200)

@api.post("/servicos", response_model=ServicoOut)
async def create_servico(data: ServicoIn, admin=Depends(require_admin)):
    doc = {"id": str(uuid.uuid4()), **data.model_dump()}
    await db.servicos.insert_one(doc.copy())
    return doc

# ============= AGENDAMENTOS =============
def _hm_to_min(hm: str) -> int:
    h, m = hm.split(":")
    return int(h) * 60 + int(m)

async def _conflict(mecanico_id: str, data: str, hi: str, hf: str, exclude_id: Optional[str] = None) -> bool:
    ags = await db.agendamentos.find({"mecanico_id": mecanico_id, "data": data}, {"_id": 0}).to_list(200)
    ni, nf = _hm_to_min(hi), _hm_to_min(hf)
    for a in ags:
        if exclude_id and a["id"] == exclude_id:
            continue
        ai, af = _hm_to_min(a["hora_inicio"]), _hm_to_min(a["hora_fim"])
        if ni < af and nf > ai:
            return True
    return False

async def _enrich(ag: dict) -> dict:
    veic = await db.veiculos.find_one({"id": ag["veiculo_id"]}, {"_id": 0})
    mec = await db.usuarios.find_one({"id": ag["mecanico_id"]}, {"_id": 0, "senha": 0})
    serv = await db.servicos.find_one({"id": ag["servico_id"]}, {"_id": 0})
    criador = await db.usuarios.find_one({"id": ag["criado_por"]}, {"_id": 0, "senha": 0})
    return {**ag, "veiculo": veic, "mecanico": mec, "servico": serv, "criador": criador}

@api.get("/agendamentos")
async def list_agendamentos(data: Optional[str] = None, mecanico_id: Optional[str] = None, q: Optional[str] = None, user=Depends(get_current_user)):
    filt = {}
    if data:
        filt["data"] = data
    if user["tipo"] == "mecanico":
        filt["mecanico_id"] = user["id"]
    elif mecanico_id:
        filt["mecanico_id"] = mecanico_id
    ags = await db.agendamentos.find(filt, {"_id": 0}).sort("hora_inicio", 1).to_list(500)
    enriched = [await _enrich(a) for a in ags]
    if q:
        ql = q.lower()
        enriched = [e for e in enriched if e.get("veiculo") and (ql in (e["veiculo"].get("cliente_nome", "") or "").lower() or ql in (e["veiculo"].get("placa", "") or "").lower())]
    return enriched

@api.post("/agendamentos")
async def create_agendamento(data: AgendamentoIn, user=Depends(get_current_user)):
    if await _conflict(data.mecanico_id, data.data, data.hora_inicio, data.hora_fim):
        raise HTTPException(409, "Conflito de horário para este mecânico")
    doc = {"id": str(uuid.uuid4()), **data.model_dump(), "criado_por": user["id"], "status": "pendente", "criado_em": datetime.now(timezone.utc).isoformat()}
    await db.agendamentos.insert_one(doc.copy())
    return await _enrich(doc)

@api.put("/agendamentos/{aid}")
async def update_agendamento(aid: str, data: AgendamentoUpdate, user=Depends(get_current_user)):
    ag = await db.agendamentos.find_one({"id": aid}, {"_id": 0})
    if not ag:
        raise HTTPException(404, "Agendamento não encontrado")
    if user["tipo"] == "mecanico" and ag["mecanico_id"] != user["id"]:
        raise HTTPException(403, "Sem acesso")
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items()}
    if any(k in updates for k in ("hora_inicio", "hora_fim", "mecanico_id")):
        mid = updates.get("mecanico_id", ag["mecanico_id"])
        hi = updates.get("hora_inicio", ag["hora_inicio"])
        hf = updates.get("hora_fim", ag["hora_fim"])
        if await _conflict(mid, ag["data"], hi, hf, exclude_id=aid):
            raise HTTPException(409, "Conflito de horário")
    if updates:
        await db.agendamentos.update_one({"id": aid}, {"$set": updates})
    ag2 = await db.agendamentos.find_one({"id": aid}, {"_id": 0})
    return await _enrich(ag2)

@api.delete("/agendamentos/{aid}")
async def delete_agendamento(aid: str, admin=Depends(require_admin)):
    await db.agendamentos.delete_one({"id": aid})
    return {"ok": True}

# ============= DASHBOARD / RANKING =============
@api.get("/dashboard")
async def dashboard(data: Optional[str] = None, user=Depends(get_current_user)):
    d = data or date.today().isoformat()
    filt = {"data": d}
    if user["tipo"] == "mecanico":
        filt["mecanico_id"] = user["id"]
    ags = await db.agendamentos.find(filt, {"_id": 0}).to_list(500)
    counts = {"pendente": 0, "andamento": 0, "concluido": 0, "atrasado": 0}
    for a in ags:
        counts[a["status"]] = counts.get(a["status"], 0) + 1
    return {"data": d, "total": len(ags), "por_status": counts}

@api.get("/ranking")
async def ranking(dias: int = 30, user=Depends(get_current_user)):
    since = (date.today() - timedelta(days=dias)).isoformat()
    pipeline = [
        {"$match": {"status": "concluido", "data": {"$gte": since}}},
        {"$group": {"_id": "$mecanico_id", "concluidos": {"$sum": 1}}},
        {"$sort": {"concluidos": -1}},
    ]
    res = await db.agendamentos.aggregate(pipeline).to_list(100)
    out = []
    for r in res:
        mec = await db.usuarios.find_one({"id": r["_id"]}, {"_id": 0, "senha": 0})
        if mec:
            out.append({"mecanico": mec, "concluidos": r["concluidos"]})
    return out

app.include_router(api)
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)
logging.basicConfig(level=logging.INFO)

@app.on_event("shutdown")
async def shutdown_db():
    client.close()
