# Arquitetura

## Fluxo De Dados

```text
TikTok LIVE ou Simulador
  -> GiftProvider
  -> NormalizedGiftEvent
  -> GiftMapper
  -> EventQueue
  -> GameService
  -> SQLite
  -> GameEvent
  -> WebSocket
  -> React + Phaser
  -> OBS
```

## Decisoes

- O TikTok nao conversa diretamente com o jogo.
- O simulador e a futura integracao real produzem o mesmo `NormalizedGiftEvent`.
- O frontend reage apenas a `GameEvent`, sem conhecer a origem.
- Regras de presente ficam centralizadas em `GiftMapper`.
- O Phaser controla o mundo 2D; o React controla rotas, admin e conexao.

## Eventos Da Fase 1

- `GIFT_RECEIVED`
- `EGG_CREATED`
- `EGG_UPDATED`
- `EGG_HATCHING`
- `EGG_HATCHED`
- `ANIMAL_CREATED`
- `ANIMAL_UPDATED`
- `ANIMAL_REMOVED`
- `XP_UPDATED`
- `LEVEL_UP`
- `RANKING_UPDATED`
- `STATE_SYNC`
- `SESSION_UPDATED`

## Backend Como Fonte Da Verdade

O hatch nao e decidido pelo frontend. O backend salva `hatch_at` no ovo e roda um loop de incubacao a cada segundo. Quando o ovo vence, o backend emite:

```text
EGG_HATCHING -> EGG_HATCHED -> ANIMAL_CREATED -> XP_UPDATED -> RANKING_UPDATED
```

Ao conectar ou reconectar no WebSocket, o cliente recebe `STATE_SYNC` com ovos ativos, animais renderizaveis e ranking atual.
- `ANIMAL_SPAWNED`

## Modelo Inicial

- `users`
- `game_sessions`
- `gift_events`
- `eggs`
- `animals`
- `discoveries`
- `game_events`

## Sistemas Configuraveis

- Presentes: `backend/app/services/gift_mapper.py`
- Raridades: `backend/app/services/rarity_service.py`
- XP/niveis: `backend/app/services/progression_service.py`
- Limites: `.env` / `.env.example`

## TikTok

`backend/app/providers/tiktok.py` e propositalmente um placeholder. A integracao real deve ser feita somente depois de pesquisar a solucao atual, seus termos, formato de payload e estabilidade.
