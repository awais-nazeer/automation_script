#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
AdsPower Script Generator Runner
-------------------------------
Main entry point for the application.
"""

import os
import sys
import tkinter as tk
from script_generator import ScriptGenerator
from proxy_manager import ProxyManager

def main():
    """Main entry point for the application."""
    try:
        # Initialize components
        proxy_manager = ProxyManager()
        script_generator = ScriptGenerator()
        
        # Import UI module here to avoid circular imports
        from ui_simplified import run_ui
        
        # Run the UI
        run_ui(script_generator, proxy_manager)
        
    except Exception as e:
        print(f"Error starting application: {str(e)}")
        return 1
        
    return 0

if __name__ == "__main__":
    sys.exit(main())