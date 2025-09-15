"""
Módulo de geração de relatórios para avaliação de cluster OpenShift
"""

import json
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Any, Optional
import weasyprint
from jinja2 import Template

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Gera relatórios abrangentes de avaliação em múltiplos formatos"""
    
    def __init__(self, settings, analysis_results: Dict[str, Any]):
        self.settings = settings
        self.analysis_results = analysis_results
        self.report_data = self._prepare_report_data()
    
    def generate_report(self) -> Path:
        """Gera relatório no formato especificado"""
        logger.info(f"Gerando relatório {self.settings.output_format}...")
        
        if self.settings.output_format == 'html':
            return self._generate_html_report()
        elif self.settings.output_format == 'pdf':
            return self._generate_pdf_report()
        elif self.settings.output_format == 'json':
            return self._generate_json_report()
        elif self.settings.output_format == 'markdown':
            return self._generate_markdown_report()
        else:
            raise ValueError(f"Unsupported output format: {self.settings.output_format}")
    
    def _prepare_report_data(self) -> Dict[str, Any]:
        """Prepara dados consolidados do relatório"""
        report_data = {
            'metadata': {
                'title': self.settings.report_title,
                'company': self.settings.company_name,
                'assessment_date': self.settings.assessment_date,
                'cluster_url': self.settings.cluster_url,
                'generated_at': datetime.now().isoformat(),
                'version': '1.0.0'
            },
            'executive_summary': self._generate_executive_summary(),
            'analysis_results': self.analysis_results,
            'recommendations': self._consolidate_recommendations(),
            'risk_assessment': self._generate_risk_assessment(),
            'compliance_summary': self._generate_compliance_summary()
        }
        
        return report_data
    
    def _generate_executive_summary(self) -> Dict[str, Any]:
        """Generate executive summary"""
        summary = {
            'overall_score': 0,
            'critical_issues': 0,
            'high_priority_recommendations': 0,
            'medium_priority_recommendations': 0,
            'low_priority_recommendations': 0,
            'key_findings': [],
            'risk_level': 'Unknown'
        }
        
        # Count recommendations by priority
        all_recommendations = []
        for analysis_type, results in self.analysis_results.items():
            if isinstance(results, dict) and 'recommendations' in results:
                all_recommendations.extend(results['recommendations'])
        
        for rec in all_recommendations:
            priority = rec.get('priority', 'Low').lower()
            if priority == 'high':
                summary['high_priority_recommendations'] += 1
            elif priority == 'medium':
                summary['medium_priority_recommendations'] += 1
            else:
                summary['low_priority_recommendations'] += 1
        
        # Calculate overall score
        scores = []
        if 'architecture' in self.analysis_results:
            # Calculate architecture score based on issues
            arch_results = self.analysis_results['architecture']
            arch_score = 100
            if arch_results.get('node_analysis', {}).get('not_ready_nodes', 0) > 0:
                arch_score -= 20
            if arch_results.get('high_availability', {}).get('master_nodes', 0) < 3:
                arch_score -= 30
            scores.append(arch_score)
        
        if 'security' in self.analysis_results:
            # Calculate security score
            sec_results = self.analysis_results['security']
            compliance = sec_results.get('compliance_checks', {})
            sec_score = compliance.get('overall_compliance_score', 0)
            scores.append(sec_score)
        
        if 'best_practices' in self.analysis_results:
            # Calculate best practices score
            bp_results = self.analysis_results['best_practices']
            bp_scores = []
            for key, value in bp_results.items():
                if isinstance(value, dict) and 'score' in value:
                    bp_scores.append(value['score'])
            if bp_scores:
                scores.append(sum(bp_scores) / len(bp_scores))
        
        if scores:
            summary['overall_score'] = sum(scores) / len(scores)
        
        # Determine risk level
        if summary['overall_score'] >= 80:
            summary['risk_level'] = 'Low'
        elif summary['overall_score'] >= 60:
            summary['risk_level'] = 'Medium'
        else:
            summary['risk_level'] = 'High'
        
        # Generate key findings
        if summary['high_priority_recommendations'] > 0:
            summary['key_findings'].append(f"{summary['high_priority_recommendations']} high-priority issues require immediate attention")
        
        if summary['overall_score'] < 70:
            summary['key_findings'].append("Overall cluster health score is below recommended threshold")
        
        if 'security' in self.analysis_results:
            sec_results = self.analysis_results['security']
            vuln_analysis = sec_results.get('vulnerability_assessment', {})
            if vuln_analysis.get('high_risk_issues'):
                summary['key_findings'].append(f"{len(vuln_analysis['high_risk_issues'])} high-risk security vulnerabilities identified")
        
        return summary
    
    def _consolidate_recommendations(self) -> List[Dict[str, Any]]:
        """Consolidate all recommendations from different analyses"""
        all_recommendations = []
        
        for analysis_type, results in self.analysis_results.items():
            if isinstance(results, dict) and 'recommendations' in results:
                for rec in results['recommendations']:
                    rec['analysis_type'] = analysis_type
                    all_recommendations.append(rec)
        
        # Sort by priority
        priority_order = {'High': 3, 'Medium': 2, 'Low': 1}
        all_recommendations.sort(key=lambda x: priority_order.get(x.get('priority', 'Low'), 1), reverse=True)
        
        return all_recommendations
    
    def _generate_risk_assessment(self) -> Dict[str, Any]:
        """Generate risk assessment summary"""
        risk_assessment = {
            'overall_risk_level': 'Unknown',
            'risk_categories': {
                'security': {'level': 'Unknown', 'issues': 0},
                'availability': {'level': 'Unknown', 'issues': 0},
                'performance': {'level': 'Unknown', 'issues': 0},
                'compliance': {'level': 'Unknown', 'issues': 0}
            },
            'mitigation_priorities': []
        }
        
        # Assess security risk
        if 'security' in self.analysis_results:
            sec_results = self.analysis_results['security']
            vuln_analysis = sec_results.get('vulnerability_assessment', {})
            high_risk = len(vuln_analysis.get('high_risk_issues', []))
            medium_risk = len(vuln_analysis.get('medium_risk_issues', []))
            
            if high_risk > 0:
                risk_assessment['risk_categories']['security']['level'] = 'High'
            elif medium_risk > 0:
                risk_assessment['risk_categories']['security']['level'] = 'Medium'
            else:
                risk_assessment['risk_categories']['security']['level'] = 'Low'
            
            risk_assessment['risk_categories']['security']['issues'] = high_risk + medium_risk
        
        # Assess availability risk
        if 'architecture' in self.analysis_results:
            arch_results = self.analysis_results['architecture']
            ha_analysis = arch_results.get('high_availability', {})
            issues = len(ha_analysis.get('issues', []))
            
            if issues > 2:
                risk_assessment['risk_categories']['availability']['level'] = 'High'
            elif issues > 0:
                risk_assessment['risk_categories']['availability']['level'] = 'Medium'
            else:
                risk_assessment['risk_categories']['availability']['level'] = 'Low'
            
            risk_assessment['risk_categories']['availability']['issues'] = issues
        
        # Determine overall risk level
        risk_levels = [cat['level'] for cat in risk_assessment['risk_categories'].values()]
        if 'High' in risk_levels:
            risk_assessment['overall_risk_level'] = 'High'
        elif 'Medium' in risk_levels:
            risk_assessment['overall_risk_level'] = 'Medium'
        else:
            risk_assessment['overall_risk_level'] = 'Low'
        
        return risk_assessment
    
    def _generate_compliance_summary(self) -> Dict[str, Any]:
        """Generate compliance summary"""
        compliance_summary = {
            'overall_compliance_score': 0,
            'compliance_frameworks': {},
            'compliance_issues': [],
            'recommendations': []
        }
        
        if 'security' in self.analysis_results:
            sec_results = self.analysis_results['security']
            compliance_checks = sec_results.get('compliance_checks', {})
            
            compliance_summary['overall_compliance_score'] = compliance_checks.get('overall_compliance_score', 0)
            
            # CIS Benchmark
            cis_benchmark = compliance_checks.get('cis_benchmark', {})
            compliance_summary['compliance_frameworks']['CIS Kubernetes Benchmark'] = {
                'score': cis_benchmark.get('score', 0),
                'passed_checks': cis_benchmark.get('passed_checks', 0),
                'total_checks': cis_benchmark.get('total_checks', 0),
                'failed_checks': cis_benchmark.get('failed_checks', [])
            }
            
            # NIST Guidelines
            nist_guidelines = compliance_checks.get('nist_guidelines', {})
            compliance_summary['compliance_frameworks']['NIST Cybersecurity Framework'] = {
                'score': nist_guidelines.get('score', 0),
                'passed_checks': nist_guidelines.get('passed_checks', 0),
                'total_checks': nist_guidelines.get('total_checks', 0),
                'failed_checks': nist_guidelines.get('failed_checks', [])
            }
            
            # Pod Security Standards
            pss_compliance = compliance_checks.get('pod_security_standards', {})
            compliance_summary['compliance_frameworks']['Pod Security Standards'] = {
                'score': pss_compliance.get('score', 0),
                'passed_checks': pss_compliance.get('passed_checks', 0),
                'total_checks': pss_compliance.get('total_checks', 0),
                'failed_checks': pss_compliance.get('failed_checks', [])
            }
        
        return compliance_summary
    
    def _generate_html_report(self) -> Path:
        """Generate HTML report"""
        template_path = Path(__file__).parent.parent / 'templates' / 'report_template.html'
        
        if not template_path.exists():
            # Create a basic HTML template if it doesn't exist
            self._create_html_template(template_path)
        
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        template = Template(template_content)
        html_content = template.render(data=self.report_data)
        
        # Save HTML report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"openshift_assessment_report_{timestamp}.html"
        report_path = self.settings.output_dir / report_filename
        
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(html_content)
        
        logger.info(f"HTML report generated: {report_path}")
        return report_path
    
    def _generate_pdf_report(self) -> Path:
        """Generate PDF report"""
        # First generate HTML, then convert to PDF
        html_path = self._generate_html_report()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        pdf_filename = f"openshift_assessment_report_{timestamp}.pdf"
        pdf_path = self.settings.output_dir / pdf_filename
        
        try:
            weasyprint.HTML(filename=str(html_path)).write_pdf(str(pdf_path))
            logger.info(f"PDF report generated: {pdf_path}")
            return pdf_path
        except Exception as e:
            logger.error(f"Failed to generate PDF report: {e}")
            # Fallback to HTML
            return html_path
    
    def _generate_json_report(self) -> Path:
        """Generate JSON report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        json_filename = f"openshift_assessment_report_{timestamp}.json"
        json_path = self.settings.output_dir / json_filename
        
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.report_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON report generated: {json_path}")
        return json_path
    
    def _generate_markdown_report(self) -> Path:
        """Generate Markdown report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        md_filename = f"openshift_assessment_report_{timestamp}.md"
        md_path = self.settings.output_dir / md_filename
        
        markdown_content = self._generate_markdown_content()
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        
        logger.info(f"Markdown report generated: {md_path}")
        return md_path
    
    def _generate_markdown_content(self) -> str:
        """Generate Markdown content"""
        data = self.report_data
        metadata = data['metadata']
        summary = data['executive_summary']
        
        content = f"""# {metadata['title']}

**Company:** {metadata['company']}  
**Assessment Date:** {metadata['assessment_date']}  
**Cluster URL:** {metadata['cluster_url']}  
**Generated:** {metadata['generated_at']}  

## Executive Summary

**Overall Score:** {summary['overall_score']:.1f}/100  
**Risk Level:** {summary['risk_level']}  
**High Priority Issues:** {summary['high_priority_recommendations']}  
**Medium Priority Issues:** {summary['medium_priority_recommendations']}  
**Low Priority Issues:** {summary['low_priority_recommendations']}  

### Key Findings

"""
        
        for finding in summary['key_findings']:
            content += f"- {finding}\n"
        
        content += "\n## Risk Assessment\n\n"
        risk_assessment = data['risk_assessment']
        content += f"**Overall Risk Level:** {risk_assessment['overall_risk_level']}\n\n"
        
        for category, details in risk_assessment['risk_categories'].items():
            content += f"- **{category.title()}:** {details['level']} ({details['issues']} issues)\n"
        
        content += "\n## Recommendations\n\n"
        recommendations = data['recommendations']
        
        for i, rec in enumerate(recommendations[:10], 1):  # Show top 10
            content += f"### {i}. {rec['title']}\n\n"
            content += f"**Category:** {rec['category']}  \n"
            content += f"**Priority:** {rec['priority']}  \n"
            content += f"**Impact:** {rec['impact']}  \n\n"
            content += f"{rec['description']}\n\n"
        
        content += "\n## Detailed Analysis\n\n"
        
        # Architecture Analysis
        if 'architecture' in data['analysis_results']:
            content += "### Architecture Analysis\n\n"
            arch_results = data['analysis_results']['architecture']
            cluster_overview = arch_results.get('cluster_overview', {})
            
            content += f"- **Total Nodes:** {cluster_overview.get('total_nodes', 0)}\n"
            content += f"- **Master Nodes:** {cluster_overview.get('master_nodes', 0)}\n"
            content += f"- **Worker Nodes:** {cluster_overview.get('worker_nodes', 0)}\n"
            content += f"- **Total Namespaces:** {cluster_overview.get('total_namespaces', 0)}\n"
            content += f"- **Total Pods:** {cluster_overview.get('total_pods', 0)}\n\n"
        
        # Security Analysis
        if 'security' in data['analysis_results']:
            content += "### Security Analysis\n\n"
            sec_results = data['analysis_results']['security']
            compliance = sec_results.get('compliance_checks', {})
            
            content += f"- **Overall Compliance Score:** {compliance.get('overall_compliance_score', 0):.1f}%\n"
            
            vuln_analysis = sec_results.get('vulnerability_assessment', {})
            content += f"- **High Risk Issues:** {len(vuln_analysis.get('high_risk_issues', []))}\n"
            content += f"- **Medium Risk Issues:** {len(vuln_analysis.get('medium_risk_issues', []))}\n"
            content += f"- **Total Vulnerabilities:** {vuln_analysis.get('total_vulnerabilities', 0)}\n\n"
        
        # Best Practices Analysis
        if 'best_practices' in data['analysis_results']:
            content += "### Best Practices Analysis\n\n"
            bp_results = data['analysis_results']['best_practices']
            
            for key, value in bp_results.items():
                if isinstance(value, dict) and 'score' in value:
                    content += f"- **{key.replace('_', ' ').title()} Score:** {value['score']:.1f}%\n"
            content += "\n"
        
        content += "\n## Compliance Summary\n\n"
        compliance_summary = data['compliance_summary']
        content += f"**Overall Compliance Score:** {compliance_summary['overall_compliance_score']:.1f}%\n\n"
        
        for framework, details in compliance_summary['compliance_frameworks'].items():
            content += f"### {framework}\n\n"
            content += f"- **Score:** {details['score']:.1f}%\n"
            content += f"- **Passed Checks:** {details['passed_checks']}/{details['total_checks']}\n"
            if details['failed_checks']:
                content += f"- **Failed Checks:** {', '.join(details['failed_checks'])}\n"
            content += "\n"
        
        content += "\n---\n"
        content += f"*Report generated by OpenShift Assessment Tool v{metadata['version']}*\n"
        
        return content
    
    def _create_html_template(self, template_path: Path):
        """Create a basic HTML template"""
        template_path.parent.mkdir(exist_ok=True)
        
        html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ data.metadata.title }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #2c3e50;
            border-bottom: 3px solid #3498db;
            padding-bottom: 10px;
        }
        h2 {
            color: #34495e;
            margin-top: 30px;
        }
        h3 {
            color: #7f8c8d;
        }
        .summary-box {
            background: #ecf0f1;
            padding: 20px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .score {
            font-size: 2em;
            font-weight: bold;
            color: #27ae60;
        }
        .risk-high { color: #e74c3c; }
        .risk-medium { color: #f39c12; }
        .risk-low { color: #27ae60; }
        .recommendation {
            background: #f8f9fa;
            border-left: 4px solid #3498db;
            padding: 15px;
            margin: 10px 0;
        }
        .priority-high { border-left-color: #e74c3c; }
        .priority-medium { border-left-color: #f39c12; }
        .priority-low { border-left-color: #27ae60; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            border: 1px solid #ddd;
            padding: 12px;
            text-align: left;
        }
        th {
            background-color: #3498db;
            color: white;
        }
        .metadata {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 5px;
            margin-bottom: 20px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ data.metadata.title }}</h1>
        
        <div class="metadata">
            <p><strong>Company:</strong> {{ data.metadata.company }}</p>
            <p><strong>Assessment Date:</strong> {{ data.metadata.assessment_date }}</p>
            <p><strong>Cluster URL:</strong> {{ data.metadata.cluster_url }}</p>
            <p><strong>Generated:</strong> {{ data.metadata.generated_at }}</p>
        </div>
        
        <h2>Executive Summary</h2>
        <div class="summary-box">
            <p><strong>Overall Score:</strong> <span class="score">{{ "%.1f"|format(data.executive_summary.overall_score) }}/100</span></p>
            <p><strong>Risk Level:</strong> <span class="risk-{{ data.executive_summary.risk_level.lower() }}">{{ data.executive_summary.risk_level }}</span></p>
            <p><strong>High Priority Issues:</strong> {{ data.executive_summary.high_priority_recommendations }}</p>
            <p><strong>Medium Priority Issues:</strong> {{ data.executive_summary.medium_priority_recommendations }}</p>
            <p><strong>Low Priority Issues:</strong> {{ data.executive_summary.low_priority_recommendations }}</p>
        </div>
        
        <h3>Key Findings</h3>
        <ul>
        {% for finding in data.executive_summary.key_findings %}
            <li>{{ finding }}</li>
        {% endfor %}
        </ul>
        
        <h2>Risk Assessment</h2>
        <p><strong>Overall Risk Level:</strong> <span class="risk-{{ data.risk_assessment.overall_risk_level.lower() }}">{{ data.risk_assessment.overall_risk_level }}</span></p>
        
        <table>
            <tr>
                <th>Category</th>
                <th>Risk Level</th>
                <th>Issues</th>
            </tr>
            {% for category, details in data.risk_assessment.risk_categories.items() %}
            <tr>
                <td>{{ category.title() }}</td>
                <td><span class="risk-{{ details.level.lower() }}">{{ details.level }}</span></td>
                <td>{{ details.issues }}</td>
            </tr>
            {% endfor %}
        </table>
        
        <h2>Top Recommendations</h2>
        {% for rec in data.recommendations[:10] %}
        <div class="recommendation priority-{{ rec.priority.lower() }}">
            <h3>{{ rec.title }}</h3>
            <p><strong>Category:</strong> {{ rec.category }} | <strong>Priority:</strong> {{ rec.priority }} | <strong>Impact:</strong> {{ rec.impact }}</p>
            <p>{{ rec.description }}</p>
        </div>
        {% endfor %}
        
        <h2>Compliance Summary</h2>
        <p><strong>Overall Compliance Score:</strong> {{ "%.1f"|format(data.compliance_summary.overall_compliance_score) }}%</p>
        
        {% for framework, details in data.compliance_summary.compliance_frameworks.items() %}
        <h3>{{ framework }}</h3>
        <p><strong>Score:</strong> {{ "%.1f"|format(details.score) }}%</p>
        <p><strong>Passed Checks:</strong> {{ details.passed_checks }}/{{ details.total_checks }}</p>
        {% if details.failed_checks %}
        <p><strong>Failed Checks:</strong> {{ details.failed_checks|join(', ') }}</p>
        {% endif %}
        {% endfor %}
        
        <hr>
        <p><em>Report generated by OpenShift Assessment Tool v{{ data.metadata.version }}</em></p>
    </div>
</body>
</html>"""
        
        with open(template_path, 'w', encoding='utf-8') as f:
            f.write(html_template)
