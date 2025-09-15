"""
Configurações para a ferramenta de avaliação OpenShift
"""

from pathlib import Path
from dataclasses import dataclass
from typing import Optional


@dataclass
class Settings:
    """Configurações para a ferramenta de avaliação"""
    
    # Configurações de conexão do cluster
    cluster_url: Optional[str] = None
    token: Optional[str] = None
    kubeconfig: Optional[str] = None
    
    # Configurações de saída
    output_dir: Path = Path('reports')
    output_format: str = 'html'
    include_recommendations: bool = True
    
    # Configurações de análise
    enable_security_scan: bool = True
    enable_architecture_analysis: bool = True
    enable_best_practices: bool = True
    enable_resource_optimization: bool = True
    
    # Configurações de segurança
    security_scan_timeout: int = 300  # 5 minutes
    max_concurrent_scans: int = 10
    
    # Configurações de relatório
    report_title: str = "Relatório de Avaliação do Cluster OpenShift 4.17"
    company_name: str = "Sua Empresa"
    assessment_date: str = ""
    
    def __post_init__(self):
        """Inicializa valores padrão após criação do objeto"""
        if not self.assessment_date:
            from datetime import datetime
            self.assessment_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Garantir que o diretório de saída existe
        self.output_dir.mkdir(exist_ok=True)
