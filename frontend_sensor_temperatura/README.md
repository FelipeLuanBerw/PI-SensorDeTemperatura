# Monitoramento: front-end

Interface web do sistema de monitoramento de temperatura e umidade das fazendas.

React 18, TypeScript e Vite. Bibliotecas: React Router (rotas), TanStack Query (cache e requisições) e Recharts (gráficos).

## Requisitos

- Node.js 18 ou superior
- API do sistema em execução (por padrão, `http://127.0.0.1:8000`)

## Como rodar

```bash
npm install
npm run dev
```

A aplicação abre em `http://localhost:5173`.

| Comando | O que faz |
|---|---|
| `npm run dev` | servidor de desenvolvimento |
| `npm run build` | verifica os tipos e gera a versão de produção em `dist/` |
| `npm run preview` | serve a versão de produção localmente |
| `npm run typecheck` | só verifica os tipos |

## Configuração

Em desenvolvimento, o Vite encaminha as chamadas de `/api/*` para a API, removendo o prefixo `/api`. Assim não há CORS nem endereço fixo no código.

Variáveis de ambiente (arquivo `.env`, modelo em `.env.example`):

| Variável | Uso | Padrão |
|---|---|---|
| `VITE_API_PROXY` | endereço da API usado pelo proxy de desenvolvimento | `http://127.0.0.1:8000` |
| `VITE_API_URL` | endereço base da API no navegador (por exemplo, em produção) | `/api` |

Em produção há duas opções: servir o front-end e a API sob o mesmo domínio, com um proxy reverso que mapeie `/api`, ou definir `VITE_API_URL` com o endereço da API e habilitar CORS nela. A variável é lida no momento do build.

## Estrutura

```
src/
  api/          client.ts (requisições e renovação de token), endpoints.ts (uma função por rota), types.ts
  auth/         AuthContext: sessão, login e logout
  farm/         FarmContext: fazendas do usuário, fazenda selecionada e papel nela
  components/   Layout (menu lateral) e ui.tsx (modal, selos, mensagens, formatação)
  pages/        Login, Painel, Sensores, Eventos, Usuários, Fazendas, Parâmetros
  styles/       folhas de estilo (ver abaixo)
```

## Telas

| Rota | Tela | Quem acessa |
|---|---|---|
| `/login` | entrada | público |
| `/` | painel: resumo, gráfico de ITU, temperatura e umidade, últimos eventos | todos |
| `/sensores` | lista de sensores; criar, editar e excluir | todos veem; moderador edita |
| `/alertas`, `/avisos`, `/registros` | histórico paginado de cada tipo de evento | todos |
| `/usuarios` | usuários da fazenda: filtrar, adicionar, alterar papel e remover | moderador da fazenda e superadmin |
| `/fazendas` | criar, editar, desativar e reativar fazendas | superadmin |
| `/parametros` | limites de ITU e intervalo dos registros periódicos | todos veem; superadmin altera |

Os menus e botões se adaptam ao papel do usuário (superadmin, moderador ou usuário), mas isso é só conveniência: a API é quem autoriza cada ação.

Na tela de Usuários, o usuário logado não vê botões para adicionar a si mesmo à fazenda, alterar o próprio papel ou se remover; na linha dele aparece "Seu usuário". Essa restrição existe apenas na interface.

## Sessão e autenticação

- O login usa `POST /auth/login` com formulário (`username` recebe o e-mail).
- Os tokens ficam no `localStorage`, para a sessão sobreviver ao recarregar a página.
- Quando uma requisição recebe 401, o cliente chama `POST /auth/refresh` uma única vez, guarda o novo par de tokens e repete a requisição. Como o refresh token é de uso único, requisições simultâneas aguardam a mesma renovação.
- Se a renovação falhar, a sessão é encerrada e o usuário volta ao login. Depois de sair manualmente, quem entrar em seguida começa na página inicial.
- Mensagens de erro da API (campo `detail`) são exibidas na própria tela.

Os tokens no `localStorage` ficam expostos a ataques XSS. O React escapa o conteúdo por padrão e o projeto não usa `dangerouslySetInnerHTML`, mas em produção o mais seguro é a API entregar o refresh token em cookie `httpOnly`, mantendo só o access token em memória.

## Endpoints consumidos

| Método e rota | Uso |
|---|---|
| `POST /auth/login`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me` | sessão; `/auth/me` deve incluir `superadmin` |
| `GET /fazendas/minhas` | fazendas do usuário, com o papel dele em cada uma |
| `GET /fazendas`, `POST /fazendas`, `PATCH /fazendas/{id}`, `DELETE /fazendas/{id}` | gestão de fazendas (superadmin) |
| `GET /fazendas/{id}/usuarios` | membros da fazenda e o papel de cada um |
| `PUT` e `DELETE /fazendas/{id}/usuarios/{usuario_id}` | adicionar, alterar papel e remover membro |
| `GET`, `POST /sensores`, `PATCH`, `DELETE /sensores/{id}` | sensores; exigem `?fazenda_id=` |
| `GET /alertas`, `/avisos`, `/periodicos` | eventos, com `fazenda_id`, `limite` e `deslocamento` |
| `GET`, `POST /usuarios`, `PATCH /usuarios/{id}` | usuários; listar e criar exigem `?fazenda_id=` |
| `GET`, `PATCH /parametros` | limites de ITU e intervalo; o campo do intervalo é `intervalo_envio_periodico` |

Sem `/fazendas/minhas`, o front-end tenta `GET /fazendas`, que só o superadmin consegue chamar.

## Estilos

Ficam em `src/styles/` e são importados na ordem por `index.css`. A ordem importa: o que vem depois sobrescreve o que vem antes.

| Arquivo | Conteúdo |
|---|---|
| `tokens.css` | cores, raio e sombra; tema escuro conforme o sistema (`prefers-color-scheme`) |
| `base.css` | reset, tipografia e foco |
| `controles.css` | botões, campos e formulários |
| `layout.css` | grade da aplicação, menu lateral e cabeçalho de página |
| `componentes.css` | cartão, tabela, selos, mensagens, modal, filtros e paginação |
| `paginas.css` | Painel e Login |
| `responsivo.css` | media queries de tamanho de tela e de toque |
| `preferencias.css` | movimento reduzido, contraste aumentado e impressão |

Faixas de `responsivo.css` (desktop primeiro):

| Largura | Comportamento |
|---|---|
| ≤ 1000px | menu lateral mais estreito e tabelas mais compactas |
| ≤ 900px | tablet: o menu lateral vira uma gaveta aberta pelo botão Menu |
| ≤ 640px | celular: tabelas viram cartões, o modal vira folha inferior e os botões de ação ocupam a largura toda |
| ≤ 400px | celulares pequenos: cartões de resumo em uma coluna e espaços menores |

Há ainda regras para telas de toque (alvos de 44px e campos de 16px, para o iOS não dar zoom) e para celular na horizontal.

Ao criar uma tabela nova, coloque `data-label="Nome da coluna"` em cada `<td>`: é o rótulo exibido quando a tabela vira cartões no celular.
