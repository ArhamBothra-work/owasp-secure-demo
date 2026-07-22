#!/bin/bash
# OWASP Vulnerable Demo - Test Suite Wrapper

cd "$(dirname "$0")/.."
python tests/vulnerability_suite.py "$@"
