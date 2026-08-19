# Galinheiro da Live

Experiencia 2D interativa para TikTok LIVE, feita para rodar no OBS via Browser Source.

O projeto agora cobre as fases 1 a 7 em uma base funcional:

```text
Admin Simulador -> FastAPI -> GiftMapper -> Event Queue -> Game Service -> SQLite -> WebSocket -> React + Phaser -> /live
```

## O Que Ja Existe

- Backend FastAPI modular.
- Simulador de presentes em `/admin`.
- `GiftMapper` configuravel com Rose, Dino e Galaxy.
- Persistencia em SQLite com migracao leve para preservar dados locais.
- Eventos WebSocket tipados.
- Tela `/live` 16:9 com fazenda 2D em Phaser, pronta para OBS.
- Ovos persistentes com estados `CREATED`, `INCUBATING`, `HATCHING`, `HATCHED`, `REMOVED`.
- Incubacao e hatch controlados pelo backend.
- Reconexao WebSocket e `STATE_SYNC` ao conectar.
- Animais persistentes com posicao, movimento, dono, raridade, nivel e XP.
- Sistema configuravel de raridades: `COMMON`, `UNCOMMON`, `RARE`, `EPIC`, `LEGENDARY`.
- Modo debug para forcar raridade no admin.
- Efeitos visuais para Rose, Dino e Galaxy.
- XP, niveis, descobertas, colecao inicial e rankings.
- Dashboard admin com usuarios, ovos, animais, rankings, presentes, raridades e event log.
- Placeholder isolado para `TikTokEventProvider`, sem inventar API do TikTok.

## Estrutura

```text
backend/
  app/
    api/
    core/
    database/
    events/
    models/
    providers/
    schemas/
    services/
frontend/
  src/
    game/
    hooks/
    pages/
    services/
    types/
```

## Backend

Instale as dependencias:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Execute:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Endpoints principais:

- `GET http://localhost:8000/health`
- `GET http://localhost:8000/admin/state`
- `POST http://localhost:8000/simulation/gift`
- `WS ws://localhost:8000/ws/live`

## Frontend

Instale as dependencias:

```bash
cd frontend
npm install
```

Execute:

```bash
npm run dev
```

Rotas:

- `http://localhost:3000/admin`
- `http://localhost:3000/live`

## Como Testar A Rosa

1. Abra o backend na porta `8000`.
2. Abra o frontend na porta `3000`.
3. Acesse `http://localhost:3000/live` em uma aba.
4. Acesse `http://localhost:3000/admin` em outra aba.
5. No admin, envie:
   - usuario: `joao`
   - nome exibido: `Joao`
   - presente: `Rose`
   - quantidade: `1`
6. A tela `/live` deve exibir notificacao, petalas, ovo incubando com contagem e, apos o hatch backend, pintinho com o nome do usuario.

## Como Testar Dino E Galaxy

No `/admin`, use os botoes:

- `Simular Dino`: gera efeito de impacto, pegadas e ovo raro/epico.
- `Simular Galaxy`: escurece a tela, mostra estrelas e gera ovo lendario.
- `Forcar hatch`: acelera ovos ativos para validar nascimento sem esperar.

Use `Forcar raridade` para testar comum, incomum, raro, epico e lendario.

## Ovos E Animais Por Moedas

A regra atual e `EXACT_ONLY`: apenas valores exatos da tabela geram nascimento.

```text
1     -> Galinha          -> Ovo comum
5     -> Pintinho raro    -> Ovo pintadinho
10    -> Pato             -> Ovo azul
20    -> Peru             -> Ovo grande
50    -> Pavao            -> Ovo brilhante
100   -> Coruja           -> Ovo lunar
200   -> Aguia            -> Ovo dourado
500   -> Jacare           -> Ovo rachado verde
1000  -> Dinossauro       -> Ovo jurassico
2000  -> Unicornio        -> Ovo arco-iris
5000  -> Dragao           -> Ovo de fogo
10000 -> Dragao Lendario  -> Ovo lendario
```

Valores fora da tabela, como `25`, nao criam animal automaticamente. Isso evita inventar regra sem decisao de produto.

## Assets Oficiais

Quando as imagens estiverem prontas, coloque os PNGs aqui:

```text
frontend/public/assets/animals/
frontend/public/assets/eggs/
```

Nomes esperados:

```text
animals/chicken.png
animals/chick.png
animals/duck.png
animals/turkey.png
animals/peacock.png
animals/owl.png
animals/eagle.png
animals/alligator.png
animals/dinosaur.png
animals/unicorn.png
animals/dragon.png
animals/legendary-dragon.png

eggs/common.png
eggs/spotted.png
eggs/blue.png
eggs/large.png
eggs/shiny.png
eggs/lunar.png
eggs/golden.png
eggs/cracked-green.png
eggs/jurassic.png
eggs/rainbow.png
eggs/fire.png
eggs/legendary.png
```

## OBS

No OBS Studio:

1. Adicione uma fonte `Browser`.
2. Use a URL `http://localhost:3000/live`.
3. Configure largura `1920` e altura `1080`.

## Testes

```bash
cd backend
pytest
```

Teste de carga local:

```bash
cd backend
python scripts/load_test.py 1000
```

Build frontend:

```bash
cd frontend
npm run build
```

## Proximas Fases

1. Pesquisar integracao TikTok LIVE atual e preencher `TikTokEventProvider`.
2. Adicionar autenticacao no admin antes de uso em producao.
3. Trocar primitives do Phaser por sprites/atlases finais.
4. Adicionar code splitting para reduzir o bundle inicial do Phaser.
