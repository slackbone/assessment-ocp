"""
Módulo de análise de arquitetura para avaliação de cluster OpenShift
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ArchitectureAnalyzer:
    """Analisa arquitetura e infraestrutura do cluster OpenShift"""
    
    def __init__(self, cluster_data: Dict[str, Any]):
        self.cluster_data = cluster_data
        self.analysis_results = {}
    
    def analyze(self) -> Dict[str, Any]:
        """Executa análise abrangente de arquitetura"""
        logger.info("Iniciando análise de arquitetura...")
        
        self.analysis_results = {
            'cluster_overview': self._analyze_cluster_overview(),
            'node_analysis': self._analyze_nodes(),
            'network_analysis': self._analyze_network(),
            'storage_analysis': self._analyze_storage(),
            'operator_analysis': self._analyze_operators(),
            'resource_distribution': self._analyze_resource_distribution(),
            'high_availability': self._analyze_high_availability(),
            'scalability': self._analyze_scalability(),
            'recommendations': []
        }
        
        # Gerar recomendações
        self._generate_architecture_recommendations()
        
        logger.info("Análise de arquitetura concluída")
        return self.analysis_results
    
    def _analyze_cluster_overview(self) -> Dict[str, Any]:
        """Analisa informações básicas do cluster"""
        cluster_info = self.cluster_data.get('cluster_info', {})
        nodes = self.cluster_data.get('nodes', {})
        
        overview = {
            'version': self._get_cluster_version(cluster_info),
            'total_nodes': len(nodes.get('items', [])),
            'master_nodes': 0,
            'worker_nodes': 0,
            'infrastructure_nodes': 0,
            'total_namespaces': len(self.cluster_data.get('namespaces', {}).get('items', [])),
            'total_pods': len(self.cluster_data.get('pods', {}).get('items', [])),
            'cluster_age': self._calculate_cluster_age(cluster_info)
        }
        
        # Count node types
        for node in nodes.get('items', []):
            labels = node.get('metadata', {}).get('labels', {})
            if 'node-role.kubernetes.io/master' in labels or 'node-role.kubernetes.io/control-plane' in labels:
                overview['master_nodes'] += 1
            elif 'node-role.kubernetes.io/worker' in labels:
                overview['worker_nodes'] += 1
            elif 'node-role.kubernetes.io/infra' in labels:
                overview['infrastructure_nodes'] += 1
        
        return overview
    
    def _analyze_nodes(self) -> Dict[str, Any]:
        """Analyze node configuration and health"""
        nodes = self.cluster_data.get('nodes', {})
        
        node_analysis = {
            'total_nodes': len(nodes.get('items', [])),
            'ready_nodes': 0,
            'not_ready_nodes': 0,
            'node_conditions': {},
            'resource_capacity': {},
            'resource_allocatable': {},
            'node_labels': {},
            'taints': [],
            'issues': []
        }
        
        for node in nodes.get('items', []):
            node_name = node.get('metadata', {}).get('name', 'unknown')
            
            # Check node status
            conditions = node.get('status', {}).get('conditions', [])
            for condition in conditions:
                condition_type = condition.get('type', '')
                status = condition.get('status', '')
                
                if condition_type == 'Ready':
                    if status == 'True':
                        node_analysis['ready_nodes'] += 1
                    else:
                        node_analysis['not_ready_nodes'] += 1
                        node_analysis['issues'].append(f"Node {node_name} is not ready")
                
                # Track all conditions
                if condition_type not in node_analysis['node_conditions']:
                    node_analysis['node_conditions'][condition_type] = {'true': 0, 'false': 0, 'unknown': 0}
                node_analysis['node_conditions'][condition_type][status.lower()] += 1
            
            # Analyze resources
            capacity = node.get('status', {}).get('capacity', {})
            allocatable = node.get('status', {}).get('allocatable', {})
            
            for resource, value in capacity.items():
                if resource not in node_analysis['resource_capacity']:
                    node_analysis['resource_capacity'][resource] = []
                node_analysis['resource_capacity'][resource].append(value)
            
            for resource, value in allocatable.items():
                if resource not in node_analysis['resource_allocatable']:
                    node_analysis['resource_allocatable'][resource] = []
                node_analysis['resource_allocatable'][resource].append(value)
            
            # Analyze labels
            labels = node.get('metadata', {}).get('labels', {})
            for label, value in labels.items():
                if label not in node_analysis['node_labels']:
                    node_analysis['node_labels'][label] = set()
                node_analysis['node_labels'][label].add(value)
            
            # Analyze taints
            taints = node.get('spec', {}).get('taints', [])
            for taint in taints:
                node_analysis['taints'].append({
                    'node': node_name,
                    'key': taint.get('key', ''),
                    'value': taint.get('value', ''),
                    'effect': taint.get('effect', '')
                })
        
        # Convert sets to lists for JSON serialization
        for label, values in node_analysis['node_labels'].items():
            node_analysis['node_labels'][label] = list(values)
        
        return node_analysis
    
    def _analyze_network(self) -> Dict[str, Any]:
        """Analyze network configuration"""
        network_analysis = {
            'network_policies': len(self.cluster_data.get('network_policies', {}).get('items', [])),
            'services': len(self.cluster_data.get('services', {}).get('items', [])),
            'service_types': {},
            'cluster_ips': 0,
            'node_ports': 0,
            'load_balancers': 0,
            'external_ips': 0,
            'issues': []
        }
        
        # Analyze services
        services = self.cluster_data.get('services', {}).get('items', [])
        for service in services:
            spec = service.get('spec', {})
            service_type = spec.get('type', 'ClusterIP')
            
            if service_type not in network_analysis['service_types']:
                network_analysis['service_types'][service_type] = 0
            network_analysis['service_types'][service_type] += 1
            
            if service_type == 'ClusterIP':
                network_analysis['cluster_ips'] += 1
            elif service_type == 'NodePort':
                network_analysis['node_ports'] += 1
            elif service_type == 'LoadBalancer':
                network_analysis['load_balancers'] += 1
            
            # Check for external IPs
            external_ips = spec.get('externalIPs', [])
            if external_ips:
                network_analysis['external_ips'] += len(external_ips)
        
        return network_analysis
    
    def _analyze_storage(self) -> Dict[str, Any]:
        """Analyze storage configuration"""
        storage_data = self.cluster_data.get('storage', {})
        
        storage_analysis = {
            'persistent_volumes': len(storage_data.get('persistentvolumes', {}).get('items', [])),
            'persistent_volume_claims': len(storage_data.get('persistentvolumeclaims', {}).get('items', [])),
            'storage_classes': len(storage_data.get('storageclasses', {}).get('items', [])),
            'storage_class_types': {},
            'volume_access_modes': {},
            'volume_claims_by_namespace': {},
            'issues': []
        }
        
        # Analyze storage classes
        storage_classes = storage_data.get('storageclasses', {}).get('items', [])
        for sc in storage_classes:
            provisioner = sc.get('provisioner', 'unknown')
            if provisioner not in storage_analysis['storage_class_types']:
                storage_analysis['storage_class_types'][provisioner] = 0
            storage_analysis['storage_class_types'][provisioner] += 1
        
        # Analyze PVCs
        pvcs = storage_data.get('persistentvolumeclaims', {}).get('items', [])
        for pvc in pvcs:
            namespace = pvc.get('metadata', {}).get('namespace', 'unknown')
            access_modes = pvc.get('spec', {}).get('accessModes', [])
            
            if namespace not in storage_analysis['volume_claims_by_namespace']:
                storage_analysis['volume_claims_by_namespace'][namespace] = 0
            storage_analysis['volume_claims_by_namespace'][namespace] += 1
            
            for access_mode in access_modes:
                if access_mode not in storage_analysis['volume_access_modes']:
                    storage_analysis['volume_access_modes'][access_mode] = 0
                storage_analysis['volume_access_modes'][access_mode] += 1
        
        return storage_analysis
    
    def _analyze_operators(self) -> Dict[str, Any]:
        """Analyze operator installation and health"""
        operators_data = self.cluster_data.get('operators', {})
        
        operator_analysis = {
            'total_operators': 0,
            'healthy_operators': 0,
            'failed_operators': 0,
            'operator_phases': {},
            'operator_namespaces': {},
            'issues': []
        }
        
        # Analyze CSVs
        csvs = operators_data.get('csvs', {}).get('items', [])
        for csv in csvs:
            operator_analysis['total_operators'] += 1
            
            phase = csv.get('status', {}).get('phase', 'Unknown')
            if phase not in operator_analysis['operator_phases']:
                operator_analysis['operator_phases'][phase] = 0
            operator_analysis['operator_phases'][phase] += 1
            
            if phase == 'Succeeded':
                operator_analysis['healthy_operators'] += 1
            elif phase in ['Failed', 'InstallFailed']:
                operator_analysis['failed_operators'] += 1
                operator_analysis['issues'].append(f"Operator {csv.get('metadata', {}).get('name', 'unknown')} is in {phase} phase")
            
            namespace = csv.get('metadata', {}).get('namespace', 'unknown')
            if namespace not in operator_analysis['operator_namespaces']:
                operator_analysis['operator_namespaces'][namespace] = 0
            operator_analysis['operator_namespaces'][namespace] += 1
        
        return operator_analysis
    
    def _analyze_resource_distribution(self) -> Dict[str, Any]:
        """Analyze resource distribution across namespaces"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        namespaces = self.cluster_data.get('namespaces', {}).get('items', [])
        
        resource_analysis = {
            'pods_by_namespace': {},
            'resource_quotas': len(self.cluster_data.get('resource_quotas', {}).get('items', [])),
            'limit_ranges': len(self.cluster_data.get('limit_ranges', {}).get('items', [])),
            'namespaces_with_quotas': 0,
            'namespaces_with_limits': 0,
            'issues': []
        }
        
        # Count pods by namespace
        for pod in pods:
            namespace = pod.get('metadata', {}).get('namespace', 'unknown')
            if namespace not in resource_analysis['pods_by_namespace']:
                resource_analysis['pods_by_namespace'][namespace] = 0
            resource_analysis['pods_by_namespace'][namespace] += 1
        
        # Analyze resource quotas
        resource_quotas = self.cluster_data.get('resource_quotas', {}).get('items', [])
        quota_namespaces = set()
        for quota in resource_quotas:
            namespace = quota.get('metadata', {}).get('namespace', 'unknown')
            quota_namespaces.add(namespace)
        resource_analysis['namespaces_with_quotas'] = len(quota_namespaces)
        
        # Analyze limit ranges
        limit_ranges = self.cluster_data.get('limit_ranges', {}).get('items', [])
        limit_namespaces = set()
        for limit in limit_ranges:
            namespace = limit.get('metadata', {}).get('namespace', 'unknown')
            limit_namespaces.add(namespace)
        resource_analysis['namespaces_with_limits'] = len(limit_namespaces)
        
        return resource_analysis
    
    def _analyze_high_availability(self) -> Dict[str, Any]:
        """Analyze high availability configuration"""
        nodes = self.cluster_data.get('nodes', {}).get('items', [])
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        ha_analysis = {
            'master_nodes': 0,
            'worker_nodes': 0,
            'infrastructure_nodes': 0,
            'multi_az_deployment': False,
            'pod_anti_affinity': 0,
            'pod_disruption_budgets': 0,
            'issues': []
        }
        
        # Count node types
        availability_zones = set()
        for node in nodes:
            labels = node.get('metadata', {}).get('labels', {})
            if 'node-role.kubernetes.io/master' in labels or 'node-role.kubernetes.io/control-plane' in labels:
                ha_analysis['master_nodes'] += 1
            elif 'node-role.kubernetes.io/worker' in labels:
                ha_analysis['worker_nodes'] += 1
            elif 'node-role.kubernetes.io/infra' in labels:
                ha_analysis['infrastructure_nodes'] += 1
            
            # Check for availability zones
            zone = labels.get('topology.kubernetes.io/zone')
            if zone:
                availability_zones.add(zone)
        
        ha_analysis['multi_az_deployment'] = len(availability_zones) > 1
        
        # Analyze pod anti-affinity
        for pod in pods:
            spec = pod.get('spec', {})
            affinity = spec.get('affinity', {})
            pod_anti_affinity = affinity.get('podAntiAffinity', {})
            if pod_anti_affinity:
                ha_analysis['pod_anti_affinity'] += 1
        
        # Check for minimum HA requirements
        if ha_analysis['master_nodes'] < 3:
            ha_analysis['issues'].append("Less than 3 master nodes - not highly available")
        
        if ha_analysis['worker_nodes'] < 2:
            ha_analysis['issues'].append("Less than 2 worker nodes - limited redundancy")
        
        if not ha_analysis['multi_az_deployment']:
            ha_analysis['issues'].append("Single availability zone deployment - not highly available")
        
        return ha_analysis
    
    def _analyze_scalability(self) -> Dict[str, Any]:
        """Analyze cluster scalability"""
        nodes = self.cluster_data.get('nodes', {}).get('items', [])
        
        scalability_analysis = {
            'total_nodes': len(nodes),
            'average_cpu_capacity': 0,
            'average_memory_capacity': 0,
            'node_autoscaler_ready': False,
            'horizontal_pod_autoscaler_count': 0,
            'vertical_pod_autoscaler_count': 0,
            'issues': []
        }
        
        # Calculate average resource capacity
        total_cpu = 0
        total_memory = 0
        node_count = 0
        
        for node in nodes:
            capacity = node.get('status', {}).get('capacity', {})
            cpu_str = capacity.get('cpu', '0')
            memory_str = capacity.get('memory', '0')
            
            # Parse CPU (remove 'm' suffix for millicores)
            if cpu_str.endswith('m'):
                cpu = int(cpu_str[:-1]) / 1000
            else:
                cpu = int(cpu_str)
            
            # Parse memory (remove 'Ki', 'Mi', 'Gi' suffixes)
            if memory_str.endswith('Ki'):
                memory = int(memory_str[:-2]) / 1024 / 1024  # Convert to GB
            elif memory_str.endswith('Mi'):
                memory = int(memory_str[:-2]) / 1024  # Convert to GB
            elif memory_str.endswith('Gi'):
                memory = int(memory_str[:-2])  # Already in GB
            else:
                memory = int(memory_str) / 1024 / 1024 / 1024  # Convert bytes to GB
            
            total_cpu += cpu
            total_memory += memory
            node_count += 1
        
        if node_count > 0:
            scalability_analysis['average_cpu_capacity'] = total_cpu / node_count
            scalability_analysis['average_memory_capacity'] = total_memory / node_count
        
        # Check for autoscalers (simplified check)
        # In a real implementation, you would check for HPA and VPA resources
        
        return scalability_analysis
    
    def _generate_architecture_recommendations(self):
        """Generate architecture recommendations based on analysis"""
        recommendations = []
        
        # Node recommendations
        node_analysis = self.analysis_results.get('node_analysis', {})
        if node_analysis.get('not_ready_nodes', 0) > 0:
            recommendations.append({
                'category': 'Nodes',
                'priority': 'High',
                'title': 'Fix Not Ready Nodes',
                'description': f"{node_analysis['not_ready_nodes']} nodes are not ready. Investigate and fix node issues.",
                'impact': 'High'
            })
        
        # High Availability recommendations
        ha_analysis = self.analysis_results.get('high_availability', {})
        if ha_analysis.get('master_nodes', 0) < 3:
            recommendations.append({
                'category': 'High Availability',
                'priority': 'High',
                'title': 'Increase Master Nodes',
                'description': 'Deploy at least 3 master nodes for high availability.',
                'impact': 'High'
            })
        
        if not ha_analysis.get('multi_az_deployment', False):
            recommendations.append({
                'category': 'High Availability',
                'priority': 'Medium',
                'title': 'Multi-AZ Deployment',
                'description': 'Deploy nodes across multiple availability zones for better fault tolerance.',
                'impact': 'Medium'
            })
        
        # Storage recommendations
        storage_analysis = self.analysis_results.get('storage_analysis', {})
        if storage_analysis.get('storage_classes', 0) == 0:
            recommendations.append({
                'category': 'Storage',
                'priority': 'Medium',
                'title': 'Configure Storage Classes',
                'description': 'Define storage classes for better storage management.',
                'impact': 'Medium'
            })
        
        # Network recommendations
        network_analysis = self.analysis_results.get('network_analysis', {})
        if network_analysis.get('network_policies', 0) == 0:
            recommendations.append({
                'category': 'Security',
                'priority': 'Medium',
                'title': 'Implement Network Policies',
                'description': 'Deploy network policies for micro-segmentation and security.',
                'impact': 'Medium'
            })
        
        self.analysis_results['recommendations'] = recommendations
    
    def _get_cluster_version(self, cluster_info: Dict[str, Any]) -> str:
        """Extract cluster version from cluster info"""
        version_info = cluster_info.get('version', {})
        items = version_info.get('items', [])
        if items:
            history = items[0].get('status', {}).get('history', [])
            if history:
                return history[0].get('version', 'Unknown')
        return 'Unknown'
    
    def _calculate_cluster_age(self, cluster_info: Dict[str, Any]) -> str:
        """Calculate cluster age"""
        version_info = cluster_info.get('version', {})
        items = version_info.get('items', [])
        if items:
            creation_timestamp = items[0].get('metadata', {}).get('creationTimestamp')
            if creation_timestamp:
                try:
                    from datetime import datetime
                    created = datetime.fromisoformat(creation_timestamp.replace('Z', '+00:00'))
                    now = datetime.now(created.tzinfo)
                    age = now - created
                    return str(age.days) + ' days'
                except Exception:
                    pass
        return 'Unknown'
