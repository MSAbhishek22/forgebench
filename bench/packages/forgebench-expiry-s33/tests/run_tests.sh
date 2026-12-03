#!/bin/bash
# Runs the hidden feature tests and the regression suite against the
# candidate repository at /app.
set -e
cp tests/test_feature.py /app/tests/test_feature.py
cp tests/test_regression.py /app/tests/test_regression.py
cd /app
python -m unittest tests.test_feature tests.test_regression
