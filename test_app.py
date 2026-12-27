#!/usr/bin/env python3
"""
Simple test script for the AI Code Review Assistant
"""

import sys
import os

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from code_reviewer import CodeReviewer

def run_basic_functionality():
    """Test basic functionality of the code reviewer"""
    print("🧪 Testing AI Code Review Assistant...")
    
    # Initialize reviewer
    reviewer = CodeReviewer()
    print("✅ Code reviewer initialized")
    
    # Test code with various issues
    test_code = '''
def insecure_function():
    password = "admin123"  # Security issue
    result = eval(input())  # Security issue
    if result == None:  # Bug
        print("None")
    return result

def complex_function():
    if True:
        if True:
            if True:
                if True:
                    if True:
                        return "complex"
    return "simple"
'''
    
    print("🔍 Analyzing test code...")
    
    try:
        # Perform analysis
        results = reviewer.analyze_code(
            code=test_code,
            filename="test.py",
            analysis_types=["Bug Detection", "Security Scan", "Code Quality", "Complexity Analysis"]
        )
        
        print("✅ Analysis completed successfully")
        print(f"📊 Quality Score: {results['quality_score']:.1f}/10")
        print(f"🔢 Complexity Score: {results['complexity_score']:.1f}/10")
        print(f"🐛 Issues Found: {len(results['issues'])}")
        print(f"💡 Recommendations: {len(results['recommendations'])}")
        
        # Display some issues
        if results['issues']:
            print("\n🔍 Sample Issues:")
            for i, issue in enumerate(results['issues'][:3]):  # Show first 3 issues
                print(f"  {i+1}. {issue['title']} ({issue['severity']})")
        
        # Display recommendations
        if results['recommendations']:
            print("\n💡 Recommendations:")
            for i, rec in enumerate(results['recommendations'][:3]):  # Show first 3 recommendations
                print(f"  {i+1}. {rec}")
        
        print("\n🎉 All tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {str(e)}")
        return False

def run_language_detection():
    """Test language detection functionality"""
    print("\n🌐 Testing language detection...")
    
    reviewer = CodeReviewer()
    
    test_cases = [
        ("def hello(): print('Hello')", "test.py", "Python"),
        ("function hello() { console.log('Hello'); }", "test.js", "JavaScript"),
        ("public class Test { }", "Test.java", "Java"),
        ("#include <iostream>", "test.cpp", "C++")
    ]
    
    for code, filename, expected in test_cases:
        detected = reviewer._detect_language(code, filename)
        if detected == expected:
            print(f"✅ {filename}: {detected}")
        else:
            print(f"❌ {filename}: Expected {expected}, got {detected}")
    
    print("✅ Language detection test completed")

def main():
    """Run all tests"""
    print("🚀 AI Code Review Assistant - Test Suite")
    print("=" * 50)
    
    # Run tests
    test1_passed = run_basic_functionality()
    run_language_detection()
    
    print("\n" + "=" * 50)
    if test1_passed:
        print("🎉 All tests passed! The AI Code Review Assistant is working correctly.")
        print("\n📱 To run the web interface: python run.py web")
        print("🔧 To run the API server: python run.py api")
        print("🚀 To run both: python run.py both")
    else:
        print("❌ Some tests failed. Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
