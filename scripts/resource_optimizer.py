"""
Módulo de análise de otimização de recursos para avaliação de cluster OpenShift
"""

import logging
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class ResourceOptimizer:
    """Analisa uso de recursos e fornece recomendações de otimização"""
    
    def __init__(self, cluster_data: Dict[str, Any]):
        self.cluster_data = cluster_data
        self.analysis_results = {}
    
    def analyze(self) -> Dict[str, Any]:
        """Executa análise abrangente de otimização de recursos"""
        logger.info("Iniciando análise de otimização de recursos...")
        
        self.analysis_results = {
            'resource_usage': self._analyze_resource_usage(),
            'resource_requests_limits': self._analyze_requests_limits(),
            'resource_quotas': self._analyze_resource_quotas(),
            'limit_ranges': self._analyze_limit_ranges(),
            'waste_analysis': self._analyze_resource_waste(),
            'scaling_opportunities': self._analyze_scaling_opportunities(),
            'cost_optimization': self._analyze_cost_optimization(),
            'recommendations': []
        }
        
        # Gerar recomendações
        self._generate_optimization_recommendations()
        
        logger.info("Análise de otimização de recursos concluída")
        return self.analysis_results
    
    def _analyze_resource_usage(self) -> Dict[str, Any]:
        """Analisa uso atual de recursos"""
        metrics = self.cluster_data.get('metrics', {})
        nodes = self.cluster_data.get('nodes', {}).get('items', [])
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        usage_analysis = {
            'node_usage': self._parse_node_metrics(metrics.get('node_usage', '')),
            'pod_usage': self._parse_pod_metrics(metrics.get('pod_usage', '')),
            'total_cpu_capacity': 0,
            'total_memory_capacity': 0,
            'total_cpu_requests': 0,
            'total_memory_requests': 0,
            'total_cpu_limits': 0,
            'total_memory_limits': 0,
            'cpu_utilization': 0,
            'memory_utilization': 0
        }
        
        # Calculate total capacity
        for node in nodes:
            capacity = node.get('status', {}).get('capacity', {})
            cpu_capacity = self._parse_cpu_value(capacity.get('cpu', '0'))
            memory_capacity = self._parse_memory_value(capacity.get('memory', '0'))
            
            usage_analysis['total_cpu_capacity'] += cpu_capacity
            usage_analysis['total_memory_capacity'] += memory_capacity
        
        # Calculate total requests and limits
        for pod in pods:
            containers = pod.get('spec', {}).get('containers', [])
            for container in containers:
                resources = container.get('resources', {})
                requests = resources.get('requests', {})
                limits = resources.get('limits', {})
                
                # CPU requests and limits
                cpu_request = self._parse_cpu_value(requests.get('cpu', '0'))
                cpu_limit = self._parse_cpu_value(limits.get('cpu', '0'))
                usage_analysis['total_cpu_requests'] += cpu_request
                usage_analysis['total_cpu_limits'] += cpu_limit
                
                # Memory requests and limits
                memory_request = self._parse_memory_value(requests.get('memory', '0'))
                memory_limit = self._parse_memory_value(limits.get('memory', '0'))
                usage_analysis['total_memory_requests'] += memory_request
                usage_analysis['total_memory_limits'] += memory_limit
        
        # Calculate utilization percentages
        if usage_analysis['total_cpu_capacity'] > 0:
            usage_analysis['cpu_utilization'] = (usage_analysis['total_cpu_requests'] / usage_analysis['total_cpu_capacity']) * 100
        
        if usage_analysis['total_memory_capacity'] > 0:
            usage_analysis['memory_utilization'] = (usage_analysis['total_memory_requests'] / usage_analysis['total_memory_capacity']) * 100
        
        return usage_analysis
    
    def _analyze_requests_limits(self) -> Dict[str, Any]:
        """Analyze resource requests and limits configuration"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        requests_limits_analysis = {
            'pods_without_requests': 0,
            'pods_without_limits': 0,
            'pods_without_resources': 0,
            'containers_without_requests': 0,
            'containers_without_limits': 0,
            'containers_without_resources': 0,
            'cpu_requests_ratio': {},
            'memory_requests_ratio': {},
            'issues': []
        }
        
        for pod in pods:
            containers = pod.get('spec', {}).get('containers', [])
            pod_has_requests = False
            pod_has_limits = False
            pod_has_resources = False
            
            for container in containers:
                resources = container.get('resources', {})
                requests = resources.get('requests', {})
                limits = resources.get('limits', {})
                
                if not resources:
                    requests_limits_analysis['containers_without_resources'] += 1
                    requests_limits_analysis['issues'].append(f"Container {container.get('name', 'unknown')} in pod {pod.get('metadata', {}).get('name', 'unknown')} has no resource specifications")
                else:
                    pod_has_resources = True
                
                if not requests:
                    requests_limits_analysis['containers_without_requests'] += 1
                else:
                    pod_has_requests = True
                    
                    # Analyze CPU request ratios
                    cpu_request = requests.get('cpu', '0')
                    cpu_limit = limits.get('cpu', '0')
                    if cpu_request != '0' and cpu_limit != '0':
                        ratio = self._calculate_cpu_ratio(cpu_request, cpu_limit)
                        if ratio not in requests_limits_analysis['cpu_requests_ratio']:
                            requests_limits_analysis['cpu_requests_ratio'][ratio] = 0
                        requests_limits_analysis['cpu_requests_ratio'][ratio] += 1
                
                if not limits:
                    requests_limits_analysis['containers_without_limits'] += 1
                else:
                    pod_has_limits = True
                    
                    # Analyze memory request ratios
                    memory_request = requests.get('memory', '0')
                    memory_limit = limits.get('memory', '0')
                    if memory_request != '0' and memory_limit != '0':
                        ratio = self._calculate_memory_ratio(memory_request, memory_limit)
                        if ratio not in requests_limits_analysis['memory_requests_ratio']:
                            requests_limits_analysis['memory_requests_ratio'][ratio] = 0
                        requests_limits_analysis['memory_requests_ratio'][ratio] += 1
            
            if not pod_has_resources:
                requests_limits_analysis['pods_without_resources'] += 1
            if not pod_has_requests:
                requests_limits_analysis['pods_without_requests'] += 1
            if not pod_has_limits:
                requests_limits_analysis['pods_without_limits'] += 1
        
        return requests_limits_analysis
    
    def _analyze_resource_quotas(self) -> Dict[str, Any]:
        """Analyze resource quotas configuration"""
        resource_quotas = self.cluster_data.get('resource_quotas', {}).get('items', [])
        namespaces = self.cluster_data.get('namespaces', {}).get('items', [])
        
        quota_analysis = {
            'total_quotas': len(resource_quotas),
            'namespaces_with_quotas': 0,
            'namespaces_without_quotas': 0,
            'quota_utilization': {},
            'quota_types': {},
            'issues': []
        }
        
        quota_namespaces = set()
        for quota in resource_quotas:
            namespace = quota.get('metadata', {}).get('namespace', 'unknown')
            quota_namespaces.add(namespace)
            
            # Analyze quota types
            spec = quota.get('spec', {}).get('hard', {})
            for resource_type in spec.keys():
                if resource_type not in quota_analysis['quota_types']:
                    quota_analysis['quota_types'][resource_type] = 0
                quota_analysis['quota_types'][resource_type] += 1
            
            # Analyze quota utilization
            status = quota.get('status', {})
            used = status.get('used', {})
            hard = status.get('hard', {})
            
            for resource, used_value in used.items():
                hard_value = hard.get(resource, '0')
                if hard_value != '0':
                    utilization = self._calculate_quota_utilization(used_value, hard_value)
                    if resource not in quota_analysis['quota_utilization']:
                        quota_analysis['quota_utilization'][resource] = []
                    quota_analysis['quota_utilization'][resource].append({
                        'namespace': namespace,
                        'utilization': utilization,
                        'used': used_value,
                        'hard': hard_value
                    })
        
        quota_analysis['namespaces_with_quotas'] = len(quota_namespaces)
        quota_analysis['namespaces_without_quotas'] = len(namespaces) - len(quota_namespaces)
        
        return quota_analysis
    
    def _analyze_limit_ranges(self) -> Dict[str, Any]:
        """Analyze limit ranges configuration"""
        limit_ranges = self.cluster_data.get('limit_ranges', {}).get('items', [])
        namespaces = self.cluster_data.get('namespaces', {}).get('items', [])
        
        limit_analysis = {
            'total_limit_ranges': len(limit_ranges),
            'namespaces_with_limits': 0,
            'namespaces_without_limits': 0,
            'limit_types': {},
            'default_limits': {},
            'default_requests': {},
            'issues': []
        }
        
        limit_namespaces = set()
        for limit_range in limit_ranges:
            namespace = limit_range.get('metadata', {}).get('namespace', 'unknown')
            limit_namespaces.add(namespace)
            
            limits = limit_range.get('spec', {}).get('limits', [])
            for limit in limits:
                limit_type = limit.get('type', 'unknown')
                if limit_type not in limit_analysis['limit_types']:
                    limit_analysis['limit_types'][limit_type] = 0
                limit_analysis['limit_types'][limit_type] += 1
                
                # Analyze default values
                default = limit.get('default', {})
                default_request = limit.get('defaultRequest', {})
                
                for resource, value in default.items():
                    if resource not in limit_analysis['default_limits']:
                        limit_analysis['default_limits'][resource] = []
                    limit_analysis['default_limits'][resource].append({
                        'namespace': namespace,
                        'value': value,
                        'type': limit_type
                    })
                
                for resource, value in default_request.items():
                    if resource not in limit_analysis['default_requests']:
                        limit_analysis['default_requests'][resource] = []
                    limit_analysis['default_requests'][resource].append({
                        'namespace': namespace,
                        'value': value,
                        'type': limit_type
                    })
        
        limit_analysis['namespaces_with_limits'] = len(limit_namespaces)
        limit_analysis['namespaces_without_limits'] = len(namespaces) - len(limit_namespaces)
        
        return limit_analysis
    
    def _analyze_resource_waste(self) -> Dict[str, Any]:
        """Analyze resource waste and inefficiencies"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        waste_analysis = {
            'over_provisioned_pods': 0,
            'under_provisioned_pods': 0,
            'pods_without_requests': 0,
            'pods_without_limits': 0,
            'excessive_cpu_limits': 0,
            'excessive_memory_limits': 0,
            'waste_estimates': {
                'cpu_waste_percentage': 0,
                'memory_waste_percentage': 0,
                'estimated_monthly_cost_savings': 0
            },
            'issues': []
        }
        
        for pod in pods:
            containers = pod.get('spec', {}).get('containers', [])
            for container in containers:
                resources = container.get('resources', {})
                requests = resources.get('requests', {})
                limits = resources.get('limits', {})
                
                if not requests:
                    waste_analysis['pods_without_requests'] += 1
                    waste_analysis['issues'].append(f"Pod {pod.get('metadata', {}).get('name', 'unknown')} has no resource requests")
                
                if not limits:
                    waste_analysis['pods_without_limits'] += 1
                
                # Analyze over-provisioning
                cpu_request = self._parse_cpu_value(requests.get('cpu', '0'))
                cpu_limit = self._parse_cpu_value(limits.get('cpu', '0'))
                memory_request = self._parse_memory_value(requests.get('memory', '0'))
                memory_limit = self._parse_memory_value(limits.get('memory', '0'))
                
                # Check for excessive limits (more than 2x requests)
                if cpu_request > 0 and cpu_limit > 0:
                    if cpu_limit > cpu_request * 2:
                        waste_analysis['excessive_cpu_limits'] += 1
                
                if memory_request > 0 and memory_limit > 0:
                    if memory_limit > memory_request * 2:
                        waste_analysis['excessive_memory_limits'] += 1
        
        return waste_analysis
    
    def _analyze_scaling_opportunities(self) -> Dict[str, Any]:
        """Analyze scaling opportunities"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        deployments = self.cluster_data.get('deployments', {}).get('items', [])
        
        scaling_analysis = {
            'deployments_without_hpa': 0,
            'deployments_without_vpa': 0,
            'single_replica_deployments': 0,
            'high_replica_deployments': 0,
            'scaling_opportunities': [],
            'issues': []
        }
        
        for deployment in deployments:
            spec = deployment.get('spec', {})
            replicas = spec.get('replicas', 1)
            
            if replicas == 1:
                scaling_analysis['single_replica_deployments'] += 1
                scaling_analysis['scaling_opportunities'].append({
                    'type': 'horizontal_scaling',
                    'deployment': deployment.get('metadata', {}).get('name', 'unknown'),
                    'namespace': deployment.get('metadata', {}).get('namespace', 'unknown'),
                    'current_replicas': replicas,
                    'recommendation': 'Consider horizontal scaling for better availability'
                })
            
            if replicas > 10:
                scaling_analysis['high_replica_deployments'] += 1
        
        # Check for HPA and VPA (simplified - in real implementation, you'd check for these resources)
        scaling_analysis['deployments_without_hpa'] = len(deployments)
        scaling_analysis['deployments_without_vpa'] = len(deployments)
        
        return scaling_analysis
    
    def _analyze_cost_optimization(self) -> Dict[str, Any]:
        """Analyze cost optimization opportunities"""
        nodes = self.cluster_data.get('nodes', {}).get('items', [])
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        cost_analysis = {
            'node_efficiency': {},
            'resource_efficiency': {},
            'cost_savings_opportunities': [],
            'estimated_savings': {
                'cpu_optimization': 0,
                'memory_optimization': 0,
                'node_rightsizing': 0
            }
        }
        
        # Analyze node efficiency
        for node in nodes:
            node_name = node.get('metadata', {}).get('name', 'unknown')
            capacity = node.get('status', {}).get('capacity', {})
            
            cpu_capacity = self._parse_cpu_value(capacity.get('cpu', '0'))
            memory_capacity = self._parse_memory_value(capacity.get('memory', '0'))
            
            # Count pods on this node
            pods_on_node = 0
            for pod in pods:
                node_name_pod = pod.get('spec', {}).get('nodeName', '')
                if node_name_pod == node_name:
                    pods_on_node += 1
            
            cost_analysis['node_efficiency'][node_name] = {
                'cpu_capacity': cpu_capacity,
                'memory_capacity': memory_capacity,
                'pods_count': pods_on_node,
                'efficiency_score': pods_on_node / max(cpu_capacity, 1)  # Simple efficiency metric
            }
        
        return cost_analysis
    
    def _generate_optimization_recommendations(self):
        """Generate optimization recommendations"""
        recommendations = []
        
        # Resource requests/limits recommendations
        requests_limits = self.analysis_results.get('resource_requests_limits', {})
        if requests_limits.get('containers_without_resources', 0) > 0:
            recommendations.append({
                'category': 'Resource Management',
                'priority': 'High',
                'title': 'Set Resource Requests and Limits',
                'description': f"{requests_limits['containers_without_resources']} containers have no resource specifications. Set appropriate requests and limits.",
                'impact': 'High'
            })
        
        # Resource quota recommendations
        quota_analysis = self.analysis_results.get('resource_quotas', {})
        if quota_analysis.get('namespaces_without_quotas', 0) > 0:
            recommendations.append({
                'category': 'Resource Management',
                'priority': 'Medium',
                'title': 'Implement Resource Quotas',
                'description': f"{quota_analysis['namespaces_without_quotas']} namespaces have no resource quotas. Implement quotas to prevent resource exhaustion.",
                'impact': 'Medium'
            })
        
        # Scaling recommendations
        scaling_analysis = self.analysis_results.get('scaling_opportunities', {})
        if scaling_analysis.get('single_replica_deployments', 0) > 0:
            recommendations.append({
                'category': 'Scaling',
                'priority': 'Medium',
                'title': 'Implement Horizontal Scaling',
                'description': f"{scaling_analysis['single_replica_deployments']} deployments have only 1 replica. Consider scaling for better availability.",
                'impact': 'Medium'
            })
        
        # Resource utilization recommendations
        resource_usage = self.analysis_results.get('resource_usage', {})
        if resource_usage.get('cpu_utilization', 0) < 30:
            recommendations.append({
                'category': 'Cost Optimization',
                'priority': 'Low',
                'title': 'Optimize CPU Utilization',
                'description': f"CPU utilization is {resource_usage['cpu_utilization']:.1f}%. Consider right-sizing nodes or consolidating workloads.",
                'impact': 'Low'
            })
        
        self.analysis_results['recommendations'] = recommendations
    
    def _parse_node_metrics(self, metrics_output: str) -> List[Dict[str, Any]]:
        """Parse node metrics output"""
        metrics = []
        if not metrics_output:
            return metrics
        
        lines = metrics_output.strip().split('\n')[1:]  # Skip header
        for line in lines:
            parts = line.split()
            if len(parts) >= 3:
                metrics.append({
                    'node': parts[0],
                    'cpu': parts[1],
                    'memory': parts[2]
                })
        
        return metrics
    
    def _parse_pod_metrics(self, metrics_output: str) -> List[Dict[str, Any]]:
        """Parse pod metrics output"""
        metrics = []
        if not metrics_output:
            return metrics
        
        lines = metrics_output.strip().split('\n')[1:]  # Skip header
        for line in lines:
            parts = line.split()
            if len(parts) >= 4:
                metrics.append({
                    'namespace': parts[0],
                    'pod': parts[1],
                    'cpu': parts[2],
                    'memory': parts[3]
                })
        
        return metrics
    
    def _parse_cpu_value(self, cpu_str: str) -> float:
        """Parse CPU value to cores"""
        if not cpu_str or cpu_str == '0':
            return 0.0
        
        if cpu_str.endswith('m'):
            return int(cpu_str[:-1]) / 1000.0
        else:
            return float(cpu_str)
    
    def _parse_memory_value(self, memory_str: str) -> float:
        """Parse memory value to GB"""
        if not memory_str or memory_str == '0':
            return 0.0
        
        if memory_str.endswith('Ki'):
            return int(memory_str[:-2]) / 1024 / 1024
        elif memory_str.endswith('Mi'):
            return int(memory_str[:-2]) / 1024
        elif memory_str.endswith('Gi'):
            return int(memory_str[:-2])
        elif memory_str.endswith('Ti'):
            return int(memory_str[:-2]) * 1024
        else:
            # Assume bytes
            return int(memory_str) / 1024 / 1024 / 1024
    
    def _calculate_cpu_ratio(self, request: str, limit: str) -> str:
        """Calculate CPU request to limit ratio"""
        try:
            req_val = self._parse_cpu_value(request)
            lim_val = self._parse_cpu_value(limit)
            if lim_val > 0:
                ratio = req_val / lim_val
                if ratio <= 0.5:
                    return 'low'
                elif ratio <= 0.8:
                    return 'medium'
                else:
                    return 'high'
        except Exception:
            pass
        return 'unknown'
    
    def _calculate_memory_ratio(self, request: str, limit: str) -> str:
        """Calculate memory request to limit ratio"""
        try:
            req_val = self._parse_memory_value(request)
            lim_val = self._parse_memory_value(limit)
            if lim_val > 0:
                ratio = req_val / lim_val
                if ratio <= 0.5:
                    return 'low'
                elif ratio <= 0.8:
                    return 'medium'
                else:
                    return 'high'
        except Exception:
            pass
        return 'unknown'
    
    def _calculate_quota_utilization(self, used: str, hard: str) -> float:
        """Calculate quota utilization percentage"""
        try:
            used_val = self._parse_cpu_value(used) if 'cpu' in used.lower() else self._parse_memory_value(used)
            hard_val = self._parse_cpu_value(hard) if 'cpu' in hard.lower() else self._parse_memory_value(hard)
            if hard_val > 0:
                return (used_val / hard_val) * 100
        except Exception:
            pass
        return 0.0
