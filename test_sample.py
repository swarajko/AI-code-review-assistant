#!/usr/bin/env python3
"""
Sample test file with various code issues for demonstrating the AI Code Review Assistant.
This file contains intentional bugs, security issues, and quality problems for testing purposes.
"""

import os
import sys
import pickle
import subprocess

# Security Issues
def insecure_function():
    """This function contains several security vulnerabilities"""
    # Hardcoded password - Critical security issue
    password = "admin123"
    
    # Use of eval - Critical security issue
    user_input = input("Enter expression: ")
    result = eval(user_input)
    
    # Use of exec - Critical security issue
    code = input("Enter code: ")
    exec(code)
    
    # Unsafe pickle usage - High security issue
    data = pickle.loads(user_input)
    
    # Command injection - High security issue
    filename = input("Enter filename: ")
    os.system(f"cat {filename}")
    
    return result

# Bug Issues
def buggy_function():
    """This function contains various bugs"""
    # Use of == with None - Medium bug
    if result == None:
        print("Result is None")
    
    # Bare except clause - High bug
    try:
        risky_operation()
    except:
        pass
    
    # Infinite loop without break - High bug
    while True:
        print("This will run forever")
    
    # Empty function - Low bug
    def empty_function():
        pass
    
    return None

# Quality Issues
def poor_quality_function():
    """This function has poor code quality"""
    # Very long line that exceeds the recommended line length limit and should be broken into multiple lines for better readability
    result = some_very_long_function_call_with_many_parameters(param1, param2, param3, param4, param5, param6, param7, param8)
    
    # Magic numbers - Low quality issue
    if result > 1000:
        return "High"
    elif result > 500:
        return "Medium"
    else:
        return "Low"
    
    # Mixed tabs and spaces - Medium style issue
    if True:
    	print("Mixed indentation")
    
    # Trailing whitespace - Low style issue
    variable = "value"    
    
    return result

# Complexity Issues
def complex_function():
    """This function has high complexity"""
    # High cyclomatic complexity due to many conditions
    if condition1:
        if condition2:
            if condition3:
                if condition4:
                    if condition5:
                        if condition6:
                            if condition7:
                                if condition8:
                                    if condition9:
                                        if condition10:
                                            return "Very complex"
                                        else:
                                            return "Still complex"
                                    else:
                                        return "Complex"
                                else:
                                    return "Moderately complex"
                            else:
                                return "Somewhat complex"
                        else:
                            return "A bit complex"
                    else:
                        return "Not too complex"
                else:
                    return "Simple"
            else:
                return "Very simple"
        else:
            return "Trivial"
    else:
        return "None"

# Style Issues
class PoorStyleClass:
    """Class with poor naming and style"""
    
    def __init__(self):
        self.x = 0  # Poor variable naming
        self.y = 0  # Poor variable naming
        self.z = 0  # Poor variable naming
    
    def method_with_very_long_name_that_should_be_shorter(self):
        """Method with poor naming convention"""
        return self.x + self.y + self.z
    
    def another_method_with_poor_naming(self):
        """Another method with poor naming"""
        # Inconsistent spacing
        result=self.x*self.y+self.z
        return result

# Main execution
if __name__ == "__main__":
    # This will trigger various issues when analyzed
    insecure_function()
    buggy_function()
    poor_quality_function()
    complex_function()
    
    obj = PoorStyleClass()
    obj.method_with_very_long_name_that_should_be_shorter()
    obj.another_method_with_poor_naming()
