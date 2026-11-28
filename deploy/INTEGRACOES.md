# Configuração de integrações EditX

O administrador geral entra em `/admin/api-integrations`. O acesso inicial é concedido por operador autorizado com `docker compose exec api flask --app app set-general-admin ENDEREÇO` para uma conta existente. Depois, o administrador preenche as credenciais no painel. Campos são de escrita, sem leitura posterior. O teste do painel verifica alcance do endpoint. No cartão WordPress, confirma a identidade autenticada no site. A aprovação externa permanece declarada pelo operador. Para confirmar autorização é necessária uma conexão real do cliente.

| Fornecer | Onde configurar |
| --- | --- |
| Meta App ID e App Secret, verificação empresarial e aprovação | Portal Meta e cartão Meta. |
| Instagram App ID e App Secret, conta profissional e acesso avançado | Portal Meta, produto Instagram Login e cartão Instagram. |
| Facebook App ID, App Secret, Configuration ID e páginas autorizadas | Portal Meta, Facebook Login for Business e cartão Facebook. |
| WhatsApp App ID, App Secret, Embedded Signup Configuration ID e autorização empresarial | Portal Meta e cartão WhatsApp. Não habilitar faturamento. |
| X Client ID e Client Secret, OAuth Web App, acesso e cotas autorizados | Portal X e cartão X. |
| LinkedIn Client ID e Client Secret, OpenID Connect e Share on LinkedIn | Portal LinkedIn e cartão LinkedIn. Organização exige aprovação própria. |
| YouTube Client ID/Secret para OAuth web, tela de consentimento, canal de teste e habilitação da YouTube Data API | Google Cloud para configuração técnica e cartão YouTube. |
| Google Business Client ID/Secret, consentimento, acessos API e estabelecimento gerenciado de teste | Google Cloud e cartão Google Maps / Google Business Profile. |
| WordPress usuário e Application Password restritos, destino de teste, PNG existente e categoria | WordPress em Usuários / Perfil. Cartão WordPress com teste de identidade; adaptador de rascunhos em OPERACAO.md. |
| SMTP host, porta TLS implícita, usuário, senha e remetente verificado | Arquivo root 0600 `/opt/videobes/config/editx.env` com `EDITX_SMTP_HOST`, `EDITX_SMTP_PORT`, `EDITX_SMTP_USER`, `EDITX_SMTP_PASSWORD`, `EDITX_SMTP_FROM`. Testar antes de abrir cadastro. |
| Token de produtor Sympla, IDs e usuário de destino | JSON 0600 em `/opt/videobes/config/sympla-monitor.json`. |
| PNG bse_FEED, fonte League Spartan aprovada, vídeo D07, marca e área segura | PNG e fonte pelo Edit Art. Vídeo e aprovação do conteúdo ficam pendentes do fluxo de campanhas. |
| Nome legal, contato de privacidade, retenção e aprovação editorial dos três documentos | Revisar as minutas em `backend/legal`; não usar minutas em App Review. |
| Licenças Gogo e MUI X, destino de backup externo | Comprovação de licenças por canal privado; armazenamento externo montado via `editx-backup.env`. |

Para OAuth, copie a Redirect URI do cartão. As rotas ativas de OAuth são Instagram, Facebook, X, LinkedIn, YouTube e Google Maps / Google Business Profile. Meta e WhatsApp têm configuração inicial; o onboarding WhatsApp ainda não está ativo. No WhatsApp, a URL do cartão é reservada; Embedded Signup ainda exige implementação do fluxo. A conexão OAuth autentica o principal; publicação, seleção completa de destino por plataforma e testes com provedores reais seguem pendentes.

Referências oficiais:

- [Meta for Developers](https://developers.facebook.com/) e [WhatsApp Business Platform](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview)
- [X Developer](https://developer.x.com/)
- [Portal LinkedIn](https://www.linkedin.com/developers/) e [Autorização](https://learn.microsoft.com/en-us/linkedin/shared/authentication/authorization-code-flow)
- [YouTube Data API](https://developers.google.com/youtube/data/guides/authentication)
- [Google Business Profile](https://developers.google.com/my-business) e [publicações](https://developers.google.com/my-business/reference/rest/v4/accounts.locations.localPosts)
- [WordPress Application Passwords](https://developer.wordpress.org/rest-api/using-the-rest-api/authentication/)

A chave `EDITX_INTEGRATION_KEY` é material de recuperação: manter cópia cifrada e restrita, preservar ao restaurar. Nunca transferir segredos para GitHub, chamados ou chat. O backup local contém configurações e deve permanecer protegido.

As rotas de privacidade, termos e exclusão exibem minutas somente ao administrador geral. Após aprovar e substituir o conteúdo, configure `EDITX_LEGAL_APPROVED=true` no arquivo de ambiente e recrie a API para expor os documentos.
