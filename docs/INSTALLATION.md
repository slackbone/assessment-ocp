# Instalação do OpenShift Assessment Tool

Este documento fornece instruções detalhadas para instalar e configurar o OpenShift Assessment Tool.

## Pré-requisitos

### Sistema Operacional
- Linux (Ubuntu 20.04+, CentOS 8+, RHEL 8+)
- macOS 10.15+
- Windows 10+ (com WSL2 recomendado)

### Software Necessário
- Python 3.8 ou superior
- OpenShift CLI (oc) versão 4.17+
- Git
- pip (gerenciador de pacotes Python)

### Permissões
- Acesso ao cluster OpenShift 4.17
- Permissões de cluster-admin ou equivalentes
- Acesso de leitura a todos os namespaces

## Instalação

### 1. Clone o Repositório

```bash
git clone https://github.com/your-org/openshift-assessment.git
cd openshift-assessment
```

### 2. Instale as Dependências Python

```bash
# Crie um ambiente virtual (recomendado)
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# ou
venv\Scripts\activate     # Windows

# Instale as dependências
pip install -r requirements.txt
```

### 3. Configure o OpenShift CLI

```bash
# Faça login no cluster OpenShift
oc login https://your-cluster-url.com

# Verifique se você tem as permissões necessárias
oc auth can-i '*' '*' --all-namespaces
```

### 4. Verifique a Instalação

```bash
# Execute um teste básico
python main.py --help

# Teste a conectividade com o cluster
oc cluster-info
```

## Configuração

### Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto:

```bash
# Configurações do cluster
OPENSHIFT_CLUSTER_URL=https://your-cluster-url.com
OPENSHIFT_TOKEN=your-token-here
OPENSHIFT_KUBECONFIG=/path/to/kubeconfig

# Configurações do relatório
COMPANY_NAME="Sua Empresa"
REPORT_TITLE="Relatório de Assessment OpenShift"
OUTPUT_DIR=./reports

# Configurações de análise
ENABLE_SECURITY_SCAN=true
ENABLE_ARCHITECTURE_ANALYSIS=true
ENABLE_BEST_PRACTICES=true
ENABLE_RESOURCE_OPTIMIZATION=true
```

### Configuração de Proxy (se necessário)

Se você estiver atrás de um proxy corporativo:

```bash
export HTTP_PROXY=http://proxy.company.com:8080
export HTTPS_PROXY=http://proxy.company.com:8080
export NO_PROXY=localhost,127.0.0.1,.cluster.local
```

## Verificação da Instalação

### Teste Básico

```bash
# Execute um assessment básico
python main.py --cluster-url https://your-cluster-url.com --output-format html
```

### Teste de Conectividade

```bash
# Verifique se consegue acessar o cluster
oc get nodes
oc get namespaces
```

### Teste de Permissões

```bash
# Verifique permissões de cluster-admin
oc auth can-i '*' '*' --all-namespaces

# Verifique permissões específicas
oc auth can-i get pods --all-namespaces
oc auth can-i get nodes
oc auth can-i get clusterroles
```

## Solução de Problemas

### Erro de Conectividade

```
Error: Unable to connect to cluster
```

**Soluções:**
1. Verifique se o cluster URL está correto
2. Confirme se o token de autenticação é válido
3. Verifique a conectividade de rede
4. Confirme se o cluster está acessível

### Erro de Permissões

```
Error: Forbidden - insufficient permissions
```

**Soluções:**
1. Verifique se você tem permissões de cluster-admin
2. Confirme se o token não expirou
3. Verifique se o usuário tem acesso a todos os namespaces

### Erro de Dependências

```
Error: Module not found
```

**Soluções:**
1. Reinstale as dependências: `pip install -r requirements.txt`
2. Verifique se está usando o ambiente virtual correto
3. Atualize o pip: `pip install --upgrade pip`

### Erro de Memória

```
Error: Out of memory
```

**Soluções:**
1. Reduza o escopo da análise usando filtros
2. Aumente a memória disponível
3. Execute a análise em partes menores

## Configuração Avançada

### Configuração de Timeout

Para clusters grandes, você pode precisar aumentar os timeouts:

```python
# No arquivo config/settings.py
security_scan_timeout = 600  # 10 minutos
max_concurrent_scans = 5     # Reduzir concorrência
```

### Configuração de Logs

```bash
# Configure o nível de log
export LOG_LEVEL=DEBUG

# Ou use o parâmetro
python main.py --verbose --cluster-url https://your-cluster-url.com
```

### Configuração de Proxy Corporativo

```bash
# Configure o proxy no oc
oc config set-cluster your-cluster --proxy-url=http://proxy.company.com:8080
```

## Atualização

Para atualizar o tool:

```bash
# Pare o ambiente virtual
deactivate

# Atualize o código
git pull origin main

# Reative o ambiente virtual
source venv/bin/activate

# Atualize as dependências
pip install -r requirements.txt --upgrade
```

## Desinstalação

Para remover completamente o tool:

```bash
# Remova o ambiente virtual
rm -rf venv

# Remova o diretório do projeto
cd ..
rm -rf openshift-assessment
```

## Suporte

Para suporte adicional:

1. Verifique a documentação em `docs/`
2. Consulte os logs em `assessment.log`
3. Abra uma issue no repositório
4. Entre em contato com a equipe de suporte
