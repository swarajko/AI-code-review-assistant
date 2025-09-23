import ast
import re
import math
from typing import List, Dict, Any, Optional
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification, pipeline
import torch
import warnings
warnings.filterwarnings("ignore")

class CodeReviewer:
    """
    AI-powered code review assistant that analyzes code for bugs, security issues,
    quality metrics, and best practices using advanced NLP models.
    """
    
    def __init__(self):
        self.bug_detector = None
        self.security_detector = None
        self._load_models()
    
    def _load_models(self):
        """Load pre-trained models for code analysis"""
        try:
            # Load CodeBERT for bug detection
            model_name = "microsoft/codebert-base"
            self.bug_detector = pipeline(
                "text-classification",
                model=model_name,
                tokenizer=model_name,
                device=0 if torch.cuda.is_available() else -1
            )
        except Exception as e:
            print(f"Warning: Could not load CodeBERT model: {e}")
            self.bug_detector = None
    
    def analyze_code(self, code: str, filename: str = "code.py", 
                    analysis_types: List[str] = None, language: str = "Auto-detect") -> Dict[str, Any]:
        """
        Perform comprehensive code analysis
        
        Args:
            code: Source code to analyze
            filename: Name of the file
            analysis_types: List of analysis types to perform
            language: Programming language
            
        Returns:
            Dictionary containing analysis results
        """
        if analysis_types is None:
            analysis_types = ["Bug Detection", "Security Scan", "Code Quality"]
        
        results = {
            'filename': filename,
            'language': self._detect_language(code, filename),
            'issues': [],
            'metrics': {},
            'quality_score': 0,
            'complexity_score': 0,
            'recommendations': []
        }
        
        # Perform different types of analysis
        if "Bug Detection" in analysis_types:
            results['issues'].extend(self._detect_bugs(code))
        
        if "Security Scan" in analysis_types:
            results['issues'].extend(self._security_scan(code))
        
        if "Code Quality" in analysis_types:
            results['issues'].extend(self._quality_analysis(code))
        
        if "Style Check" in analysis_types:
            results['issues'].extend(self._style_check(code))
        
        if "Complexity Analysis" in analysis_types:
            results['metrics'].update(self._complexity_analysis(code))
        
        # Calculate overall scores
        results['quality_score'] = self._calculate_quality_score(results['issues'], results['metrics'])
        results['complexity_score'] = self._calculate_complexity_score(results['metrics'])
        
        # Generate recommendations
        results['recommendations'] = self._generate_recommendations(results['issues'], results['metrics'])
        
        return results
    
    def _detect_language(self, code: str, filename: str) -> str:
        """Detect programming language from code and filename"""
        if filename.endswith('.py'):
            return 'Python'
        elif filename.endswith(('.js', '.jsx')):
            return 'JavaScript'
        elif filename.endswith('.java'):
            return 'Java'
        elif filename.endswith(('.cpp', '.c', '.h')):
            return 'C++'
        elif filename.endswith('.cs'):
            return 'C#'
        elif filename.endswith(('.ts', '.tsx')):
            return 'TypeScript'
        else:
            # Try to detect from code patterns
            if 'def ' in code and 'import ' in code:
                return 'Python'
            elif 'function ' in code or 'const ' in code:
                return 'JavaScript'
            elif 'public class' in code:
                return 'Java'
            else:
                return 'Unknown'
    
    def _detect_bugs(self, code: str) -> List[Dict[str, Any]]:
        """Detect potential bugs in the code"""
        issues = []
        
        # Common bug patterns
        bug_patterns = [
            {
                'pattern': r'==\s*None',
                'title': 'Use of == with None',
                'description': 'Use "is None" instead of "== None" for better performance and clarity',
                'severity': 'Medium',
                'category': 'Bug'
            },
            {
                'pattern': r'except\s*:',
                'title': 'Bare except clause',
                'description': 'Bare except clauses catch all exceptions, including system exits',
                'severity': 'High',
                'category': 'Bug'
            },
            {
                'pattern': r'def\s+\w+\([^)]*\):\s*pass',
                'title': 'Empty function definition',
                'description': 'Function is defined but has no implementation',
                'severity': 'Low',
                'category': 'Bug'
            },
            {
                'pattern': r'while\s+True\s*:',
                'title': 'Infinite loop without break',
                'description': 'Potential infinite loop - ensure there is a break condition',
                'severity': 'High',
                'category': 'Bug'
            },
            {
                'pattern': r'if\s+[^:]+:\s*pass',
                'title': 'Empty if statement',
                'description': 'Empty if statement may indicate incomplete logic',
                'severity': 'Low',
                'category': 'Bug'
            }
        ]
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            for pattern_info in bug_patterns:
                if re.search(pattern_info['pattern'], line):
                    issues.append({
                        'title': pattern_info['title'],
                        'description': pattern_info['description'],
                        'severity': pattern_info['severity'],
                        'category': pattern_info['category'],
                        'line': i,
                        'code': line.strip()
                    })
        
        # AI-powered bug detection using CodeBERT
        if self.bug_detector and len(code) > 10:
            try:
                # Split code into chunks for analysis
                chunks = self._split_code_into_chunks(code, max_length=512)
                for i, chunk in enumerate(chunks):
                    if len(chunk.strip()) > 20:  # Only analyze substantial chunks
                        prediction = self.bug_detector(chunk)
                        if prediction[0]['label'] == 'LABEL_1' and prediction[0]['score'] > 0.7:
                            issues.append({
                                'title': 'Potential Bug Detected by AI',
                                'description': f'AI model detected potential bug with confidence {prediction[0]["score"]:.2f}',
                                'severity': 'Medium',
                                'category': 'Bug',
                                'line': i * 10,  # Approximate line
                                'code': chunk[:100] + '...' if len(chunk) > 100 else chunk
                            })
            except Exception as e:
                print(f"AI bug detection failed: {e}")
        
        return issues
    
    def _security_scan(self, code: str) -> List[Dict[str, Any]]:
        """Scan for security vulnerabilities"""
        issues = []
        
        security_patterns = [
            {
                'pattern': r'eval\s*\(',
                'title': 'Use of eval() function',
                'description': 'eval() can execute arbitrary code and is a security risk',
                'severity': 'Critical',
                'category': 'Security'
            },
            {
                'pattern': r'exec\s*\(',
                'title': 'Use of exec() function',
                'description': 'exec() can execute arbitrary code and is a security risk',
                'severity': 'Critical',
                'category': 'Security'
            },
            {
                'pattern': r'os\.system\s*\(',
                'title': 'Use of os.system()',
                'description': 'os.system() can execute shell commands and is vulnerable to injection',
                'severity': 'High',
                'category': 'Security'
            },
            {
                'pattern': r'subprocess\.call\s*\(',
                'title': 'Use of subprocess.call()',
                'description': 'subprocess.call() with shell=True is vulnerable to injection',
                'severity': 'High',
                'category': 'Security'
            },
            {
                'pattern': r'pickle\.loads?\s*\(',
                'title': 'Use of pickle.loads()',
                'description': 'pickle can execute arbitrary code during deserialization',
                'severity': 'High',
                'category': 'Security'
            },
            {
                'pattern': r'password\s*=\s*["\'][^"\']*["\']',
                'title': 'Hardcoded password',
                'description': 'Password should not be hardcoded in source code',
                'severity': 'Critical',
                'category': 'Security'
            },
            {
                'pattern': r'api_key\s*=\s*["\'][^"\']*["\']',
                'title': 'Hardcoded API key',
                'description': 'API keys should not be hardcoded in source code',
                'severity': 'Critical',
                'category': 'Security'
            }
        ]
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            for pattern_info in security_patterns:
                if re.search(pattern_info['pattern'], line, re.IGNORECASE):
                    issues.append({
                        'title': pattern_info['title'],
                        'description': pattern_info['description'],
                        'severity': pattern_info['severity'],
                        'category': pattern_info['category'],
                        'line': i,
                        'code': line.strip()
                    })
        
        return issues
    
    def _quality_analysis(self, code: str) -> List[Dict[str, Any]]:
        """Analyze code quality and best practices"""
        issues = []
        
        # Calculate basic metrics
        lines = code.split('\n')
        total_lines = len(lines)
        comment_lines = len([line for line in lines if line.strip().startswith('#')])
        empty_lines = len([line for line in lines if not line.strip()])
        code_lines = total_lines - comment_lines - empty_lines
        
        # Check for common quality issues
        if comment_lines / max(code_lines, 1) < 0.1:
            issues.append({
                'title': 'Low comment density',
                'description': f'Only {comment_lines} comments for {code_lines} lines of code. Consider adding more documentation.',
                'severity': 'Low',
                'category': 'Quality'
            })
        
        # Check for long functions
        if 'def ' in code:
            functions = re.findall(r'def\s+(\w+)\s*\([^)]*\):', code)
            for func in functions:
                # Simple heuristic for function length
                func_pattern = rf'def\s+{func}\s*\([^)]*\):.*?(?=def|\Z)'
                func_match = re.search(func_pattern, code, re.DOTALL)
                if func_match:
                    func_lines = len(func_match.group(0).split('\n'))
                    if func_lines > 50:
                        issues.append({
                            'title': f'Long function: {func}',
                            'description': f'Function {func} is {func_lines} lines long. Consider breaking it into smaller functions.',
                            'severity': 'Medium',
                            'category': 'Quality'
                        })
        
        # Check for magic numbers
        magic_numbers = re.findall(r'\b\d{3,}\b', code)
        if magic_numbers:
            issues.append({
                'title': 'Magic numbers detected',
                'description': f'Found magic numbers: {", ".join(set(magic_numbers))}. Consider using named constants.',
                'severity': 'Low',
                'category': 'Quality'
            })
        
        return issues
    
    def _style_check(self, code: str) -> List[Dict[str, Any]]:
        """Check coding style and conventions"""
        issues = []
        
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check line length
            if len(line) > 100:
                issues.append({
                    'title': 'Line too long',
                    'description': f'Line {i} is {len(line)} characters long. Consider breaking it into multiple lines.',
                    'severity': 'Low',
                    'category': 'Style'
                })
            
            # Check for trailing whitespace
            if line.endswith(' ') or line.endswith('\t'):
                issues.append({
                    'title': 'Trailing whitespace',
                    'description': f'Line {i} has trailing whitespace.',
                    'severity': 'Low',
                    'category': 'Style'
                })
            
            # Check for mixed tabs and spaces
            if '\t' in line and '    ' in line:
                issues.append({
                    'title': 'Mixed tabs and spaces',
                    'description': f'Line {i} mixes tabs and spaces for indentation.',
                    'severity': 'Medium',
                    'category': 'Style'
                })
        
        return issues
    
    def _complexity_analysis(self, code: str) -> Dict[str, Any]:
        """Calculate code complexity metrics"""
        metrics = {}
        
        lines = code.split('\n')
        
        # Basic metrics
        metrics['lines_of_code'] = len([line for line in lines if line.strip() and not line.strip().startswith('#')])
        metrics['total_lines'] = len(lines)
        metrics['comment_lines'] = len([line for line in lines if line.strip().startswith('#')])
        metrics['blank_lines'] = len([line for line in lines if not line.strip()])
        
        # Function and class counts
        metrics['functions'] = len(re.findall(r'def\s+\w+', code))
        metrics['classes'] = len(re.findall(r'class\s+\w+', code))
        
        # Cyclomatic complexity (simplified)
        complexity_keywords = ['if', 'elif', 'else', 'for', 'while', 'try', 'except', 'and', 'or']
        complexity = 1  # Base complexity
        for keyword in complexity_keywords:
            complexity += len(re.findall(rf'\b{keyword}\b', code))
        metrics['cyclomatic_complexity'] = complexity
        
        # Maintainability index (simplified)
        halstead_volume = self._calculate_halstead_volume(code)
        maintainability_index = max(0, 171 - 5.2 * math.log(halstead_volume) - 0.23 * complexity - 16.2 * math.log(max(metrics['lines_of_code'], 1)))
        metrics['maintainability_index'] = maintainability_index
        metrics['halstead_volume'] = halstead_volume
        
        return metrics
    
    def _calculate_halstead_volume(self, code: str) -> float:
        """Calculate Halstead volume (simplified)"""
        # Extract operators and operands
        operators = re.findall(r'[+\-*/=<>!&|^~]+', code)
        operands = re.findall(r'\b[a-zA-Z_][a-zA-Z0-9_]*\b', code)
        
        unique_operators = len(set(operators))
        unique_operands = len(set(operands))
        total_operators = len(operators)
        total_operands = len(operands)
        
        if unique_operators == 0 or unique_operands == 0:
            return 0
        
        volume = (total_operators + total_operands) * math.log2(unique_operators + unique_operands)
        return volume
    
    def _calculate_quality_score(self, issues: List[Dict], metrics: Dict) -> float:
        """Calculate overall code quality score (0-10)"""
        base_score = 10.0
        
        # Deduct points for issues
        for issue in issues:
            severity_penalty = {
                'Critical': 2.0,
                'High': 1.5,
                'Medium': 1.0,
                'Low': 0.5
            }
            base_score -= severity_penalty.get(issue.get('severity', 'Low'), 0.5)
        
        # Bonus for good metrics
        if metrics.get('comment_lines', 0) / max(metrics.get('lines_of_code', 1), 1) > 0.2:
            base_score += 0.5
        
        if metrics.get('cyclomatic_complexity', 0) < 10:
            base_score += 0.5
        
        return max(0, min(10, base_score))
    
    def _calculate_complexity_score(self, metrics: Dict) -> float:
        """Calculate complexity score (0-10, lower is better)"""
        complexity = metrics.get('cyclomatic_complexity', 0)
        lines = metrics.get('lines_of_code', 1)
        
        # Normalize complexity score
        if complexity <= 5:
            return 2.0
        elif complexity <= 10:
            return 5.0
        elif complexity <= 20:
            return 7.0
        else:
            return 10.0
    
    def _generate_recommendations(self, issues: List[Dict], metrics: Dict) -> List[str]:
        """Generate actionable recommendations based on analysis"""
        recommendations = []
        
        # Issue-based recommendations
        critical_issues = [i for i in issues if i.get('severity') == 'Critical']
        if critical_issues:
            recommendations.append("Address critical security issues immediately")
        
        high_issues = [i for i in issues if i.get('severity') == 'High']
        if high_issues:
            recommendations.append("Review and fix high-severity issues")
        
        # Metrics-based recommendations
        if metrics.get('cyclomatic_complexity', 0) > 15:
            recommendations.append("Consider refactoring complex functions to reduce cyclomatic complexity")
        
        if metrics.get('comment_lines', 0) / max(metrics.get('lines_of_code', 1), 1) < 0.1:
            recommendations.append("Add more comments to improve code documentation")
        
        if metrics.get('functions', 0) == 0 and metrics.get('lines_of_code', 0) > 50:
            recommendations.append("Consider breaking code into smaller functions")
        
        return recommendations
    
    def _split_code_into_chunks(self, code: str, max_length: int = 512) -> List[str]:
        """Split code into chunks for AI analysis"""
        lines = code.split('\n')
        chunks = []
        current_chunk = []
        current_length = 0
        
        for line in lines:
            if current_length + len(line) > max_length and current_chunk:
                chunks.append('\n'.join(current_chunk))
                current_chunk = [line]
                current_length = len(line)
            else:
                current_chunk.append(line)
                current_length += len(line) + 1
        
        if current_chunk:
            chunks.append('\n'.join(current_chunk))
        
        return chunks
