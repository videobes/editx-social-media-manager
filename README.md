<p align="center">
  <img src="public/logo-editx_Prancheta1.svg" alt="EditX Logo" width="300">
</p>

<h1 align="center">EditX Social Media Manager</h1>

<p align="center">
  <strong>O melhor gerenciador de redes sociais do Brasil 🇧🇷</strong><br>
  <em>Idealizado por VideoBeS · Desenvolvido por Manus AI</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/React-18-blue?logo=react" alt="React">
  <img src="https://img.shields.io/badge/TypeScript-5-blue?logo=typescript" alt="TypeScript">
  <img src="https://img.shields.io/badge/Vite-5-purple?logo=vite" alt="Vite">
  <img src="https://img.shields.io/badge/MUI-6-blue?logo=mui" alt="MUI">
  <img src="https://img.shields.io/badge/Flask-3-green?logo=flask" alt="Flask">
  <img src="https://img.shields.io/badge/SQLite-3-blue?logo=sqlite" alt="SQLite">
  <img src="https://img.shields.io/badge/JWT-Auth-orange" alt="JWT">
  <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
</p>

---

## ✨ Visão Geral

O **EditX Social Media Manager** é um sistema completo e profissional para gerenciamento de redes sociais, desenvolvido com as tecnologias mais modernas. Com uma interface linda e arrojada, o painel oferece uma experiência superior ao usuário, combinando design de nível mundial com funcionalidades robustas e escaláveis.

### 🎯 Diferenciais

- **Multi-usuário** — Cada usuário tem sua conta isolada com dados separados
- **8 Plataformas Sociais** — Mais completo que o mLabs
- **23 Tipos de Posts** — Específicos para cada rede social
- **Design Profissional** — Template Gogo MUI Admin + identidade EditX
- **Arquitetura Escalável** — Preparado para crescer sem limites

---

## 🌐 Plataformas Suportadas

| Plataforma | Tipos de Posts |
|---|---|
| **Instagram** | Post, Stories, Reels |
| **Facebook** | Post, Stories |
| **Twitter / X** | Tweet, Thread |
| **LinkedIn** | Post, Artigo |
| **YouTube** | Vídeo, Shorts, Post |
| **Google Meu Negócio** | Post, Evento, Oferta, Produto |
| **WhatsApp** | Status, Grupos, Lista de Transmissão |
| **WordPress** | Post, Página, Produto |

---

## 🚀 Funcionalidades

### 🔐 Autenticação Multi-Usuário
- Registro de novos usuários com email e senha
- Login seguro com JWT (JSON Web Tokens)
- Sessões persistentes com expiração configurável
- Cada usuário tem acesso apenas aos seus próprios dados

### 📅 Agendamento de Posts
- Criação de posts para múltiplas redes sociais simultaneamente
- Seleção de tipo específico por plataforma (Post, Stories, Reels, etc.)
- Agendamento com data e horário precisos
- Preview em tempo real do conteúdo
- Contador de caracteres por plataforma

### 📊 Dashboard Completo
- Métricas de seguidores, engajamento, alcance e posts
- Histórico de publicações recentes
- Posts agendados próximos
- Ações rápidas para as funções mais usadas
- Gráficos de performance por plataforma

### 🌐 Gerenciamento de Redes Sociais
- Conexão de múltiplas contas por plataforma
- Contas ilimitadas por usuário
- Gerenciamento individual de cada conexão

---

## 🛠️ Tecnologias

### Frontend
| Tecnologia | Versão | Descrição |
|---|---|---|
| React | 18 | Biblioteca de UI |
| TypeScript | 5 | Tipagem estática |
| Vite | 5 | Build tool ultrarrápido |
| Material-UI (MUI) | 6 | Componentes de UI profissionais |
| TailwindCSS | 3 | Estilização utilitária |
| React Router | 6 | Navegação SPA |
| Axios | 1 | Requisições HTTP |
| React Hook Form | 7 | Gerenciamento de formulários |
| Yup | 1 | Validação de dados |

### Backend
| Tecnologia | Versão | Descrição |
|---|---|---|
| Python | 3.11 | Linguagem de programação |
| Flask | 3 | Framework web |
| Flask-JWT-Extended | 4 | Autenticação JWT |
| Flask-CORS | 4 | Cross-Origin Resource Sharing |
| SQLite | 3 | Banco de dados |
| Werkzeug | 3 | Utilitários web |

---

## 📦 Instalação

### Pré-requisitos
- Node.js 18+
- Python 3.11+
- npm ou yarn

### 1. Clone o repositório
```bash
git clone https://github.com/videobes/editx-social-media-manager.git
cd editx-social-media-manager
```

### 2. Configure o Frontend
```bash
# Instalar dependências
npm install

# Iniciar servidor de desenvolvimento
npm run dev
```

O frontend estará disponível em `http://localhost:5173`

### 3. Configure o Backend
```bash
# Entrar na pasta do backend
cd backend

# Criar ambiente virtual (recomendado)
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate  # Windows

# Instalar dependências
pip install -r requirements.txt

# Iniciar servidor
python app.py
```

O backend estará disponível em `http://localhost:3001`

---

## ⚙️ Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Frontend
VITE_API_URL=http://localhost:3001
```

Crie um arquivo `backend/.env`:

```env
JWT_SECRET_KEY=sua-chave-secreta-super-forte-aqui
DATABASE_URL=social_media.db
```

---

## 📖 Guia de Uso

### 1. Criar uma Conta
1. Acesse o painel e clique em **"Criar Conta Gratuita"**
2. Preencha seu nome completo, email e senha
3. Clique em **"Criar Conta"**
4. Você será redirecionado automaticamente para o dashboard

### 2. Fazer Login
1. Acesse a página de login
2. Digite seu email e senha cadastrados
3. Clique em **"Entrar"**

### 3. Agendar um Post
1. No dashboard, clique em **"Criar Post"**
2. Selecione as plataformas desejadas (Instagram, Facebook, etc.)
3. Escolha o tipo de post para cada plataforma (Post, Stories, Reels...)
4. Digite o conteúdo do post no campo de texto
5. Selecione a data e horário de publicação
6. Clique em **"Agendar Post"**

### 4. Conectar Redes Sociais
1. No dashboard, clique em **"Conectar Redes"**
2. Selecione a plataforma desejada
3. Siga as instruções de autenticação OAuth
4. Repita para quantas contas quiser (ilimitado)

### 5. Ver Relatórios
1. No dashboard, clique em **"Relatórios"**
2. Visualize métricas de engajamento, alcance e crescimento
3. Filtre por plataforma, período ou tipo de post

---

## 🎨 Personalização

### Alterar Cores da Marca

As cores principais estão definidas em `src/style/theme/purple.css`:

```css
/* Cor principal EditX */
--primary: 271 94% 51%;  /* #810EF8 */
```

Para alterar, modifique o valor HSL conforme sua paleta de cores.

### Trocar a Logo

Substitua os arquivos em `public/`:
- `logo-editx_Prancheta1.svg` — Logo para fundo claro
- `logo-editx-bca_Prancheta1.svg` — Logo para fundo escuro

### Adicionar Nova Plataforma

No arquivo `src/contexts/AuthContext.tsx`, adicione a nova plataforma no array de plataformas com `id`, `name`, `icon`, `color` e `postTypes`.

---

## 📁 Estrutura do Projeto

```
editx-social-media-manager/
├── src/
│   ├── pages/
│   │   ├── auth/
│   │   │   ├── sign-in/        # Página de login
│   │   │   └── sign-up/        # Página de registro
│   │   └── app/
│   │       ├── dashboards/     # Dashboard principal
│   │       ├── applications/   # Aplicações (posts, calendário)
│   │       └── settings/       # Configurações
│   ├── contexts/
│   │   └── AuthContext.tsx     # Contexto de autenticação JWT
│   ├── components/
│   │   └── logo/               # Componente da logo EditX
│   └── style/
│       └── theme/              # Temas e cores personalizadas
├── backend/
│   ├── app.py                  # Servidor Flask com API REST
│   └── requirements.txt        # Dependências Python
├── public/
│   ├── logo-editx_Prancheta1.svg       # Logo fundo claro
│   └── logo-editx-bca_Prancheta1.svg   # Logo fundo escuro
└── package.json
```

---

## 🔒 Segurança

- **Senhas criptografadas** com Werkzeug (bcrypt)
- **JWT tokens** com expiração configurável (padrão: 24h)
- **CORS configurado** para ambientes específicos em produção
- **Validação de dados** no frontend (Yup) e backend (Flask)
- **SQL Injection** prevenido com queries parametrizadas

---

## 🚀 Deploy em Produção

### Frontend (Vercel)
```bash
npm run build
vercel deploy dist/
```

### Frontend (Netlify)
```bash
npm run build
# Faça upload da pasta dist/ no painel do Netlify
```

### Backend em VPS Ubuntu
```bash
# Instalar Gunicorn
pip install gunicorn

# Iniciar servidor de produção
gunicorn -w 4 -b 0.0.0.0:3001 app:app
```

### Configuração Nginx (Proxy Reverso)
```nginx
server {
    listen 80;
    server_name editx.videobes.com.br;

    location / {
        root /var/www/editx/dist;
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:3001;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 🗺️ Roadmap

### Versão 1.1
- [ ] Integração real com APIs das redes sociais (OAuth 2.0)
- [ ] Calendário visual de posts agendados
- [ ] Upload de imagens e vídeos
- [ ] Notificações em tempo real (WebSocket)

### Versão 1.2
- [ ] Analytics avançados com gráficos detalhados
- [ ] Relatórios exportáveis em PDF/Excel
- [ ] Sugestões de melhores horários para postar
- [ ] IA para geração de legendas automáticas

### Versão 2.0
- [ ] Planos de assinatura (Free, Pro, Business)
- [ ] Painel de super administrador
- [ ] API pública para integrações externas
- [ ] App mobile (React Native)

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

<p align="center">
  <strong>"Idealizado por VideoBeS, desenvolvido por Manus AI"</strong>
  <br><br>
  Feito com ❤️ e 💜 no Brasil 🇧🇷
  <br><br>
  <a href="https://videobes.com.br">VideoBeS Multimídia</a> ·
  <a href="https://manus.im">Manus AI</a>
</p>
