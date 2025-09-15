# Guia de Uso do OpenShift Assessment Tool

Este documento fornece instruções detalhadas sobre como usar o OpenShift Assessment Tool para avaliar clusters OpenShift 4.17.

## Uso Básico

### Comando Principal

```bash
python main.py --cluster-url https://your-cluster-url.com
```

### Parâmetros Obrigatórios

- `--cluster-url`: URL do cluster OpenShift

### Parâmetros Opcionais

- `--token`: Token de autenticação OpenShift
- `--kubeconfig`: Caminho para o arquivo kubeconfig
- `--output-dir`: Diretório de saída para relatórios (padrão: reports)
- `--output-format`: Formato do relatório (html, pdf, json, markdown)
- `--security-only`: Executar apenas análise de segurança
- `--architecture-only`: Executar apenas análise de arquitetura
- `--include-recommendations`: Incluir recomendações no relatório
- `--verbose`: Habilitar logging detalhado

## Exemplos de Uso

### Assessment Completo

```bash
# Executar assessment completo com relatório HTML
python main.py \
  --cluster-url https://openshift.company.com \
  --output-format html \
  --include-recommendations
```

### Análise de Segurança Apenas

```bash
# Executar apenas análise de segurança
python main.py \
  --cluster-url https://openshift.company.com \
  --security-only \
  --output-format pdf
```

### Análise de Arquitetura Apenas

```bash
# Executar apenas análise de arquitetura
python main.py \
  --cluster-url https://openshift.company.com \
  --architecture-only \
  --output-format json
```

### Usando Token de Autenticação

```bash
# Usar token específico
python main.py \
  --cluster-url https://openshift.company.com \
  --token "sha256~your-token-here"
```

### Usando Kubeconfig

```bash
# Usar arquivo kubeconfig específico
python main.py \
  --cluster-url https://openshift.company.com \
  --kubeconfig /path/to/kubeconfig
```

### Output Customizado

```bash
# Salvar relatório em diretório específico
python main.py \
  --cluster-url https://openshift.company.com \
  --output-dir /custom/reports \
  --output-format markdown
```

## Tipos de Análise

### 1. Análise de Arquitetura

Avalia a infraestrutura e configuração do cluster:

- **Visão Geral do Cluster**: Versão, nós, namespaces, pods
- **Análise de Nós**: Status, recursos, condições
- **Análise de Rede**: Políticas de rede, serviços
- **Análise de Storage**: Volumes persistentes, classes de storage
- **Análise de Operadores**: Instalação e saúde dos operadores
- **Distribuição de Recursos**: Quotas, limites
- **Alta Disponibilidade**: Configuração de HA
- **Escalabilidade**: Capacidade de escalonamento

### 2. Análise de Segurança

Avalia a segurança e conformidade:

- **RBAC**: Roles, bindings, permissões
- **Segurança de Rede**: Políticas de rede, exposição de serviços
- **Segurança de Pods**: Contextos de segurança, privilégios
- **Gerenciamento de Secrets**: Criptografia, rotação
- **Security Context Constraints**: Configurações de segurança
- **Segurança de Imagens**: Registros, tags, políticas
- **Verificação de Conformidade**: CIS, NIST, Pod Security Standards
- **Avaliação de Vulnerabilidades**: Riscos de segurança

### 3. Análise de Boas Práticas

Avalia conformidade com padrões da indústria:

- **Convenções de Nomenclatura**: Padrões de nomes
- **Gerenciamento de Recursos**: Requests, limits, quotas
- **Práticas de Deploy**: Health checks, scaling, updates
- **Monitoramento e Observabilidade**: Métricas, logs, alertas
- **Backup e Disaster Recovery**: Configurações de backup
- **Documentação**: Labels, annotations, descrições
- **Excelência Operacional**: Políticas de restart, tolerations
- **Otimização de Performance**: Affinity, QoS, recursos

### 4. Otimização de Recursos

Analisa uso e otimização de recursos:

- **Uso de Recursos**: CPU, memória, storage
- **Requests e Limits**: Configuração de recursos
- **Quotas de Recursos**: Limites por namespace
- **Análise de Desperdício**: Over-provisioning, under-utilization
- **Oportunidades de Scaling**: HPA, VPA, cluster scaling
- **Otimização de Custos**: Eficiência de nós, recursos

## Formatos de Relatório

### HTML (Padrão)
- Relatório interativo com gráficos
- Navegação fácil entre seções
- Visualização de métricas
- Recomendações destacadas

### PDF
- Relatório para impressão
- Formato profissional
- Inclui gráficos e tabelas
- Ideal para apresentações

### JSON
- Dados estruturados
- Integração com outras ferramentas
- Análise programática
- APIs e automação

### Markdown
- Formato de texto simples
- Compatível com Git
- Fácil de editar
- Documentação técnica

## Interpretação dos Resultados

### Scores e Métricas

- **Score Geral**: 0-100 (maior é melhor)
- **Nível de Risco**: Low, Medium, High
- **Prioridade**: High, Medium, Low
- **Impacto**: High, Medium, Low

### Categorias de Recomendações

1. **Segurança**: Configurações de segurança, conformidade
2. **Arquitetura**: Infraestrutura, alta disponibilidade
3. **Performance**: Otimização, escalabilidade
4. **Operacional**: Monitoramento, backup, documentação
5. **Custo**: Otimização de recursos, eficiência

### Priorização

- **Alta Prioridade**: Problemas críticos que requerem ação imediata
- **Média Prioridade**: Melhorias importantes para implementar
- **Baixa Prioridade**: Otimizações e melhorias incrementais

## Filtros e Opções Avançadas

### Análise por Namespace

```bash
# Analisar apenas namespaces específicos
python main.py \
  --cluster-url https://openshift.company.com \
  --namespace-filter "production,staging"
```

### Análise por Recursos

```bash
# Analisar apenas recursos específicos
python main.py \
  --cluster-url https://openshift.company.com \
  --resource-filter "pods,services,deployments"
```

### Configuração de Timeout

```bash
# Aumentar timeout para clusters grandes
python main.py \
  --cluster-url https://openshift.company.com \
  --timeout 600
```

## Automação e Integração

### Script de Automação

```bash
#!/bin/bash
# Exemplo de script de automação

CLUSTER_URL="https://openshift.company.com"
OUTPUT_DIR="/reports/$(date +%Y%m%d)"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

# Criar diretório de saída
mkdir -p "$OUTPUT_DIR"

# Executar assessment
python main.py \
  --cluster-url "$CLUSTER_URL" \
  --output-dir "$OUTPUT_DIR" \
  --output-format html \
  --include-recommendations

# Enviar notificação
echo "Assessment completed: $OUTPUT_DIR/openshift_assessment_report_$TIMESTAMP.html"
```

### Integração com CI/CD

```yaml
# Exemplo de pipeline GitLab CI
assessment:
  stage: test
  script:
    - python main.py --cluster-url $CLUSTER_URL --output-format json
    - python scripts/validate_compliance.py reports/
  artifacts:
    reports:
      - reports/openshift_assessment_report_*.json
```

## Solução de Problemas

### Problemas Comuns

1. **Timeout de Conexão**
   - Verifique conectividade de rede
   - Aumente timeout se necessário
   - Confirme se o cluster está acessível

2. **Permissões Insuficientes**
   - Verifique se tem permissões de cluster-admin
   - Confirme se o token não expirou
   - Teste permissões com `oc auth can-i`

3. **Erro de Memória**
   - Reduza escopo da análise
   - Aumente memória disponível
   - Execute análise em partes

4. **Falha na Geração de Relatório**
   - Verifique espaço em disco
   - Confirme permissões de escrita
   - Teste formato de saída diferente

### Logs e Debugging

```bash
# Habilitar logging detalhado
python main.py --verbose --cluster-url https://openshift.company.com

# Verificar logs
tail -f assessment.log

# Testar conectividade
oc cluster-info
oc get nodes
```

## Melhores Práticas

1. **Execução Regular**: Execute assessments regularmente
2. **Documentação**: Mantenha histórico de relatórios
3. **Ação em Recomendações**: Implemente recomendações de alta prioridade
4. **Monitoramento**: Integre com sistemas de monitoramento
5. **Backup**: Mantenha backup dos relatórios
6. **Segurança**: Proteja tokens e credenciais
7. **Atualização**: Mantenha o tool atualizado

## Suporte

Para suporte adicional:

1. Consulte a documentação em `docs/`
2. Verifique os logs em `assessment.log`
3. Abra uma issue no repositório
4. Entre em contato com a equipe de suporte
