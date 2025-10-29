#!/bin/bash

# Quick Start Script for Regression Testing Exercise
# This script sets up the environment and generates the coverage report

echo "=========================================="
echo "Task Manager - Regression Testing Exercise"
echo "=========================================="
echo ""

# Check if in correct directory
if [ ! -f "task_manager.py" ]; then
    echo "Error: task_manager.py not found. Please run this script from the project directory."
    exit 1
fi

echo "Step 1: Installing dependencies..."
pip install -r requirements.txt --break-system-packages -q
if [ $? -eq 0 ]; then
    echo "✓ Dependencies installed"
else
    echo "✗ Failed to install dependencies"
    exit 1
fi

echo ""
echo "Step 2: Running full test suite..."
pytest test_task_manager.py -v -q
if [ $? -eq 0 ]; then
    echo "✓ All tests passed"
else
    echo "✗ Some tests failed"
fi

echo ""
echo "Step 3: Generating coverage report with test contexts..."
coverage run --context=test -m pytest test_task_manager.py -q
coverage html --show-contexts
if [ $? -eq 0 ]; then
    echo "✓ Coverage report generated"
else
    echo "✗ Failed to generate coverage report"
    exit 1
fi

echo ""
echo "Step 4: Opening coverage report..."
echo ""
echo "Coverage report is available at: htmlcov/index.html"
echo ""
echo "To view the report:"
echo "  - Open htmlcov/index.html in your browser"
echo "  - Click on 'task_manager.py' to see the coverage details"
echo "  - Click on any line number to see which tests cover that line"
echo ""
echo "=========================================="
echo "Setup complete! You're ready to begin."
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Review the README.md for exercise instructions"
echo "2. Explore the coverage report"
echo "3. Wait for your instructor to reveal the regression"
echo "4. Identify and build your regression test suite"
echo ""
