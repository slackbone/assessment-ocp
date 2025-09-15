"""
Módulo de análise de segurança para avaliação de cluster OpenShift
"""

import logging
import re
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class SecurityAnalyzer:
    """Analisa configuração de segurança e conformidade do cluster OpenShift"""
    
    def __init__(self, cluster_data: Dict[str, Any]):
        self.cluster_data = cluster_data
        self.analysis_results = {}
    
    def analyze(self) -> Dict[str, Any]:
        """Executa análise abrangente de segurança"""
        logger.info("Iniciando análise de segurança...")
        
        self.analysis_results = {
            'rbac_analysis': self._analyze_rbac(),
            'network_security': self._analyze_network_security(),
            'pod_security': self._analyze_pod_security(),
            'secret_management': self._analyze_secret_management(),
            'security_context_constraints': self._analyze_sccs(),
            'image_security': self._analyze_image_security(),
            'compliance_checks': self._analyze_compliance(),
            'vulnerability_assessment': self._analyze_vulnerabilities(),
            'recommendations': []
        }
        
        # Gerar recomendações
        self._generate_security_recommendations()
        
        logger.info("Análise de segurança concluída")
        return self.analysis_results
    
    def _analyze_rbac(self) -> Dict[str, Any]:
        """Analisa configuração RBAC"""
        rbac_data = self.cluster_data.get('rbac', {})
        
        rbac_analysis = {
            'cluster_roles': len(rbac_data.get('clusterroles', {}).get('items', [])),
            'cluster_role_bindings': len(rbac_data.get('clusterrolebindings', {}).get('items', [])),
            'roles': len(rbac_data.get('roles', {}).get('items', [])),
            'role_bindings': len(rbac_data.get('rolebindings', {}).get('items', [])),
            'service_accounts': len(rbac_data.get('serviceaccounts', {}).get('items', [])),
            'privileged_bindings': [],
            'overprivileged_accounts': [],
            'issues': []
        }
        
        # Analisar cluster role bindings para acesso privilegiado
        cluster_role_bindings = rbac_data.get('clusterrolebindings', {}).get('items', [])
        for crb in cluster_role_bindings:
            role_ref = crb.get('roleRef', {})
            if role_ref.get('name') in ['cluster-admin', 'admin']:
                subjects = crb.get('subjects', [])
                for subject in subjects:
                    rbac_analysis['privileged_bindings'].append({
                        'name': crb.get('metadata', {}).get('name', 'unknown'),
                        'role': role_ref.get('name'),
                        'subject': subject.get('name', 'unknown'),
                        'subject_type': subject.get('kind', 'unknown')
                    })
        
        # Analisar service accounts
        service_accounts = rbac_data.get('serviceaccounts', {}).get('items', [])
        for sa in service_accounts:
            # Verificar service accounts com muitos bindings
            sa_name = sa.get('metadata', {}).get('name', 'unknown')
            sa_namespace = sa.get('metadata', {}).get('namespace', 'unknown')
            
            # Contar role bindings para este service account
            binding_count = 0
            for rb in rbac_data.get('rolebindings', {}).get('items', []):
                subjects = rb.get('subjects', [])
                for subject in subjects:
                    if (subject.get('kind') == 'ServiceAccount' and 
                        subject.get('name') == sa_name and 
                        subject.get('namespace', '') == sa_namespace):
                        binding_count += 1
            
            if binding_count > 5:  # Limite para sobreprivilegiado
                rbac_analysis['overprivileged_accounts'].append({
                    'name': sa_name,
                    'namespace': sa_namespace,
                    'binding_count': binding_count
                })
        
        return rbac_analysis
    
    def _analyze_network_security(self) -> Dict[str, Any]:
        """Analisa configuração de segurança de rede"""
        network_policies = self.cluster_data.get('network_policies', {}).get('items', [])
        services = self.cluster_data.get('services', {}).get('items', [])
        
        network_analysis = {
            'network_policies_count': len(network_policies),
            'namespaces_with_network_policies': 0,
            'namespaces_without_network_policies': 0,
            'services_with_external_ips': 0,
            'nodeport_services': 0,
            'loadbalancer_services': 0,
            'network_policy_coverage': {},
            'issues': []
        }
        
        # Analisar network policies
        policy_namespaces = set()
        for np in network_policies:
            namespace = np.get('metadata', {}).get('namespace', 'unknown')
            policy_namespaces.add(namespace)
        
        network_analysis['namespaces_with_network_policies'] = len(policy_namespaces)
        
        # Obter todos os namespaces
        all_namespaces = set()
        for ns in self.cluster_data.get('namespaces', {}).get('items', []):
            all_namespaces.add(ns.get('metadata', {}).get('name', 'unknown'))
        
        network_analysis['namespaces_without_network_policies'] = len(all_namespaces - policy_namespaces)
        
        # Analisar services
        for service in services:
            spec = service.get('spec', {})
            service_type = spec.get('type', 'ClusterIP')
            
            if service_type == 'NodePort':
                network_analysis['nodeport_services'] += 1
            elif service_type == 'LoadBalancer':
                network_analysis['loadbalancer_services'] += 1
            
            # Verificar IPs externos
            external_ips = spec.get('externalIPs', [])
            if external_ips:
                network_analysis['services_with_external_ips'] += 1
                network_analysis['issues'].append(f"Service {service.get('metadata', {}).get('name', 'unknown')} has external IPs: {external_ips}")
        
        return network_analysis
    
    def _analyze_pod_security(self) -> Dict[str, Any]:
        """Analisa configuração de segurança de pods"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        security_configs = self.cluster_data.get('security_configs', {})
        
        pod_security_analysis = {
            'total_pods': len(pods),
            'privileged_pods': 0,
            'pods_with_host_network': 0,
            'pods_with_host_pid': 0,
            'pods_with_host_ipc': 0,
            'pods_without_security_context': 0,
            'pods_without_run_as_non_root': 0,
            'pods_without_read_only_root_filesystem': 0,
            'pods_without_allow_privilege_escalation': 0,
            'pod_security_standards': {},
            'issues': []
        }
        
        # Analisar padrões de segurança de pods
        pss_labels = security_configs.get('pod_security_standards', '')
        if pss_labels:
            lines = pss_labels.strip().split('\n')
            for line in lines:
                parts = line.split()
                if len(parts) >= 2:
                    namespace = parts[0]
                    standard = parts[1] if parts[1] != '<none>' else 'none'
                    if standard not in pod_security_analysis['pod_security_standards']:
                        pod_security_analysis['pod_security_standards'][standard] = 0
                    pod_security_analysis['pod_security_standards'][standard] += 1
        
        # Analisar pods individuais
        for pod in pods:
            spec = pod.get('spec', {})
            security_context = spec.get('securityContext', {})
            containers = spec.get('containers', [])
            
            # Verificar contexto de segurança no nível do pod
            if not security_context:
                pod_security_analysis['pods_without_security_context'] += 1
            
            # Verificar modo privilegiado
            if security_context.get('privileged', False):
                pod_security_analysis['privileged_pods'] += 1
                pod_security_analysis['issues'].append(f"Pod {pod.get('metadata', {}).get('name', 'unknown')} is running in privileged mode")
            
            # Verificar acesso ao host
            if spec.get('hostNetwork', False):
                pod_security_analysis['pods_with_host_network'] += 1
                pod_security_analysis['issues'].append(f"Pod {pod.get('metadata', {}).get('name', 'unknown')} uses host network")
            
            if spec.get('hostPID', False):
                pod_security_analysis['pods_with_host_pid'] += 1
                pod_security_analysis['issues'].append(f"Pod {pod.get('metadata', {}).get('name', 'unknown')} uses host PID")
            
            if spec.get('hostIPC', False):
                pod_security_analysis['pods_with_host_ipc'] += 1
                pod_security_analysis['issues'].append(f"Pod {pod.get('metadata', {}).get('name', 'unknown')} uses host IPC")
            
            # Analisar contextos de segurança dos containers
            for container in containers:
                container_security_context = container.get('securityContext', {})
                
                if not container_security_context:
                    pod_security_analysis['pods_without_security_context'] += 1
                
                # Verificar runAsNonRoot
                if not container_security_context.get('runAsNonRoot', False):
                    pod_security_analysis['pods_without_run_as_non_root'] += 1
                
                # Verificar readOnlyRootFilesystem
                if not container_security_context.get('readOnlyRootFilesystem', False):
                    pod_security_analysis['pods_without_read_only_root_filesystem'] += 1
                
                # Verificar allowPrivilegeEscalation
                if container_security_context.get('allowPrivilegeEscalation', True):
                    pod_security_analysis['pods_without_allow_privilege_escalation'] += 1
        
        return pod_security_analysis
    
    def _analyze_secret_management(self) -> Dict[str, Any]:
        """Analisa práticas de gerenciamento de secrets"""
        secrets = self.cluster_data.get('secrets', {}).get('items', [])
        
        secret_analysis = {
            'total_secrets': len(secrets),
            'secrets_by_type': {},
            'secrets_by_namespace': {},
            'secrets_without_encryption': 0,
            'long_lived_secrets': 0,
            'secrets_with_weak_annotations': 0,
            'issues': []
        }
        
        for secret in secrets:
            secret_type = secret.get('type', 'unknown')
            namespace = secret.get('metadata', {}).get('name', 'unknown')
            annotations = secret.get('metadata', {}).get('annotations', {})
            creation_timestamp = secret.get('metadata', {}).get('creationTimestamp', '')
            
            # Contar por tipo
            if secret_type not in secret_analysis['secrets_by_type']:
                secret_analysis['secrets_by_type'][secret_type] = 0
            secret_analysis['secrets_by_type'][secret_type] += 1
            
            # Contar por namespace
            if namespace not in secret_analysis['secrets_by_namespace']:
                secret_analysis['secrets_by_namespace'][namespace] = 0
            secret_analysis['secrets_by_namespace'][namespace] += 1
            
            # Verificar anotação de criptografia
            if not annotations.get('encryption.k8s.io/encrypted'):
                secret_analysis['secrets_without_encryption'] += 1
            
            # Verificar secrets de longa duração (mais de 90 dias)
            if creation_timestamp:
                try:
                    from datetime import datetime, timedelta
                    created = datetime.fromisoformat(creation_timestamp.replace('Z', '+00:00'))
                    if datetime.now(created.tzinfo) - created > timedelta(days=90):
                        secret_analysis['long_lived_secrets'] += 1
                except Exception:
                    pass
            
            # Verificar anotações fracas
            if not annotations.get('kubernetes.io/service-account.name'):
                secret_analysis['secrets_with_weak_annotations'] += 1
        
        return secret_analysis
    
    def _analyze_sccs(self) -> Dict[str, Any]:
        """Analisa SecurityContextConstraints"""
        sccs = self.cluster_data.get('security_context_constraints', {}).get('items', [])
        
        scc_analysis = {
            'total_sccs': len(sccs),
            'privileged_sccs': 0,
            'sccs_without_run_as_user': 0,
            'sccs_without_fs_group': 0,
            'sccs_without_supplemental_groups': 0,
            'scc_usage': {},
            'issues': []
        }
        
        for scc in sccs:
            scc_name = scc.get('metadata', {}).get('name', 'unknown')
            spec = scc.get('spec', {})
            
            # Verificar SCCs privilegiados
            if spec.get('privileged', False):
                scc_analysis['privileged_sccs'] += 1
                scc_analysis['issues'].append(f"SCC {scc_name} allows privileged containers")
            
            # Verificar configurações de segurança obrigatórias
            if not spec.get('runAsUser', {}).get('type'):
                scc_analysis['sccs_without_run_as_user'] += 1
            
            if not spec.get('fsGroup', {}).get('type'):
                scc_analysis['sccs_without_fs_group'] += 1
            
            if not spec.get('supplementalGroups', {}).get('type'):
                scc_analysis['sccs_without_supplemental_groups'] += 1
            
            # Rastrear uso de SCC (simplificado)
            scc_analysis['scc_usage'][scc_name] = {
                'privileged': spec.get('privileged', False),
                'allow_host_network': spec.get('allowHostNetwork', False),
                'allow_host_pid': spec.get('allowHostPID', False),
                'allow_host_ipc': spec.get('allowHostIPC', False)
            }
        
        return scc_analysis
    
    def _analyze_image_security(self) -> Dict[str, Any]:
        """Analisa segurança de imagens de container"""
        pods = self.cluster_data.get('pods', {}).get('items', [])
        
        image_analysis = {
            'total_images': 0,
            'images_by_registry': {},
            'images_without_digest': 0,
            'images_with_latest_tag': 0,
            'images_with_unknown_registry': 0,
            'image_pull_policies': {},
            'issues': []
        }
        
        image_set = set()
        
        for pod in pods:
            containers = pod.get('spec', {}).get('containers', [])
            for container in containers:
                image = container.get('image', '')
                image_pull_policy = container.get('imagePullPolicy', 'IfNotPresent')
                
                if image:
                    image_set.add(image)
                    
                    # Analisar registry de imagens
                    if '/' in image:
                        registry = image.split('/')[0]
                        if registry not in image_analysis['images_by_registry']:
                            image_analysis['images_by_registry'][registry] = 0
                        image_analysis['images_by_registry'][registry] += 1
                    else:
                        image_analysis['images_with_unknown_registry'] += 1
                    
                    # Verificar digest
                    if '@' not in image:
                        image_analysis['images_without_digest'] += 1
                    
                    # Verificar tag latest
                    if ':latest' in image or (':' not in image and '@' not in image):
                        image_analysis['images_with_latest_tag'] += 1
                        image_analysis['issues'].append(f"Pod {pod.get('metadata', {}).get('name', 'unknown')} uses latest tag: {image}")
                
                # Rastrear políticas de pull de imagens
                if image_pull_policy not in image_analysis['image_pull_policies']:
                    image_analysis['image_pull_policies'][image_pull_policy] = 0
                image_analysis['image_pull_policies'][image_pull_policy] += 1
        
        image_analysis['total_images'] = len(image_set)
        
        return image_analysis
    
    def _analyze_compliance(self) -> Dict[str, Any]:
        """Analisa conformidade com padrões de segurança"""
        compliance_analysis = {
            'cis_benchmark': self._check_cis_compliance(),
            'nist_guidelines': self._check_nist_compliance(),
            'pod_security_standards': self._check_pss_compliance(),
            'overall_compliance_score': 0,
            'compliance_issues': []
        }
        
        # Calcular pontuação geral de conformidade
        scores = []
        if compliance_analysis['cis_benchmark']['score'] > 0:
            scores.append(compliance_analysis['cis_benchmark']['score'])
        if compliance_analysis['nist_guidelines']['score'] > 0:
            scores.append(compliance_analysis['nist_guidelines']['score'])
        if compliance_analysis['pod_security_standards']['score'] > 0:
            scores.append(compliance_analysis['pod_security_standards']['score'])
        
        if scores:
            compliance_analysis['overall_compliance_score'] = sum(scores) / len(scores)
        
        return compliance_analysis
    
    def _check_cis_compliance(self) -> Dict[str, Any]:
        """Verifica conformidade com CIS Kubernetes Benchmark"""
        cis_checks = {
            'score': 0,
            'total_checks': 10,
            'passed_checks': 0,
            'failed_checks': [],
            'details': {}
        }
        
        # Verificação 1: Porta insegura do API Server desabilitada
        cis_checks['details']['api_server_insecure_port'] = 'Not checked - requires API server config'
        
        # Verificação 2: RBAC habilitado
        rbac_data = self.cluster_data.get('rbac', {})
        if rbac_data.get('clusterroles', {}).get('items'):
            cis_checks['passed_checks'] += 1
            cis_checks['details']['rbac_enabled'] = 'Passed'
        else:
            cis_checks['failed_checks'].append('RBAC not properly configured')
            cis_checks['details']['rbac_enabled'] = 'Failed'
        
        # Verificação 3: Tokens de service account não montados
        pods = self.cluster_data.get('pods', {}).get('items', [])
        tokens_mounted = 0
        for pod in pods:
            spec = pod.get('spec', {})
            if spec.get('automountServiceAccountToken', True):
                tokens_mounted += 1
        
        if tokens_mounted == 0:
            cis_checks['passed_checks'] += 1
            cis_checks['details']['service_account_tokens'] = 'Passed'
        else:
            cis_checks['failed_checks'].append(f'{tokens_mounted} pods have service account tokens mounted')
            cis_checks['details']['service_account_tokens'] = 'Failed'
        
        # Verificação 4: Network policies implementadas
        network_policies = self.cluster_data.get('network_policies', {}).get('items', [])
        if len(network_policies) > 0:
            cis_checks['passed_checks'] += 1
            cis_checks['details']['network_policies'] = 'Passed'
        else:
            cis_checks['failed_checks'].append('No network policies found')
            cis_checks['details']['network_policies'] = 'Failed'
        
        # Verificação 5: Padrões de Segurança de Pods
        security_configs = self.cluster_data.get('security_configs', {})
        pss_labels = security_configs.get('pod_security_standards', '')
        if pss_labels and 'restricted' in pss_labels:
            cis_checks['passed_checks'] += 1
            cis_checks['details']['pod_security_standards'] = 'Passed'
        else:
            cis_checks['failed_checks'].append('Pod Security Standards not properly configured')
            cis_checks['details']['pod_security_standards'] = 'Failed'
        
        # Calcular pontuação
        if cis_checks['total_checks'] > 0:
            cis_checks['score'] = (cis_checks['passed_checks'] / cis_checks['total_checks']) * 100
        
        return cis_checks
    
    def _check_nist_compliance(self) -> Dict[str, Any]:
        """Verifica conformidade com NIST Cybersecurity Framework"""
        nist_checks = {
            'score': 0,
            'total_checks': 8,
            'passed_checks': 0,
            'failed_checks': [],
            'details': {}
        }
        
        # Verificação 1: Gerenciamento de Identidade e Acesso
        rbac_data = self.cluster_data.get('rbac', {})
        if rbac_data.get('clusterroles', {}).get('items'):
            nist_checks['passed_checks'] += 1
            nist_checks['details']['iam'] = 'Passed'
        else:
            nist_checks['failed_checks'].append('Insufficient IAM controls')
            nist_checks['details']['iam'] = 'Failed'
        
        # Verificação 2: Proteção de Dados
        secrets = self.cluster_data.get('secrets', {}).get('items', [])
        encrypted_secrets = 0
        for secret in secrets:
            annotations = secret.get('metadata', {}).get('annotations', {})
            if annotations.get('encryption.k8s.io/encrypted'):
                encrypted_secrets += 1
        
        if encrypted_secrets > 0:
            nist_checks['passed_checks'] += 1
            nist_checks['details']['data_protection'] = 'Passed'
        else:
            nist_checks['failed_checks'].append('No encrypted secrets found')
            nist_checks['details']['data_protection'] = 'Failed'
        
        # Verificação 3: Segurança de Rede
        network_policies = self.cluster_data.get('network_policies', {}).get('items', [])
        if len(network_policies) > 0:
            nist_checks['passed_checks'] += 1
            nist_checks['details']['network_security'] = 'Passed'
        else:
            nist_checks['failed_checks'].append('No network policies implemented')
            nist_checks['details']['network_security'] = 'Failed'
        
        # Calcular pontuação
        if nist_checks['total_checks'] > 0:
            nist_checks['score'] = (nist_checks['passed_checks'] / nist_checks['total_checks']) * 100
        
        return nist_checks
    
    def _check_pss_compliance(self) -> Dict[str, Any]:
        """Verifica conformidade com Padrões de Segurança de Pods"""
        pss_checks = {
            'score': 0,
            'total_checks': 3,
            'passed_checks': 0,
            'failed_checks': [],
            'details': {}
        }
        
        # Verificação 1: Namespaces têm labels PSS
        security_configs = self.cluster_data.get('security_configs', {})
        pss_labels = security_configs.get('pod_security_standards', '')
        if pss_labels:
            pss_checks['passed_checks'] += 1
            pss_checks['details']['pss_labels'] = 'Passed'
        else:
            pss_checks['failed_checks'].append('No Pod Security Standards labels found')
            pss_checks['details']['pss_labels'] = 'Failed'
        
        # Verificação 2: Uso restrito de SCC
        sccs = self.cluster_data.get('security_context_constraints', {}).get('items', [])
        privileged_sccs = 0
        for scc in sccs:
            if scc.get('spec', {}).get('privileged', False):
                privileged_sccs += 1
        
        if privileged_sccs == 0:
            pss_checks['passed_checks'] += 1
            pss_checks['details']['restricted_sccs'] = 'Passed'
        else:
            pss_checks['failed_checks'].append(f'{privileged_sccs} privileged SCCs found')
            pss_checks['details']['restricted_sccs'] = 'Failed'
        
        # Verificação 3: Contextos de segurança de pods
        pods = self.cluster_data.get('pods', {}).get('items', [])
        secure_pods = 0
        for pod in pods:
            containers = pod.get('spec', {}).get('containers', [])
            all_secure = True
            for container in containers:
                security_context = container.get('securityContext', {})
                if not security_context.get('runAsNonRoot', False):
                    all_secure = False
                    break
            if all_secure:
                secure_pods += 1
        
        if secure_pods > 0:
            pss_checks['passed_checks'] += 1
            pss_checks['details']['secure_pods'] = 'Passed'
        else:
            pss_checks['failed_checks'].append('No pods with secure contexts found')
            pss_checks['details']['secure_pods'] = 'Failed'
        
        # Calcular pontuação
        if pss_checks['total_checks'] > 0:
            pss_checks['score'] = (pss_checks['passed_checks'] / pss_checks['total_checks']) * 100
        
        return pss_checks
    
    def _analyze_vulnerabilities(self) -> Dict[str, Any]:
        """Analisa vulnerabilidades potenciais"""
        vulnerability_analysis = {
            'high_risk_issues': [],
            'medium_risk_issues': [],
            'low_risk_issues': [],
            'total_vulnerabilities': 0,
            'risk_score': 0
        }
        
        # Verificar configurações de alto risco
        pods = self.cluster_data.get('pods', {}).get('items', [])
        for pod in pods:
            spec = pod.get('spec', {})
            
            # Pods privilegiados
            if spec.get('securityContext', {}).get('privileged', False):
                vulnerability_analysis['high_risk_issues'].append({
                    'type': 'Privileged Pod',
                    'pod': pod.get('metadata', {}).get('name', 'unknown'),
                    'namespace': pod.get('metadata', {}).get('namespace', 'unknown'),
                    'description': 'Pod running in privileged mode'
                })
            
            # Acesso à rede do host
            if spec.get('hostNetwork', False):
                vulnerability_analysis['high_risk_issues'].append({
                    'type': 'Host Network Access',
                    'pod': pod.get('metadata', {}).get('name', 'unknown'),
                    'namespace': pod.get('metadata', {}).get('namespace', 'unknown'),
                    'description': 'Pod has access to host network'
                })
        
        # Verificar configurações de risco médio
        services = self.cluster_data.get('services', {}).get('items', [])
        for service in services:
            spec = service.get('spec', {})
            if spec.get('type') == 'NodePort':
                vulnerability_analysis['medium_risk_issues'].append({
                    'type': 'NodePort Service',
                    'service': service.get('metadata', {}).get('name', 'unknown'),
                    'namespace': service.get('metadata', {}).get('namespace', 'unknown'),
                    'description': 'Service exposed via NodePort'
                })
        
        # Calcular pontuação de risco
        high_risk_count = len(vulnerability_analysis['high_risk_issues'])
        medium_risk_count = len(vulnerability_analysis['medium_risk_issues'])
        low_risk_count = len(vulnerability_analysis['low_risk_issues'])
        
        vulnerability_analysis['total_vulnerabilities'] = high_risk_count + medium_risk_count + low_risk_count
        vulnerability_analysis['risk_score'] = (high_risk_count * 3 + medium_risk_count * 2 + low_risk_count * 1)
        
        return vulnerability_analysis
    
    def _generate_security_recommendations(self):
        """Gera recomendações de segurança"""
        recommendations = []
        
        # Recomendações RBAC
        rbac_analysis = self.analysis_results.get('rbac_analysis', {})
        if rbac_analysis.get('privileged_bindings'):
            recommendations.append({
                'category': 'RBAC',
                'priority': 'High',
                'title': 'Review Privileged Access',
                'description': f"{len(rbac_analysis['privileged_bindings'])} privileged bindings found. Review and minimize privileged access.",
                'impact': 'High'
            })
        
        # Recomendações de segurança de rede
        network_analysis = self.analysis_results.get('network_security', {})
        if network_analysis.get('namespaces_without_network_policies', 0) > 0:
            recommendations.append({
                'category': 'Network Security',
                'priority': 'High',
                'title': 'Implement Network Policies',
                'description': f"{network_analysis['namespaces_without_network_policies']} namespaces lack network policies. Implement micro-segmentation.",
                'impact': 'High'
            })
        
        # Recomendações de segurança de pods
        pod_security = self.analysis_results.get('pod_security', {})
        if pod_security.get('privileged_pods', 0) > 0:
            recommendations.append({
                'category': 'Pod Security',
                'priority': 'High',
                'title': 'Remove Privileged Pods',
                'description': f"{pod_security['privileged_pods']} pods running in privileged mode. Remove privileged access where possible.",
                'impact': 'High'
            })
        
        # Recomendações de segurança de imagens
        image_analysis = self.analysis_results.get('image_security', {})
        if image_analysis.get('images_with_latest_tag', 0) > 0:
            recommendations.append({
                'category': 'Image Security',
                'priority': 'Medium',
                'title': 'Use Specific Image Tags',
                'description': f"{image_analysis['images_with_latest_tag']} images using latest tag. Use specific version tags for better security.",
                'impact': 'Medium'
            })
        
        # Recomendações de conformidade
        compliance = self.analysis_results.get('compliance_checks', {})
        if compliance.get('overall_compliance_score', 0) < 70:
            recommendations.append({
                'category': 'Compliance',
                'priority': 'High',
                'title': 'Improve Security Compliance',
                'description': f"Overall compliance score is {compliance['overall_compliance_score']:.1f}%. Implement missing security controls.",
                'impact': 'High'
            })
        
        self.analysis_results['recommendations'] = recommendations
