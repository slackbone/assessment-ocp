# Guia de Contribuição

Obrigado por seu interesse em contribuir com o OpenShift Assessment Tool! Este documento fornece diretrizes e informações sobre como contribuir com o projeto.

## Como Contribuir

### 1. Reportar Bugs

Se você encontrou um bug, por favor:

1. Verifique se o bug já foi reportado nas [Issues](https://github.com/your-org/openshift-assessment/issues)
2. Se não foi reportado, crie uma nova issue com:
   - Título descritivo
   - Descrição detalhada do problema
   - Passos para reproduzir
   - Comportamento esperado vs. atual
   - Informações do ambiente (OS, Python version, OpenShift version)
   - Logs relevantes

### 2. Sugerir Melhorias

Para sugerir melhorias:

1. Verifique se a sugestão já existe nas [Issues](https://github.com/your-org/openshift-assessment/issues)
2. Crie uma nova issue com:
   - Título descritivo
   - Descrição detalhada da melhoria
   - Casos de uso
   - Benefícios esperados
   - Considerações de implementação

### 3. Contribuir com Código

#### Configuração do Ambiente de Desenvolvimento

1. **Fork do Repositório**
   ```bash
   # Fork no GitHub, depois clone
   git clone https://github.com/your-username/openshift-assessment.git
   cd openshift-assessment
   ```

2. **Configurar Ambiente Virtual**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # Linux/macOS
   # ou
   venv\Scripts\activate     # Windows
   ```

3. **Instalar Dependências**
   ```bash
   pip install -r requirements.txt
   pip install -r requirements-dev.txt  # Dependências de desenvolvimento
   ```

4. **Configurar Pre-commit Hooks**
   ```bash
   pre-commit install
   ```

#### Processo de Desenvolvimento

1. **Criar Branch**
   ```bash
   git checkout -b feature/nome-da-feature
   # ou
   git checkout -b bugfix/nome-do-bug
   ```

2. **Desenvolver**
   - Siga as convenções de código
   - Escreva testes para novas funcionalidades
   - Atualize documentação quando necessário
   - Mantenha commits pequenos e descritivos

3. **Testar**
   ```bash
   # Executar testes
   python -m pytest tests/
   
   # Verificar linting
   flake8 scripts/
   black --check scripts/
   
   # Verificar tipos
   mypy scripts/
   ```

4. **Commit**
   ```bash
   git add .
   git commit -m "feat: adicionar nova funcionalidade de análise"
   ```

5. **Push e Pull Request**
   ```bash
   git push origin feature/nome-da-feature
   ```
   
   Depois crie um Pull Request no GitHub.

## Convenções de Código

### 1. Nomenclatura

- **Classes**: PascalCase (`DataCollector`)
- **Métodos e Variáveis**: snake_case (`collect_all_data`)
- **Constantes**: UPPER_CASE (`DEFAULT_TIMEOUT`)
- **Arquivos**: snake_case (`data_collector.py`)

### 2. Estrutura de Arquivos

```
openshift-assessment/
├── scripts/                 # Código principal
├── tests/                   # Testes
├── docs/                    # Documentação
├── templates/              # Templates de relatório
├── config/                 # Configurações
├── requirements.txt        # Dependências
├── requirements-dev.txt    # Dependências de desenvolvimento
├── setup.py               # Configuração do pacote
├── pyproject.toml         # Configuração do projeto
└── README.md              # Documentação principal
```

### 3. Documentação

- **Docstrings**: Use docstrings para todas as classes e métodos
- **Comentários**: Comente código complexo
- **README**: Mantenha README atualizado
- **Documentação**: Atualize docs/ quando necessário

### 4. Testes

- **Cobertura**: Mantenha cobertura de testes > 80%
- **Tipos de Teste**: Unit tests, integration tests, end-to-end tests
- **Nomenclatura**: `test_<functionality>_<scenario>`
- **Estrutura**: Arrange, Act, Assert

### 5. Commits

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
<type>[optional scope]: <description>

[optional body]

[optional footer(s)]
```

**Tipos:**
- `feat`: Nova funcionalidade
- `fix`: Correção de bug
- `docs`: Documentação
- `style`: Formatação, sem mudança de código
- `refactor`: Refatoração de código
- `test`: Adição ou correção de testes
- `chore`: Tarefas de manutenção

**Exemplos:**
```
feat(security): adicionar análise de vulnerabilidades
fix(collector): corrigir timeout na coleta de dados
docs(usage): atualizar guia de uso
test(analyzer): adicionar testes para architecture_analyzer
```

## Processo de Review

### 1. Pull Request

Ao criar um Pull Request:

1. **Título Descritivo**: Use título claro e descritivo
2. **Descrição Detalhada**: Explique o que foi feito e por quê
3. **Referências**: Referencie issues relacionadas
4. **Checklist**: Use o template de PR
5. **Screenshots**: Inclua screenshots se aplicável

### 2. Review Process

1. **Automated Checks**: Aguarde passar nos checks automáticos
2. **Code Review**: Aguarde review de pelo menos 1 mantenedor
3. **Feedback**: Responda a feedback e faça mudanças necessárias
4. **Approval**: Aguarde aprovação antes de merge

### 3. Critérios de Aprovação

- [ ] Código segue convenções estabelecidas
- [ ] Testes passam e cobertura é adequada
- [ ] Documentação foi atualizada
- [ ] Funcionalidade foi testada
- [ ] Não há regressões
- [ ] Performance é aceitável

## Tipos de Contribuição

### 1. Novos Analisadores

Para adicionar um novo tipo de análise:

1. Crie novo arquivo em `scripts/`
2. Implemente classe que herda de `BaseAnalyzer`
3. Adicione testes em `tests/`
4. Atualize `main.py` para incluir novo analisador
5. Atualize documentação

### 2. Novos Formatos de Relatório

Para adicionar novo formato de relatório:

1. Estenda `ReportGenerator` em `scripts/report_generator.py`
2. Adicione método `_generate_<format>_report()`
3. Crie template se necessário
4. Adicione testes
5. Atualize documentação

### 3. Melhorias de Performance

Para melhorias de performance:

1. Identifique gargalos
2. Implemente otimizações
3. Adicione benchmarks
4. Documente melhorias
5. Teste em diferentes tamanhos de cluster

### 4. Correções de Bugs

Para correções de bugs:

1. Reproduza o bug
2. Identifique a causa raiz
3. Implemente correção
4. Adicione teste para prevenir regressão
5. Documente a correção

## Ferramentas de Desenvolvimento

### 1. Linting e Formatação

```bash
# Black (formatação)
black scripts/ tests/

# Flake8 (linting)
flake8 scripts/ tests/

# isort (imports)
isort scripts/ tests/
```

### 2. Testes

```bash
# Executar todos os testes
pytest

# Executar com cobertura
pytest --cov=scripts

# Executar testes específicos
pytest tests/test_data_collector.py

# Executar com verbose
pytest -v
```

### 3. Type Checking

```bash
# MyPy
mypy scripts/

# Pylint
pylint scripts/
```

### 4. Pre-commit Hooks

```bash
# Instalar hooks
pre-commit install

# Executar manualmente
pre-commit run --all-files
```

## Comunidade

### 1. Código de Conduta

Este projeto segue o [Código de Conduta do Contributor Covenant](https://www.contributor-covenant.org/). Ao participar, você concorda em manter este código.

### 2. Comunicação

- **Issues**: Use GitHub Issues para discussões
- **Discussions**: Use GitHub Discussions para perguntas gerais
- **Security**: Para questões de segurança, use security@company.com

### 3. Reconhecimento

Contribuidores serão reconhecidos em:
- README.md
- CHANGELOG.md
- Releases do GitHub

## Recursos Adicionais

### 1. Documentação

- [README.md](README.md) - Visão geral do projeto
- [docs/INSTALLATION.md](docs/INSTALLATION.md) - Guia de instalação
- [docs/USAGE.md](docs/USAGE.md) - Guia de uso
- [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) - Arquitetura do projeto

### 2. Exemplos

- [examples/](examples/) - Exemplos de uso
- [tests/](tests/) - Exemplos de testes

### 3. Ferramentas

- [GitHub Actions](.github/workflows/) - CI/CD
- [Pre-commit](.pre-commit-config.yaml) - Hooks de pre-commit
- [PyProject](pyproject.toml) - Configuração do projeto

## Perguntas Frequentes

### Q: Como começar a contribuir?

A: Comece com issues marcadas como "good first issue" ou "help wanted". São ótimas para começar!

### Q: Preciso de permissões especiais?

A: Não! Qualquer um pode contribuir. Apenas certifique-se de seguir o processo de Pull Request.

### Q: Como reportar problemas de segurança?

A: Use security@company.com para questões de segurança. Não abra issues públicas.

### Q: Posso contribuir com documentação?

A: Sim! Documentação é muito importante. Issues de documentação são sempre bem-vindas.

### Q: Como obter ajuda?

A: Use GitHub Discussions ou abra uma issue com a label "question".

---

Obrigado por contribuir com o OpenShift Assessment Tool! 🚀
