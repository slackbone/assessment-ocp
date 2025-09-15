#!/usr/bin/env python3
"""
Ferramenta de Avaliação de Cluster OpenShift 4.17
Ponto de entrada principal para a ferramenta de avaliação
"""

import argparse
import sys
import logging
from pathlib import Path
from datetime import datetime

from scripts.data_collector import DataCollector
from scripts.architecture_analyzer import ArchitectureAnalyzer
from scripts.security_analyzer import SecurityAnalyzer
from scripts.best_practices_analyzer import BestPracticesAnalyzer
from scripts.resource_optimizer import ResourceOptimizer
from scripts.report_generator import ReportGenerator
from config.settings import Settings

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('assessment.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def main():
    """Função principal para orquestrar o processo de avaliação"""
    parser = argparse.ArgumentParser(
        description='Ferramenta de Avaliação de Cluster OpenShift 4.17'
    )
    
    parser.add_argument(
        '--cluster-url',
        required=True,
        help='URL do cluster OpenShift'
    )
    
    parser.add_argument(
        '--token',
        help='Token de autenticação do OpenShift'
    )
    
    parser.add_argument(
        '--kubeconfig',
        help='Caminho para o arquivo kubeconfig'
    )
    
    parser.add_argument(
        '--output-dir',
        default='reports',
        help='Diretório de saída para relatórios (padrão: reports)'
    )
    
    parser.add_argument(
        '--output-format',
        choices=['html', 'pdf', 'json', 'markdown'],
        default='html',
        help='Formato de saída para relatórios (padrão: html)'
    )
    
    parser.add_argument(
        '--security-only',
        action='store_true',
        help='Executar apenas análise de segurança'
    )
    
    parser.add_argument(
        '--architecture-only',
        action='store_true',
        help='Executar apenas análise de arquitetura'
    )
    
    parser.add_argument(
        '--include-recommendations',
        action='store_true',
        default=True,
        help='Incluir recomendações no relatório'
    )
    
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Habilitar logging verboso'
    )
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    # Inicializar configurações
    settings = Settings()
    settings.cluster_url = args.cluster_url
    settings.token = args.token
    settings.kubeconfig = args.kubeconfig
    settings.output_dir = Path(args.output_dir)
    settings.output_format = args.output_format
    settings.include_recommendations = args.include_recommendations
    
    # Criar diretório de saída
    settings.output_dir.mkdir(exist_ok=True)
    
    try:
        logger.info("Iniciando avaliação do cluster OpenShift...")
        logger.info(f"URL do Cluster: {args.cluster_url}")
        logger.info(f"Diretório de saída: {args.output_dir}")
        
        # Inicializar coletor de dados
        collector = DataCollector(settings)
        
        # Coletar dados do cluster
        logger.info("Coletando dados do cluster...")
        cluster_data = collector.collect_all_data()
        
        # Inicializar analisadores
        analyzers = {}
        
        if not args.security_only:
            analyzers['architecture'] = ArchitectureAnalyzer(cluster_data)
            analyzers['best_practices'] = BestPracticesAnalyzer(cluster_data)
            analyzers['resources'] = ResourceOptimizer(cluster_data)
        
        if not args.architecture_only:
            analyzers['security'] = SecurityAnalyzer(cluster_data)
        
        # Executar análises
        results = {}
        for name, analyzer in analyzers.items():
            logger.info(f"Executando análise {name}...")
            results[name] = analyzer.analyze()
        
        # Gerar relatório
        logger.info("Gerando relatório...")
        report_generator = ReportGenerator(settings, results)
        report_path = report_generator.generate_report()
        
        logger.info(f"Avaliação concluída com sucesso!")
        logger.info(f"Relatório gerado: {report_path}")
        
    except Exception as e:
        logger.error(f"Avaliação falhou: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
