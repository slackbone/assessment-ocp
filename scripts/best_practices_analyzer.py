"""
Módulo de análise de boas práticas para avaliação de cluster OpenShift
"""

import logging
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class BestPracticesAnalyzer:
    """Analisa cluster OpenShift contra boas práticas da indústria"""
    
    def __init__(self, cluster_data: Dict[str, Any]):
        self.cluster_data = cluster_data
        self.analysis_results = {}
    
    def analyze(self) -> Dict[str, Any]:
        """Executa análise abrangente de boas práticas"""
        logger.info("Iniciando análise de boas práticas...")
        
        self.analysis_results = {
            'naming_conventions': self._analyze_naming_conventions(),
            'resource_management': self._analyze_resource_management(),
            'deployment_practices': self._analyze_deployment_practices(),
            'monitoring_observability': self._analyze_monitoring_observability(),
            'backup_disaster_recovery': self._analyze_backup_disaster_recovery(),
            'documentation': self._analyze_documentation(),
            'operational_excellence': self._analyze_operational_excellence(),
            'performance_optimization': self._analyze_performance_optimization(),
            'recommendations': []
        }
        
        # Gerar recomendações
        self._generate_best_practices_recommendations()
        
        logger.info("Análise de boas práticas concluída")
        return self.analysis_results
    
    def _analyze_naming_conventions(self) -> Dict[str, Any]:
        """Analisa convenções e padrões de nomenclatura"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        services = self.cluster_data.get('services', {}).get('items', [])
        deployments = self.cluster_data.get('deployments', {}).get('items', [])
        namespaces = self.cluster_data.get('namespaces', {}).get('items', [])
        
        naming_analysis = {
            'total_resources': len(pods) + len(services) + len(deployments) + len(namespaces),
            'non_compliant_names': [],
            'naming_patterns': {
                'kebab_case': 0,
                'snake_case': 0,
                'camelCase': 0,
                'PascalCase': 0,
                'mixed_case': 0,
                'with_numbers': 0,
                'with_dashes': 0,
                'with_underscores': 0
            },
            'issues': []
        }
        
        # Analyze pod names
        for pod in pods:
            name = pod.get('metadata', {}).get('name', '')
            self._analyze_name_pattern(name, 'Pod', naming_analysis)
        
        # Analyze service names
        for service in services:
            name = service.get('metadata', {}).get('name', '')
            self._analyze_name_pattern(name, 'Service', naming_analysis)
        
        # Analyze deployment names
        for deployment in deployments:
            name = deployment.get('metadata', {}).get('name', '')
            self._analyze_name_pattern(name, 'Deployment', naming_analysis)
        
        # Analyze namespace names
        for namespace in namespaces:
            name = namespace.get('metadata', {}).get('name', '')
            self._analyze_name_pattern(name, 'Namespace', naming_analysis)
        
        return naming_analysis
    
    def _analyze_name_pattern(self, name: str, resource_type: str, analysis: Dict[str, Any]):
        """Analyze individual name patterns"""
        if not name:
            return
        
        # Check for non-compliant names
        if not re.match(r'^[a-z0-9]([a-z0-9-]*[a-z0-9])?$', name):
            analysis['non_compliant_names'].append({
                'name': name,
                'type': resource_type,
                'issue': 'Does not follow kebab-case convention'
            })
        
        # Analyze patterns
        if '-' in name:
            analysis['naming_patterns']['with_dashes'] += 1
            if re.match(r'^[a-z0-9]([a-z0-9-]*[a-z0-9])?$', name):
                analysis['naming_patterns']['kebab_case'] += 1
        
        if '_' in name:
            analysis['naming_patterns']['with_underscores'] += 1
            if re.match(r'^[a-z0-9]([a-z0-9_]*[a-z0-9])?$', name):
                analysis['naming_patterns']['snake_case'] += 1
        
        if re.search(r'[A-Z]', name):
            if re.match(r'^[a-z][a-zA-Z0-9]*$', name):
                analysis['naming_patterns']['camelCase'] += 1
            elif re.match(r'^[A-Z][a-zA-Z0-9]*$', name):
                analysis['naming_patterns']['PascalCase'] += 1
            else:
                analysis['naming_patterns']['mixed_case'] += 1
        
        if re.search(r'\d', name):
            analysis['naming_patterns']['with_numbers'] += 1
    
    def _analyze_resource_management(self) -> Dict[str, Any]:
        """Analyze resource management best practices"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        resource_quotas = self.cluster_data.get('resource_quotas', {}).get('items', [])
        limit_ranges = self.cluster_data.get('limit_ranges', {}).get('items', [])
        
        resource_analysis = {
            'pods_with_requests': 0,
            'pods_with_limits': 0,
            'pods_without_resources': 0,
            'namespaces_with_quotas': 0,
            'namespaces_with_limits': 0,
            'resource_efficiency_score': 0,
            'issues': []
        }
        
        # Analyze pod resource specifications
        for pod in pods:
            containers = pod.get('spec', {}).get('containers', [])
            pod_has_requests = False
            pod_has_limits = False
            pod_has_resources = False
            
            for container in containers:
                resources = container.get('resources', {})
                if resources:
                    pod_has_resources = True
                    if resources.get('requests'):
                        pod_has_requests = True
                    if resources.get('limits'):
                        pod_has_limits = True
            
            if pod_has_resources:
                if pod_has_requests:
                    resource_analysis['pods_with_requests'] += 1
                if pod_has_limits:
                    resource_analysis['pods_with_limits'] += 1
            else:
                resource_analysis['pods_without_resources'] += 1
                resource_analysis['issues'].append(f"Pod {pod.get('metadata', {}).get('name', 'unknown')} has no resource specifications")
        
        # Analyze resource quotas and limits
        quota_namespaces = set()
        for quota in resource_quotas:
            quota_namespaces.add(quota.get('metadata', {}).get('namespace', 'unknown'))
        resource_analysis['namespaces_with_quotas'] = len(quota_namespaces)
        
        limit_namespaces = set()
        for limit in limit_ranges:
            limit_namespaces.add(limit.get('metadata', {}).get('namespace', 'unknown'))
        resource_analysis['namespaces_with_limits'] = len(limit_namespaces)
        
        # Calculate resource efficiency score
        total_pods = len(pods)
        if total_pods > 0:
            efficiency_score = (
                (resource_analysis['pods_with_requests'] * 0.4 +
                 resource_analysis['pods_with_limits'] * 0.3 +
                 resource_analysis['namespaces_with_quotas'] * 0.2 +
                 resource_analysis['namespaces_with_limits'] * 0.1) / total_pods * 100
            )
            resource_analysis['resource_efficiency_score'] = min(efficiency_score, 100)
        
        return resource_analysis
    
    def _analyze_deployment_practices(self) -> Dict[str, Any]:
        """Analyze deployment and application practices"""
        deployments = self.cluster_data.get('deployments', {}).get('items', [])
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        deployment_analysis = {
            'total_deployments': len(deployments),
            'deployments_with_health_checks': 0,
            'deployments_with_readiness_probes': 0,
            'deployments_with_liveness_probes': 0,
            'deployments_with_startup_probes': 0,
            'deployments_with_resource_limits': 0,
            'deployments_with_multiple_replicas': 0,
            'deployments_with_rolling_update': 0,
            'deployments_with_anti_affinity': 0,
            'deployment_best_practices_score': 0,
            'issues': []
        }
        
        for deployment in deployments:
            spec = deployment.get('spec', {})
            template = spec.get('template', {})
            pod_spec = template.get('spec', {})
            containers = pod_spec.get('containers', [])
            
            # Check for health checks
            has_readiness = False
            has_liveness = False
            has_startup = False
            has_resources = False
            
            for container in containers:
                if container.get('readinessProbe'):
                    has_readiness = True
                if container.get('livenessProbe'):
                    has_liveness = True
                if container.get('startupProbe'):
                    has_startup = True
                if container.get('resources'):
                    has_resources = True
            
            if has_readiness:
                deployment_analysis['deployments_with_readiness_probes'] += 1
            if has_liveness:
                deployment_analysis['deployments_with_liveness_probes'] += 1
            if has_startup:
                deployment_analysis['deployments_with_startup_probes'] += 1
            if has_resources:
                deployment_analysis['deployments_with_resource_limits'] += 1
            
            # Check for multiple replicas
            replicas = spec.get('replicas', 1)
            if replicas > 1:
                deployment_analysis['deployments_with_multiple_replicas'] += 1
            
            # Check for rolling update strategy
            strategy = spec.get('strategy', {})
            if strategy.get('type') == 'RollingUpdate':
                deployment_analysis['deployments_with_rolling_update'] += 1
            
            # Check for anti-affinity
            affinity = pod_spec.get('affinity', {})
            if affinity.get('podAntiAffinity'):
                deployment_analysis['deployments_with_anti_affinity'] += 1
        
        # Calculate best practices score
        if deployment_analysis['total_deployments'] > 0:
            score = (
                (deployment_analysis['deployments_with_readiness_probes'] * 0.2 +
                 deployment_analysis['deployments_with_liveness_probes'] * 0.2 +
                 deployment_analysis['deployments_with_resource_limits'] * 0.2 +
                 deployment_analysis['deployments_with_multiple_replicas'] * 0.15 +
                 deployment_analysis['deployments_with_rolling_update'] * 0.15 +
                 deployment_analysis['deployments_with_anti_affinity'] * 0.1) / 
                deployment_analysis['total_deployments'] * 100
            )
            deployment_analysis['deployment_best_practices_score'] = min(score, 100)
        
        return deployment_analysis
    
    def _analyze_monitoring_observability(self) -> Dict[str, Any]:
        """Analyze monitoring and observability practices"""
        monitoring_data = self.cluster_data.get('monitoring', {})
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        monitoring_analysis = {
            'prometheus_rules': len(monitoring_data.get('prometheusrules', {}).get('items', [])),
            'service_monitors': len(monitoring_data.get('servicemonitors', {}).get('items', [])),
            'pods_with_metrics_endpoints': 0,
            'pods_with_logging': 0,
            'monitoring_coverage_score': 0,
            'issues': []
        }
        
        # Analyze pods for monitoring readiness
        for pod in pods:
            containers = pod.get('spec', {}).get('containers', [])
            has_metrics = False
            has_logging = False
            
            for container in containers:
                ports = container.get('ports', [])
                for port in ports:
                    port_name = port.get('name', '')
                    if 'metrics' in port_name.lower() or 'monitoring' in port_name.lower():
                        has_metrics = True
                
                # Check for logging configuration
                if container.get('env'):
                    for env_var in container.get('env', []):
                        if 'log' in env_var.get('name', '').lower():
                            has_logging = True
            
            if has_metrics:
                monitoring_analysis['pods_with_metrics_endpoints'] += 1
            if has_logging:
                monitoring_analysis['pods_with_logging'] += 1
        
        # Calculate monitoring coverage score
        total_pods = len(pods)
        if total_pods > 0:
            coverage_score = (
                (monitoring_analysis['pods_with_metrics_endpoints'] * 0.4 +
                 monitoring_analysis['pods_with_logging'] * 0.3 +
                 monitoring_analysis['prometheus_rules'] * 0.2 +
                 monitoring_analysis['service_monitors'] * 0.1) / total_pods * 100
            )
            monitoring_analysis['monitoring_coverage_score'] = min(coverage_score, 100)
        
        return monitoring_analysis
    
    def _analyze_backup_disaster_recovery(self) -> Dict[str, Any]:
        """Analyze backup and disaster recovery practices"""
        # This is a simplified analysis - in a real implementation, you would check for:
        # - Velero installations
        # - Backup schedules
        # - Disaster recovery procedures
        # - Data persistence configurations
        
        backup_analysis = {
            'backup_systems_installed': False,
            'disaster_recovery_configured': False,
            'data_persistence_configured': False,
            'backup_coverage_score': 0,
            'issues': []
        }
        
        # Check for persistent volumes (indicates data persistence)
        storage_data = self.cluster_data.get('storage', {})
        pvcs = storage_data.get('persistentvolumeclaims', {}).get('items', [])
        
        if len(pvcs) > 0:
            backup_analysis['data_persistence_configured'] = True
        
        # Check for backup-related operators or resources
        operators_data = self.cluster_data.get('operators', {})
        csvs = operators_data.get('csvs', {}).get('items', [])
        
        for csv in csvs:
            csv_name = csv.get('metadata', {}).get('name', '').lower()
            if 'velero' in csv_name or 'backup' in csv_name:
                backup_analysis['backup_systems_installed'] = True
                break
        
        # Calculate backup coverage score
        score = 0
        if backup_analysis['data_persistence_configured']:
            score += 40
        if backup_analysis['backup_systems_installed']:
            score += 40
        if backup_analysis['disaster_recovery_configured']:
            score += 20
        
        backup_analysis['backup_coverage_score'] = score
        
        return backup_analysis
    
    def _analyze_documentation(self) -> Dict[str, Any]:
        """Analyze documentation and labeling practices"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        services = self.cluster_data.get('services', {}).get('items', [])
        deployments = self.cluster_data.get('deployments', {}).get('items', [])
        
        documentation_analysis = {
            'resources_with_labels': 0,
            'resources_with_annotations': 0,
            'resources_with_descriptions': 0,
            'resources_with_owners': 0,
            'documentation_score': 0,
            'issues': []
        }
        
        all_resources = pods + services + deployments
        total_resources = len(all_resources)
        
        for resource in all_resources:
            metadata = resource.get('metadata', {})
            labels = metadata.get('labels', {})
            annotations = metadata.get('annotations', {})
            
            if labels:
                documentation_analysis['resources_with_labels'] += 1
            
            if annotations:
                documentation_analysis['resources_with_annotations'] += 1
                
                # Check for description annotations
                if any('description' in key.lower() for key in annotations.keys()):
                    documentation_analysis['resources_with_descriptions'] += 1
            
            # Check for owner references
            if metadata.get('ownerReferences'):
                documentation_analysis['resources_with_owners'] += 1
        
        # Calculate documentation score
        if total_resources > 0:
            score = (
                (documentation_analysis['resources_with_labels'] * 0.3 +
                 documentation_analysis['resources_with_annotations'] * 0.3 +
                 documentation_analysis['resources_with_descriptions'] * 0.2 +
                 documentation_analysis['resources_with_owners'] * 0.2) / total_resources * 100
            )
            documentation_analysis['documentation_score'] = min(score, 100)
        
        return documentation_analysis
    
    def _analyze_operational_excellence(self) -> Dict[str, Any]:
        """Analyze operational excellence practices"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        events = self.cluster_data.get('events', {}).get('items', [])
        
        operational_analysis = {
            'pods_with_restart_policies': 0,
            'pods_with_termination_grace_period': 0,
            'pods_with_node_selectors': 0,
            'pods_with_tolerations': 0,
            'recent_errors': 0,
            'operational_excellence_score': 0,
            'issues': []
        }
        
        # Analyze pod operational configurations
        for pod in pods:
            spec = pod.get('spec', {})
            
            # Check restart policy
            if spec.get('restartPolicy'):
                operational_analysis['pods_with_restart_policies'] += 1
            
            # Check termination grace period
            if spec.get('terminationGracePeriodSeconds'):
                operational_analysis['pods_with_termination_grace_period'] += 1
            
            # Check node selectors
            if spec.get('nodeSelector'):
                operational_analysis['pods_with_node_selectors'] += 1
            
            # Check tolerations
            if spec.get('tolerations'):
                operational_analysis['pods_with_tolerations'] += 1
        
        # Analyze recent events for errors
        for event in events:
            event_type = event.get('type', '')
            if event_type == 'Warning':
                operational_analysis['recent_errors'] += 1
        
        # Calculate operational excellence score
        total_pods = len(pods)
        if total_pods > 0:
            score = (
                (operational_analysis['pods_with_restart_policies'] * 0.25 +
                 operational_analysis['pods_with_termination_grace_period'] * 0.25 +
                 operational_analysis['pods_with_node_selectors'] * 0.25 +
                 operational_analysis['pods_with_tolerations'] * 0.25) / total_pods * 100
            )
            operational_analysis['operational_excellence_score'] = min(score, 100)
        
        return operational_analysis
    
    def _analyze_performance_optimization(self) -> Dict[str, Any]:
        """Analyze performance optimization practices"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        nodes = self.cluster_data.get('nodes', {}).get('items', [])
        
        performance_analysis = {
            'pods_with_affinity_rules': 0,
            'pods_with_resource_requests': 0,
            'pods_with_resource_limits': 0,
            'pods_with_quality_of_service': 0,
            'nodes_with_taints': 0,
            'performance_optimization_score': 0,
            'issues': []
        }
        
        # Analyze pod performance configurations
        for pod in pods:
            spec = pod.get('spec', {})
            containers = spec.get('containers', [])
            
            # Check for affinity rules
            if spec.get('affinity'):
                performance_analysis['pods_with_affinity_rules'] += 1
            
            # Check for resource specifications
            has_requests = False
            has_limits = False
            
            for container in containers:
                resources = container.get('resources', {})
                if resources.get('requests'):
                    has_requests = True
                if resources.get('limits'):
                    has_limits = True
            
            if has_requests:
                performance_analysis['pods_with_resource_requests'] += 1
            if has_limits:
                performance_analysis['pods_with_resource_limits'] += 1
            
            # Determine QoS class
            if has_requests and has_limits:
                performance_analysis['pods_with_quality_of_service'] += 1
        
        # Analyze node configurations
        for node in nodes:
            if node.get('spec', {}).get('taints'):
                performance_analysis['nodes_with_taints'] += 1
        
        # Calculate performance optimization score
        total_pods = len(pods)
        if total_pods > 0:
            score = (
                (performance_analysis['pods_with_affinity_rules'] * 0.2 +
                 performance_analysis['pods_with_resource_requests'] * 0.3 +
                 performance_analysis['pods_with_resource_limits'] * 0.3 +
                 performance_analysis['pods_with_quality_of_service'] * 0.2) / total_pods * 100
            )
            performance_analysis['performance_optimization_score'] = min(score, 100)
        
        return performance_analysis
    
    def _generate_best_practices_recommendations(self):
        """Generate best practices recommendations"""
        recommendations = []
        
        # Naming conventions recommendations
        naming = self.analysis_results.get('naming_conventions', {})
        if naming.get('non_compliant_names'):
            recommendations.append({
                'category': 'Naming Conventions',
                'priority': 'Low',
                'title': 'Standardize Resource Names',
                'description': f"{len(naming['non_compliant_names'])} resources don't follow kebab-case naming convention.",
                'impact': 'Low'
            })
        
        # Resource management recommendations
        resource_mgmt = self.analysis_results.get('resource_management', {})
        if resource_mgmt.get('pods_without_resources', 0) > 0:
            recommendations.append({
                'category': 'Resource Management',
                'priority': 'High',
                'title': 'Set Resource Requests and Limits',
                'description': f"{resource_mgmt['pods_without_resources']} pods lack resource specifications. Set appropriate requests and limits.",
                'impact': 'High'
            })
        
        # Deployment practices recommendations
        deployment = self.analysis_results.get('deployment_practices', {})
        if deployment.get('deployment_best_practices_score', 0) < 70:
            recommendations.append({
                'category': 'Deployment Practices',
                'priority': 'Medium',
                'title': 'Improve Deployment Configuration',
                'description': f"Deployment best practices score is {deployment['deployment_best_practices_score']:.1f}%. Add health checks, resource limits, and scaling configurations.",
                'impact': 'Medium'
            })
        
        # Monitoring recommendations
        monitoring = self.analysis_results.get('monitoring_observability', {})
        if monitoring.get('monitoring_coverage_score', 0) < 50:
            recommendations.append({
                'category': 'Monitoring',
                'priority': 'Medium',
                'title': 'Improve Monitoring Coverage',
                'description': f"Monitoring coverage score is {monitoring['monitoring_coverage_score']:.1f}%. Implement comprehensive monitoring and observability.",
                'impact': 'Medium'
            })
        
        # Documentation recommendations
        documentation = self.analysis_results.get('documentation', {})
        if documentation.get('documentation_score', 0) < 60:
            recommendations.append({
                'category': 'Documentation',
                'priority': 'Low',
                'title': 'Improve Resource Documentation',
                'description': f"Documentation score is {documentation['documentation_score']:.1f}%. Add labels, annotations, and descriptions to resources.",
                'impact': 'Low'
            })
        
        # Performance optimization recommendations
        performance = self.analysis_results.get('performance_optimization', {})
        if performance.get('performance_optimization_score', 0) < 70:
            recommendations.append({
                'category': 'Performance',
                'priority': 'Medium',
                'title': 'Optimize Performance Configuration',
                'description': f"Performance optimization score is {performance['performance_optimization_score']:.1f}%. Implement affinity rules and resource specifications.",
                'impact': 'Medium'
            })
        
        self.analysis_results['recommendations'] = recommendations
