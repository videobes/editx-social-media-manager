# Homologação do proprietário

- Administrador geral: https://editx.videobes.com/admin
- Credenciais e conectores: https://editx.videobes.com/admin/api-integrations
- Cliente: https://editx.videobes.com/workspace
- Entrada: https://editx.videobes.com/auth/sign-in

## Criar as duas contas

Em uma sessão SSH autorizada e interativa no VBESHOST01, execute:

```sh
cd /opt/videobes/editx
docker compose exec api flask --app app provision-homologation
```

Informe dois endereços de e-mail distintos, os nomes de exibição, senhas diferentes de pelo menos 12 caracteres e o nome da empresa de teste. O terminal pede confirmação de cada senha e oculta a digitação. Guarde-as no seu gerenciador de senhas. O comando cria as contas e a empresa em uma transação, atribui o papel geral apenas à primeira conta e associa apenas a segunda à empresa. Se necessário, use perfis de navegador separados para manter as duas sessões abertas.

O provisionamento pelo operador ativa somente essas duas contas, sem SMTP. A verificação de e-mail do fluxo normal permanece habilitada e o cadastro público continua fechado. A entrega real de mensagens de confirmação e recuperação depende de SMTP. Evite passar senha na linha de comando, por chat ou por relatórios.

## Roteiro de teste

1. Entre como administrador e confira a empresa, seus membros e os usuários. Em API Integrations, confira configurações, estados e credenciais de escrita. As credenciais precisam ser fornecidas para conexões reais.
2. Entre como cliente. Confira o nome da empresa na área de trabalho, salve um template do Edit Art, gere uma prévia, baixe PNG e salve um rascunho no calendário. A tela Contas conectadas mostra os provedores habilitados pelo administrador.
3. Tente acessar `/admin` como cliente. A interface retorna à área de trabalho e a API administrativa responde 403. Os objetos criados pelo cliente usam o isolamento por usuário existente da aplicação.
4. A visão administrativa de empresas, usuários e automações é de consulta. A edição de credenciais fica em API Integrations. CRUD completo de empresas/usuários, delegação entre membros, aprovação e publicação externa automática ainda estão pendentes. O editor e o calendário funcionam localmente; conexões externas dependem da configuração do provedor.
