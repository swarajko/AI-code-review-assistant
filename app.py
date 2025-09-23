import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from code_reviewer import CodeReviewer
import tempfile
import os
from datetime import datetime
import json

# Page configuration
st.set_page_config(
    page_title="AI Code Review Assistant",
    page_icon="🔍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .issue-card {
        background-color: #fff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff6b6b;
        margin: 0.5rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .success-card {
        border-left-color: #51cf66;
    }
    .warning-card {
        border-left-color: #ffd43b;
    }
    .error-card {
        border-left-color: #ff6b6b;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">🔍 AI Code Review Assistant</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.2rem; color: #666;">
            Intelligent code analysis powered by AI • Bug detection • Security scanning • Quality metrics
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize session state
    if 'reviewer' not in st.session_state:
        st.session_state.reviewer = CodeReviewer()
    
    # Sidebar
    with st.sidebar:
        st.header("📋 Analysis Options")
        
        # Analysis type selection
        analysis_types = st.multiselect(
            "Select Analysis Types:",
            ["Bug Detection", "Security Scan", "Code Quality", "Style Check", "Complexity Analysis"],
            default=["Bug Detection", "Security Scan", "Code Quality"]
        )
        
        # Language selection
        language = st.selectbox(
            "Programming Language:",
            ["Auto-detect", "Python", "JavaScript", "Java", "C++", "C#"]
        )
        
        # Severity filter
        min_severity = st.selectbox(
            "Minimum Issue Severity:",
            ["All", "Low", "Medium", "High", "Critical"]
        )
        
        st.markdown("---")
        st.markdown("### 📊 About")
        st.markdown("""
        This AI-powered code review assistant uses advanced NLP models to:
        - Detect potential bugs and vulnerabilities
        - Analyze code quality and maintainability
        - Check coding standards and best practices
        - Calculate complexity metrics
        """)
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📝 Code Input")
        
        # Code input methods
        input_method = st.radio(
            "Choose input method:",
            ["Upload File", "Paste Code", "GitHub URL"]
        )
        
        code_content = ""
        filename = ""
        
        if input_method == "Upload File":
            uploaded_file = st.file_uploader(
                "Upload a code file",
                type=['py', 'js', 'java', 'cpp', 'c', 'cs', 'ts', 'jsx', 'tsx'],
                help="Supported formats: Python, JavaScript, Java, C++, C#, TypeScript"
            )
            if uploaded_file:
                code_content = uploaded_file.read().decode('utf-8')
                filename = uploaded_file.name
        
        elif input_method == "Paste Code":
            code_content = st.text_area(
                "Paste your code here:",
                height=300,
                placeholder="// Paste your code here..."
            )
            filename = st.text_input("Filename (optional):", placeholder="example.py")
        
        elif input_method == "GitHub URL":
            github_url = st.text_input("GitHub URL:", placeholder="https://github.com/user/repo/blob/main/file.py")
            if github_url:
                st.info("GitHub integration coming soon! For now, please use file upload or paste code.")
    
    with col2:
        st.header("🚀 Quick Actions")
        
        if st.button("🔍 Analyze Code", type="primary", use_container_width=True):
            if code_content.strip():
                with st.spinner("Analyzing code..."):
                    try:
                        # Perform analysis
                        results = st.session_state.reviewer.analyze_code(
                            code_content, 
                            filename or "code.py",
                            analysis_types=analysis_types,
                            language=language
                        )
                        
                        # Store results in session state
                        st.session_state.analysis_results = results
                        st.session_state.analysis_timestamp = datetime.now()
                        
                        st.success("Analysis completed!")
                        
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
            else:
                st.warning("Please provide code to analyze.")
        
        st.markdown("---")
        
        # Sample code button
        if st.button("📋 Load Sample Code", use_container_width=True):
            sample_code = '''def calculate_fibonacci(n):
    if n <= 0:
        return None
    elif n == 1:
        return 0
    elif n == 2:
        return 1
    else:
        return calculate_fibonacci(n-1) + calculate_fibonacci(n-2)

def process_user_data(data):
    # Potential security issue: no input validation
    result = eval(data)
    return result

class UserManager:
    def __init__(self):
        self.users = []
    
    def add_user(self, name, email):
        # Missing validation
        self.users.append({"name": name, "email": email})
    
    def get_user_by_email(self, email):
        # Inefficient search
        for user in self.users:
            if user["email"] == email:
                return user
        return None'''
            
            st.session_state.sample_code = sample_code
            st.rerun()
        
        if 'sample_code' in st.session_state:
            code_content = st.session_state.sample_code
            filename = "sample.py"
    
    # Display results
    if 'analysis_results' in st.session_state:
        results = st.session_state.analysis_results
        
        st.markdown("---")
        st.header("📊 Analysis Results")
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Issues", len(results.get('issues', [])))
        
        with col2:
            critical_issues = len([i for i in results.get('issues', []) if i.get('severity') == 'Critical'])
            st.metric("Critical Issues", critical_issues)
        
        with col3:
            st.metric("Code Quality Score", f"{results.get('quality_score', 0):.1f}/10")
        
        with col4:
            st.metric("Complexity Score", f"{results.get('complexity_score', 0):.1f}/10")
        
        # Detailed results
        tab1, tab2, tab3, tab4 = st.tabs(["🐛 Issues", "📈 Metrics", "🔒 Security", "📋 Summary"])
        
        with tab1:
            issues = results.get('issues', [])
            if issues:
                for issue in issues:
                    severity_color = {
                        'Critical': 'error',
                        'High': 'error', 
                        'Medium': 'warning',
                        'Low': 'success'
                    }.get(issue.get('severity', 'Low'), 'success')
                    
                    st.markdown(f"""
                    <div class="issue-card {severity_color}-card">
                        <h4>🔍 {issue.get('title', 'Issue')}</h4>
                        <p><strong>Severity:</strong> {issue.get('severity', 'Unknown')}</p>
                        <p><strong>Category:</strong> {issue.get('category', 'Unknown')}</p>
                        <p><strong>Description:</strong> {issue.get('description', 'No description')}</p>
                        <p><strong>Line:</strong> {issue.get('line', 'N/A')}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("🎉 No issues found! Your code looks good.")
        
        with tab2:
            metrics = results.get('metrics', {})
            
            # Code quality metrics
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("📊 Code Quality Metrics")
                quality_data = {
                    'Metric': ['Lines of Code', 'Functions', 'Classes', 'Comments'],
                    'Value': [
                        metrics.get('lines_of_code', 0),
                        metrics.get('functions', 0),
                        metrics.get('classes', 0),
                        metrics.get('comments', 0)
                    ]
                }
                df_quality = pd.DataFrame(quality_data)
                st.dataframe(df_quality, use_container_width=True)
            
            with col2:
                st.subheader("📈 Complexity Metrics")
                complexity_data = {
                    'Metric': ['Cyclomatic Complexity', 'Maintainability Index', 'Halstead Volume'],
                    'Value': [
                        f"{metrics.get('cyclomatic_complexity', 0):.2f}",
                        f"{metrics.get('maintainability_index', 0):.2f}",
                        f"{metrics.get('halstead_volume', 0):.2f}"
                    ]
                }
                df_complexity = pd.DataFrame(complexity_data)
                st.dataframe(df_complexity, use_container_width=True)
            
            # Visualization
            if metrics:
                fig = go.Figure(data=[
                    go.Bar(name='Code Metrics', x=list(metrics.keys())[:5], y=list(metrics.values())[:5])
                ])
                fig.update_layout(title="Code Metrics Overview", xaxis_title="Metrics", yaxis_title="Values")
                st.plotly_chart(fig, use_container_width=True)
        
        with tab3:
            security_issues = [i for i in results.get('issues', []) if i.get('category') == 'Security']
            if security_issues:
                st.subheader("🔒 Security Issues Found")
                for issue in security_issues:
                    st.error(f"**{issue.get('title')}**: {issue.get('description')}")
            else:
                st.success("🔒 No security issues detected!")
        
        with tab4:
            st.subheader("📋 Analysis Summary")
            
            # Generate summary
            total_issues = len(results.get('issues', []))
            quality_score = results.get('quality_score', 0)
            
            if quality_score >= 8:
                st.success("🌟 Excellent code quality! Your code follows best practices.")
            elif quality_score >= 6:
                st.warning("⚠️ Good code quality with room for improvement.")
            else:
                st.error("🚨 Code quality needs attention. Consider addressing the issues above.")
            
            # Recommendations
            st.subheader("💡 Recommendations")
            recommendations = results.get('recommendations', [])
            if recommendations:
                for rec in recommendations:
                    st.info(f"• {rec}")
            else:
                st.info("• Continue following current coding practices")
                st.info("• Consider adding more comments for complex functions")
                st.info("• Regular code reviews help maintain quality")

if __name__ == "__main__":
    main()
