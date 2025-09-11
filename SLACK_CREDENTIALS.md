# 🔗 CREDENCIAIS SLACK - DASHBOARD GA4 CLASSPLAY

## 📋 **INFORMAÇÕES DA APLICAÇÃO SLACK**

### **App Name**: Dashboard GA4 Classplay
### **Client ID**: `9051006090598.9464657935474`
### **Client Secret**: `12398cab78a5a8ad634fe8d947490e91`
### **Signing Secret**: `70b838f7e03c8d90db01ee5f5011cbaf`
### **Verification Token**: `06N9DDivpqobrwZNYzw8LYOK`

---

## 🚀 **PRÓXIMOS PASSOS PARA CONFIGURAÇÃO**

### **1. Instalar App no Workspace**
1. Acesse: https://api.slack.com/apps
2. Encontre a app "Dashboard GA4 Classplay"
3. Clique em "Install to Workspace"
4. Autorize as permissões necessárias

### **2. Obter Webhook URL**
1. Na página da app, vá para "Incoming Webhooks"
2. Ative "Activate Incoming Webhooks"
3. Clique em "Add New Webhook to Workspace"
4. Escolha o canal (ex: #dashboard-reports)
5. Copie a URL gerada

### **3. Obter Bot Token**
1. Na página da app, vá para "OAuth & Permissions"
2. Copie o "Bot User OAuth Token" (começa com xoxb-)
3. Configure as permissões necessárias:
   - `chat:write` - Enviar mensagens
   - `files:write` - Upload de arquivos
   - `channels:read` - Ler canais

### **4. Configurar no Dashboard**
1. Cole a Webhook URL no campo correspondente
2. Cole o Bot Token no campo correspondente
3. Teste a conexão

---

## 🔧 **PERMISSÕES NECESSÁRIAS**

### **Bot Token Scopes**:
- `chat:write` - Enviar mensagens
- `files:write` - Upload de arquivos
- `channels:read` - Ler informações dos canais
- `groups:read` - Ler grupos privados (se necessário)

### **User Token Scopes** (opcional):
- `channels:read` - Ler canais públicos
- `groups:read` - Ler grupos privados

---

## 📊 **FUNCIONALIDADES IMPLEMENTADAS**

### **✅ Envio de Relatórios**
- Formatação profissional para Slack
- KPIs principais destacados
- Comparações semanais e mensais
- Análise de vídeos e engajamento

### **✅ Notificações**
- Alertas de sistema
- Status de conexão
- Erros e avisos

### **✅ Upload de Arquivos**
- Relatórios em PDF/Excel
- Gráficos e visualizações
- Dados exportados

---

## 🎯 **CONFIGURAÇÃO FINAL**

Após obter as credenciais:

1. **Webhook URL**: Cole em `SLACK_WEBHOOK_URL`
2. **Bot Token**: Cole em `SLACK_BOT_TOKEN`
3. **Teste**: Use o botão "Testar Conexão Slack"
4. **Gere**: Resumos e envie para Slack

---

## 🔒 **SEGURANÇA**

- ✅ Credenciais salvas apenas localmente
- ✅ Não expostas no código
- ✅ Rate limiting implementado
- ✅ Logs de uso detalhados

**Status**: Pronto para configuração e uso! 🚀
