#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
AdsPower Automation Script Generator
-----------------------------------
A professional tool for generating randomized browser automation scripts
with proxy integration for AdsPower browser.
"""

import os
import sys
import json
import argparse
from datetime import datetime

# Local imports
from script_generator import ScriptGenerator
from proxy_manager import ProxyManager
from ui import UserInterface

def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="AdsPower Automation Script Generator",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter
    )
    parser.add_argument("-g", "--gui", action="store_true", help="Launch GUI mode")
    parser.add_argument("-o", "--output", default="ads_script.json", help="Output script filename")
    parser.add_argument("-p", "--pages", type=int, default=5, help="Number of pages to visit")
    parser.add_argument("-u", "--urls", nargs="+", help="List of URLs to visit")
    parser.add_argument("--proxy", action="store_true", help="Use proxy scraping and validation")
    parser.add_argument("--proxy-count", type=int, default=5, help="Number of proxies to fetch")
    
    return parser.parse_args()

def main():
    """Main entry point for the application."""
    args = parse_arguments()
    
    if args.gui:
        # Launch GUI mode
        app = UserInterface()
        app.run()
    else:
        # CLI mode
        print("AdsPower Automation Script Generator")
        print("-----------------------------------")
        
        # Initialize proxy manager if requested
        proxies = []
        if args.proxy:
            print("Fetching and validating proxies...")
            proxy_manager = ProxyManager()
            proxies = proxy_manager.get_valid_proxies(args.proxy_count)
            print(f"Found {len(proxies)} valid proxies")
        
        # Generate script
        urls = args.urls if args.urls else ["google.com"]
        generator = ScriptGenerator(
            page_count=args.pages,
            urls=urls,
            proxies=proxies
        )
        
        script = generator.generate()
        
        # Save script to file
        with open(args.output, 'w', encoding='utf-8') as f:
            json.dump(script, f, indent=2)
        
        print(f"Script generated successfully: {args.output}")
        print(f"- Pages: {args.pages}")
        print(f"- URLs: {', '.join(urls)}")
        if proxies:
            print(f"- Proxies: {len(proxies)}")

if __name__ == "__main__":
    main()