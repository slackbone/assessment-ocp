# OpenShift 4.17 Cluster Assessment Tool

Este projeto fornece uma solução completa para assessment de clusters OpenShift 4.17, incluindo análise de arquitetura, segurança, boas práticas e otimização de recursos.

## Funcionalidades

- **Análise de Arquitetura**: Avaliação da infraestrutura, componentes e configurações
- **Verificação de Segurança**: Auditoria de políticas de segurança, RBAC, e configurações
- **Boas Práticas**: Verificação de conformidade com padrões da indústria
- **Otimização de Recursos**: Análise de uso de CPU, memória e storage
- **Relatórios Automatizados**: Geração de relatórios detalhados com recomendações

## Estrutura do Projeto

```
openshift-assessment/
├── scripts/                 # Scripts de coleta e análise
├── templates/              # Templates de relatórios
├── config/                 # Configurações e templates
├── reports/                # Relatórios gerados
├── docs/                   # Documentação
└── requirements.txt        # Dependências Python
```

## Pré-requisitos

- Python 3.8+
- OpenShift CLI (oc) configurado
- Acesso ao cluster OpenShift 4.17
- Permissões de cluster-admin ou equivalentes

## Instalação

1. Clone o repositório
2. Instale as dependências: `pip install -r requirements.txt`
3. Configure as credenciais do OpenShift
4. Execute o assessment: `python main.py`

## Uso

```bash
# Executar assessment completo
python main.py --cluster-url https://your-cluster.com

# Executar apenas análise de segurança
python main.py --security-only

# Gerar relatório customizado
python main.py --output-format html --include-recommendations
```

## Relatórios

Os relatórios são gerados em múltiplos formatos:
- HTML (interativo)
- PDF (para impressão)
- JSON (para integração)
- Markdown (para documentação)

## Contribuição

Veja CONTRIBUTING.md para detalhes sobre como contribuir com o projeto.

## Licença

MIT License - veja LICENSE para detalhes.
