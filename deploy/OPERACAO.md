# Operação do EditX

## Instalação e atualização

O checkout fica em `/opt/videobes/editx`. A recuperação usa Ubuntu, Apache, Docker Compose, Python 3.12, SQLite e Node 22 (22.16.0 em .nvmrc, teste local em 22.22.1). Instale `apache2 docker.io docker-compose-v2 certbot python3-certbot-apache` pelos repositórios do Ubuntu. Em um servidor novo, crie `/opt/videobes/config` com modo 0700 e `editx.env` com modo 0600. Gere o valor de `EDITX_JWT_SECRET` com `openssl rand -hex 48`, mantenha `EDITX_ALLOW_REGISTRATION=false` e preserve a chave nas próximas implantações.

1. Confira a branch, o estado do Git e o diff da revisão a implantar.
2. Execute um backup antes de atualizar uma instância existente.
3. Execute `HUSKY=0 npm ci --no-audit --no-fund`, depois `VITE_MUIX_LICENSE_KEY= npm run build` para a prévia interna. Uma eventual chave comercial do frontend deve ser aprovada pelo titular, pois variáveis Vite são incorporadas aos arquivos públicos. A auditoria npm de produção após atualização reportou cinco alertas baixos e nove moderados. As versões testadas de Python estão fixadas em `backend/requirements.txt`.
4. Execute `docker compose up --build -d --wait`. A API usa 127.0.0.1:3001 e o volume `videobes-editx_database`.
5. Habilite `proxy proxy_http headers` no Apache e instale `deploy/apache-preview.conf` como `/etc/apache2/sites-available/editx-preview.conf`. Habilite o site, valide com `apache2ctl configtest` e recarregue o Apache.
6. Confirme `curl -fsS http://127.0.0.1:8080/api/health` e `curl -fsS http://127.0.0.1:8080/auth/sign-in`. Use `ssh -N -L 8080:127.0.0.1:8080 root@162.35.53.109` e abra `http://127.0.0.1:8080` para a prévia. Cockpit usa o mesmo padrão de túnel na porta 9090 e HTTPS.
7. Para HTTPS, instale `deploy/apache-http.conf` como `editx.conf` e crie `/var/www/editx-acme/.well-known/acme-challenge`. Habilite o site e `ssl`. Emita o certificado com Certbot no modo webroot em `/var/www/editx-acme`. Instale `deploy/apache-https.conf` como `editx-le-ssl.conf` e habilite. Instale `deploy/reload-apache-after-renewal` em `/etc/letsencrypt/renewal-hooks/deploy/editx-apache` com modo 0755. Valide Apache e execute `certbot renew --cert-name editx.videobes.com --dry-run --run-deploy-hooks`. O cadastro HTTP segue fechado.

O operador do servidor pode provisionar uma conta de prévia com `docker compose exec api flask --app app create-user`. O comando solicita endereço, nome e senha com entrada oculta. O cadastro HTTP permanece desabilitado no ambiente permanente.

## Backup e recuperação

`systemctl start editx-backup.service` gera um arquivo restrito em `/opt/videobes/backups/editx`. Instale as duas unidades de `deploy/` em `/etc/systemd/system`, rode `systemctl daemon-reload` e habilite `editx-backup.timer`. A execução diária ocorre às 03h30 em São Paulo. O backup inclui uma cópia consistente do SQLite, que também contém templates e fontes do Edit Art, os demais arquivos do volume, as configurações e a revisão de código. O destino de cópias externas ainda precisa ser definido. Configure `EDITX_OFFSITE_MOUNT` em `/opt/videobes/config/editx-backup.env` quando houver um armazenamento externo montado, privado e criptografado. O script confirma a montagem e verifica a cópia byte a byte antes de torná-la visível com o nome definitivo. Configure a retenção externa no destino. O arquivo contém material de recuperação sensível.

1. Em um diretório privado e vazio, extraia um arquivo de backup confiável com `tar -xzf`. Execute `sha256sum -c SHA256SUMS` e confira a revisão em `revision`.
2. Verifique `database.db` com `PRAGMA integrity_check` e `PRAGMA foreign_key_check`. Inspecione `tar -tf data.tar` e `tar -tzf config.tar.gz`.
3. Em ambiente isolado, obtenha a revisão no Git, crie um volume separado e extraia os arquivos de `data.tar`. Copie `database.db` como `social_media.db`, dando ao UID/GID 10001 acesso ao volume e ao banco. Ajuste `EDITX_RUNTIME_ENV` e `EDITX_API_PORT` para os recursos de teste e use outro nome de projeto Compose.
4. Suba a API no ambiente isolado, confirme o healthcheck e valide registros conhecidos. Em recuperação real, pare a instância antes de substituir arquivos do volume e preserve uma cópia do estado anterior para reversão. Após restaurar as configurações e testar o Apache, valide o login e as rotas autenticadas.

## Estado funcional e integrações

O backend original oferece cadastro, login, token, perfil, CRUD de metadados de contas, armazenamento de agendamentos e parte dos indicadores. O dashboard do template e algumas métricas têm dados de demonstração. O agendamento gravado no banco ainda não executa publicação. As telas de cadastro com confirmação e recuperação agora usam tokens de uso único. SMTP de produção ainda precisa ser configurado. O isolamento atual usa o ID do usuário e ainda precisa de empresas, marcas e permissões. O README original declara MIT e referencia um arquivo ausente. O lockfile traz dependências MIT, ISC, BSD, MPL, Apache e OFL, além de pacotes sem licença informada no metadado do lockfile. Os pacotes MUI X Pro/Premium 8.8.0 apontam para os arquivos de licença próprios. Confirme os direitos do Gogo e dos pacotes comerciais MUI X antes da distribuição. A configuração antiga do frontend tinha dois campos Vite versionados e foi substituída por um exemplo.

O Edit Art permite salvar e excluir templates por usuário, carregar um fundo PNG/JPEG e uma fonte, controlar dimensões, guardar posição, alinhamento, margem e tamanho do texto e exportar o resultado em PNG. As opções manuais de idioma ficam no menu do usuário. O Edit Art está traduzido em inglês, português brasileiro e espanhol. As áreas legadas usam suas traduções existentes com fallback em inglês.

O endpoint autenticado `POST /api/sympla/theatre/drafts` aceita `original_id`, `title`, `release`, `starts_at` ISO 8601 com fuso, `ticket_url` e `image_url`. Persiste a revisão por usuário e evento e devolve o plano da arte, estrutura WordPress em rascunho e as cinco datas de campanha. A agenda Bileto contém um iframe público que respondeu 403 ao servidor. O monitor suporta IDs de eventos explicitamente autorizados no [Sympla Public API](https://developers.sympla.com.br/docs). Ele registra revisões e cancelamentos, com logs no journal. A descoberta de eventos por agenda e a ligação automática com a arte continuam pendentes.

Para habilitar o monitor, instale `deploy/editx-sympla.service` e `deploy/editx-sympla.timer`. Crie `/opt/videobes/config/sympla-monitor.json` em modo 0600 com `user_id` numérico do usuário local, `token` de produtor e `event_ids` autorizados. Confirme antes que a conta cobre os eventos Bileto. Rode `systemctl daemon-reload`, valide uma execução manual e só então habilite o timer. Use um drop-in do timer para ajustar a frequência. O monitor não publica conteúdo.

O adaptador `backend/wordpress_draft.py` monta a solicitação local por padrão. A opção explícita `--submit-draft --media-id ID` é para uso por operador autorizado, com `EDITX_WP_USER` e `EDITX_WP_APP_PASSWORD` fornecidos por configuração restrita. É necessário anexar previamente o PNG correto no WordPress e informar seu ID. A operação usa [Application Passwords](https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/) e verifica status de rascunho, categoria e mídia pela [API de posts](https://developer.wordpress.org/rest-api/reference/posts/). Foi testada com serviço simulado e reconciliação de resposta perdida, sem escrita remota.

Os fluxos OAuth e a preparação das credenciais estão em INTEGRACOES.md. Publicação nos provedores e vínculo por empresa e marca continuam pendentes. O adaptador WordPress cobre apenas o fluxo de rascunho operado manualmente. Registre resultados por destino, incluindo confirmação externa e reconciliação de respostas ambíguas.

| Destino | Estado auditado | Dependência da próxima etapa |
| --- | --- | --- |
| Instagram | Metadados locais, sem conector | Conta profissional autorizada e configuração do app Meta |
| Facebook | Metadados locais, sem conector | Página autorizada e configuração do app Meta |
| X | Metadados locais, sem conector | Projeto, app e autorização de postagem |
| LinkedIn | Metadados locais, sem conector | App com produto e permissão da conta ou organização |
| YouTube | Metadados locais, sem conector | Projeto Google e autorização do canal |
| Google Business Profile | Metadados locais, sem conector | Projeto autorizado e local administrado |
| WhatsApp | Metadados locais, sem conector | Configuração Business, número autorizado e modelos quando aplicável |
| WordPress | Adaptador manual de rascunho com teste simulado | Conta com permissão, senha de aplicativo, mídia e validação com o ambiente real |
