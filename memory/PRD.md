# PRD — Oficina Pro (Sistema de Gestão de Oficina Mecânica)

## Problema Original
Sistema completo de gestão para oficina mecânica com agendamento inteligente, timeline visual, mobile-first (Android PWA), controle por perfil (admin/mecânico), dashboard, ranking e painel TV.

## Stack (Adaptada)
- Backend: FastAPI + MongoDB (Motor) + JWT + bcrypt
- Frontend: React 19 + React Router + Shadcn/UI + Tailwind + Sonner
- Original pedido: Node + MySQL — adaptado mantendo 100% das regras.

## Personas
- Admin / Encarregado: acesso total, CRUD completo, filtros, relatórios, ranking, painel TV
- Mecânico: vê apenas sua agenda, atualiza status dos serviços

## Implementado (fev/2026)
- Auth JWT com 2 perfis (admin/mecânico), middleware por role
- Seed automático: 1 admin + 2 mecânicos + 6 serviços + 3 veículos + 3 agendamentos de hoje
- Endpoints: /auth/login, /auth/me, /usuarios, /veiculos, /servicos, /agendamentos, /dashboard, /ranking
- Regra de negócio: conflito de horário (409) para mesmo mecânico
- Timeline vertical 08h–18h em blocos de 2h com cards coloridos por status (amber/blue/emerald/rose)
- Modal de detalhes com atualização de status (4 botões grandes)
- Filtros: data, mecânico, busca por cliente/placa
- Dashboard "Control Room" com totais por status
- Ranking de produtividade (30 dias, concluídos desc)
- Painel TV (/tv) dark mode, auto-refresh 30s
- Mobile-first: bottom nav (mobile) + sidebar (desktop), touch targets 48px
- data-testid em todos elementos interativos
- Testado: 24/24 backend tests passaram

## Credenciais demo
- admin@oficina.com / admin123
- carlos@oficina.com / mec123
- joao@oficina.com / mec123

## Backlog (P1/P2)
- P1: Notificações WhatsApp automáticas
- P1: Auto-marcar como "atrasado" quando hora_fim passou sem conclusão (cron)
- P2: Multi-oficina (SaaS)
- P2: PWA install manifest + service worker
- P2: Histórico detalhado por veículo com linha do tempo
- P2: Exportar relatórios (CSV/PDF)
