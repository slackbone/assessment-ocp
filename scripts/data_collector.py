"""
Módulo de coleta de dados para avaliação de cluster OpenShift
"""

import json
import yaml
import subprocess
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path
from datetime import datetime

logger = logging.getLogger(__name__)


class DataCollector:
    """Coleta dados do cluster OpenShift para avaliação"""
    
    def __init__(self, settings):
        self.settings = settings
        self.cluster_data = {}
    
    def collect_all_data(self) -> Dict[str, Any]:
        """Coleta todos os dados do cluster"""
        logger.info("Iniciando coleta abrangente de dados...")
        
        # Informações básicas do cluster
        self.cluster_data['cluster_info'] = self._collect_cluster_info()
        self.cluster_data['nodes'] = self._collect_nodes()
        self.cluster_data['namespaces'] = self._collect_namespaces()
        self.cluster_data['pods'] = self._collect_pods()
        self.cluster_data['services'] = self._collect_services()
        self.cluster_data['deployments'] = self._collect_deployments()
        self.cluster_data['configmaps'] = self._collect_configmaps()
        self.cluster_data['secrets'] = self._collect_secrets()
        self.cluster_data['rbac'] = self._collect_rbac()
        self.cluster_data['network_policies'] = self._collect_network_policies()
        self.cluster_data['security_context_constraints'] = self._collect_sccs()
        self.cluster_data['operators'] = self._collect_operators()
        self.cluster_data['storage'] = self._collect_storage()
        self.cluster_data['monitoring'] = self._collect_monitoring()
        self.cluster_data['resource_quotas'] = self._collect_resource_quotas()
        self.cluster_data['limit_ranges'] = self._collect_limit_ranges()
        self.cluster_data['events'] = self._collect_events()
        
        # Métricas de performance
        self.cluster_data['metrics'] = self._collect_metrics()
        
        # Configurações de segurança
        self.cluster_data['security_configs'] = self._collect_security_configs()
        
        logger.info("Data collection completed successfully")
        return self.cluster_data
    
    def _run_oc_command(self, command: str, namespace: str = None) -> Dict[str, Any]:
        """Run oc command and return parsed JSON output"""
        try:
            cmd = ['oc', 'get', command, '-o', 'json']
            if namespace:
                cmd.extend(['-n', namespace])
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode != 0:
                logger.warning(f"Command failed: {' '.join(cmd)}")
                logger.warning(f"Error: {result.stderr}")
                return {}
            
            return json.loads(result.stdout)
        
        except subprocess.TimeoutExpired:
            logger.error(f"Command timed out: {' '.join(cmd)}")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON output: {e}")
            return {}
        except Exception as e:
            logger.error(f"Unexpected error running command: {e}")
            return {}
    
    def _collect_cluster_info(self) -> Dict[str, Any]:
        """Collect basic cluster information"""
        logger.info("Collecting cluster information...")
        
        cluster_info = {}
        
        # Cluster version
        version_info = self._run_oc_command('clusterversion')
        if version_info:
            cluster_info['version'] = version_info
        
        # Cluster info
        cluster_info_cmd = self._run_oc_command('clusterinfo')
        if cluster_info_cmd:
            cluster_info['info'] = cluster_info_cmd
        
        # API server info
        try:
            result = subprocess.run(
                ['oc', 'whoami', '--show-server'],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                cluster_info['api_server'] = result.stdout.strip()
        except Exception as e:
            logger.warning(f"Failed to get API server info: {e}")
        
        return cluster_info
    
    def _collect_nodes(self) -> Dict[str, Any]:
        """Collect node information"""
        logger.info("Collecting node information...")
        return self._run_oc_command('nodes')
    
    def _collect_namespaces(self) -> Dict[str, Any]:
        """Collect namespace information"""
        logger.info("Collecting namespace information...")
        return self._run_oc_command('namespaces')
    
    def _collect_pods(self) -> Dict[str, Any]:
        """Collect pod information from all namespaces"""
        logger.info("Collecting pod information...")
        return self._run_oc_command('pods', '--all-namespaces')
    
    def _collect_services(self) -> Dict[str, Any]:
        """Collect service information from all namespaces"""
        logger.info("Collecting service information...")
        return self._run_oc_command('services', '--all-namespaces')
    
    def _collect_deployments(self) -> Dict[str, Any]:
        """Collect deployment information from all namespaces"""
        logger.info("Collecting deployment information...")
        return self._run_oc_command('deployments', '--all-namespaces')
    
    def _collect_configmaps(self) -> Dict[str, Any]:
        """Collect ConfigMap information from all namespaces"""
        logger.info("Collecting ConfigMap information...")
        return self._run_oc_command('configmaps', '--all-namespaces')
    
    def _collect_secrets(self) -> Dict[str, Any]:
        """Collect Secret information from all namespaces"""
        logger.info("Collecting Secret information...")
        return self._run_oc_command('secrets', '--all-namespaces')
    
    def _collect_rbac(self) -> Dict[str, Any]:
        """Collect RBAC information"""
        logger.info("Collecting RBAC information...")
        
        rbac_data = {}
        
        # ClusterRoles
        rbac_data['clusterroles'] = self._run_oc_command('clusterroles')
        
        # ClusterRoleBindings
        rbac_data['clusterrolebindings'] = self._run_oc_command('clusterrolebindings')
        
        # Roles
        rbac_data['roles'] = self._run_oc_command('roles', '--all-namespaces')
        
        # RoleBindings
        rbac_data['rolebindings'] = self._run_oc_command('rolebindings', '--all-namespaces')
        
        # ServiceAccounts
        rbac_data['serviceaccounts'] = self._run_oc_command('serviceaccounts', '--all-namespaces')
        
        return rbac_data
    
    def _collect_network_policies(self) -> Dict[str, Any]:
        """Collect NetworkPolicy information"""
        logger.info("Collecting NetworkPolicy information...")
        return self._run_oc_command('networkpolicies', '--all-namespaces')
    
    def _collect_sccs(self) -> Dict[str, Any]:
        """Collect SecurityContextConstraints information"""
        logger.info("Collecting SecurityContextConstraints information...")
        return self._run_oc_command('scc')
    
    def _collect_operators(self) -> Dict[str, Any]:
        """Collect operator information"""
        logger.info("Collecting operator information...")
        
        operators_data = {}
        
        # ClusterServiceVersions
        operators_data['csvs'] = self._run_oc_command('csv', '--all-namespaces')
        
        # Subscriptions
        operators_data['subscriptions'] = self._run_oc_command('subscriptions', '--all-namespaces')
        
        # InstallPlans
        operators_data['installplans'] = self._run_oc_command('installplans', '--all-namespaces')
        
        return operators_data
    
    def _collect_storage(self) -> Dict[str, Any]:
        """Collect storage information"""
        logger.info("Collecting storage information...")
        
        storage_data = {}
        
        # PersistentVolumes
        storage_data['persistentvolumes'] = self._run_oc_command('persistentvolumes')
        
        # PersistentVolumeClaims
        storage_data['persistentvolumeclaims'] = self._run_oc_command('persistentvolumeclaims', '--all-namespaces')
        
        # StorageClasses
        storage_data['storageclasses'] = self._run_oc_command('storageclasses')
        
        return storage_data
    
    def _collect_monitoring(self) -> Dict[str, Any]:
        """Collect monitoring information"""
        logger.info("Collecting monitoring information...")
        
        monitoring_data = {}
        
        # Prometheus rules
        try:
            result = subprocess.run(
                ['oc', 'get', 'prometheusrules', '--all-namespaces', '-o', 'json'],
                capture_output=True,
                text=True,
                timeout=60
            )
            if result.returncode == 0:
                monitoring_data['prometheusrules'] = json.loads(result.stdout)
        except Exception as e:
            logger.warning(f"Failed to collect PrometheusRules: {e}")
        
        # ServiceMonitors
        try:
            result = subprocess.run(
                ['oc', 'get', 'servicemonitors', '--all-namespaces', '-o', 'json'],
                capture_output=True,
                text=True,
                timeout=60
            )
            if result.returncode == 0:
                monitoring_data['servicemonitors'] = json.loads(result.stdout)
        except Exception as e:
            logger.warning(f"Failed to collect ServiceMonitors: {e}")
        
        return monitoring_data
    
    def _collect_resource_quotas(self) -> Dict[str, Any]:
        """Collect ResourceQuota information"""
        logger.info("Collecting ResourceQuota information...")
        return self._run_oc_command('resourcequotas', '--all-namespaces')
    
    def _collect_limit_ranges(self) -> Dict[str, Any]:
        """Collect LimitRange information"""
        logger.info("Collecting LimitRange information...")
        return self._run_oc_command('limitranges', '--all-namespaces')
    
    def _collect_events(self) -> Dict[str, Any]:
        """Collect recent events"""
        logger.info("Collecting events...")
        return self._run_oc_command('events', '--all-namespaces')
    
    def _collect_metrics(self) -> Dict[str, Any]:
        """Collect performance metrics"""
        logger.info("Collecting performance metrics...")
        
        metrics_data = {}
        
        # Node metrics
        try:
            result = subprocess.run(
                ['oc', 'top', 'nodes'],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                metrics_data['node_usage'] = result.stdout
        except Exception as e:
            logger.warning(f"Failed to collect node metrics: {e}")
        
        # Pod metrics
        try:
            result = subprocess.run(
                ['oc', 'top', 'pods', '--all-namespaces'],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                metrics_data['pod_usage'] = result.stdout
        except Exception as e:
            logger.warning(f"Failed to collect pod metrics: {e}")
        
        return metrics_data
    
    def _collect_security_configs(self) -> Dict[str, Any]:
        """Collect security-related configurations"""
        logger.info("Collecting security configurations...")
        
        security_data = {}
        
        # Pod Security Standards
        try:
            result = subprocess.run(
                ['oc', 'get', 'ns', '-o', 'jsonpath={range .items[*]}{.metadata.name}{" "}{.metadata.labels.pod-security\\.kubernetes\\.io/enforce}{"\\n"}{end}'],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                security_data['pod_security_standards'] = result.stdout
        except Exception as e:
            logger.warning(f"Failed to collect Pod Security Standards: {e}")
        
        return security_data
