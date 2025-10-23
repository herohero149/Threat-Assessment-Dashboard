#!/usr/bin/env python3
"""
Demo Runner for Threat Assessment Dashboard
"""

import sys
import os

# Use demo configuration
sys.path.insert(0, '.')
import demo_config as config
sys.modules['config'] = config

from main import main

if __name__ == "__main__":
    print("Starting Threat Assessment Dashboard Demo")
    print("Using demo video with simulated aerial objects")
    print("Demo uses lower thresholds for more activity")
    print("-" * 60)
    main()
