#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Script Generator Module
----------------------
Generates randomized browser automation scripts for AdsPower browser.
"""

import random
import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional

class ScriptGenerator:
    """Generates randomized browser automation scripts."""
    
    def __init__(self, page_count: int = 5, urls: List[str] = None, proxies: List[Dict] = None):
        """
        Initialize the script generator.
        
        Args:
            page_count: Number of pages to visit
            urls: List of URLs to visit (will be cycled if fewer than page_count)
            proxies: List of proxies to use (optional)
        """
        self.page_count = max(1, page_count)
        self.urls = urls or ["google.com"]
        self.proxies = proxies or []
        
        # Ensure we have enough URLs by cycling through the list
        if len(self.urls) < self.page_count:
            self.urls = (self.urls * (self.page_count // len(self.urls) + 1))[:self.page_count]
            
        # Action types and their probabilities
        self.action_types = {
            "waitTime": 1.0,       # Always include wait times
            "gotoUrl": 1.0,        # Always navigate to URLs
            "scrollPage": 0.95,    # Almost always scroll
            "mouseMove": 0.7,      # Often move the mouse
            "click": 0.6,          # Sometimes click elements
            "keyboard": 0.4,       # Occasionally use keyboard
            "newPage": 0.3,        # Sometimes open new pages
        }
        
    def _generate_metadata(self) -> Dict:
        """Generate metadata for the script."""
        return {
            "type": "metadata",
            "config": {
                "title": "Advanced Browser Automation Script with Human-Like Interaction Patterns",
                "purpose": "This script simulates natural human browsing behavior to avoid detection by anti-bot systems.",
                "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "humanizationTechniques": [
                    "Random wait intervals between actions",
                    "Natural scrolling patterns with smooth transitions",
                    "Varied scroll distances that change between pages",
                    "Random mouse movements and click patterns",
                    "Multiple page visits with different behavior patterns",
                    "Occasional keyboard interactions for authenticity"
                ],
                "pageCount": self.page_count,
                "targetUrls": self.urls,
                "proxyCount": len(self.proxies)
            }
        }
        
    def _generate_wait_time(self, is_long_wait: bool = False) -> Dict:
        """Generate a wait time action with randomized duration."""
        base_timeout = random.randint(3000, 8000) if is_long_wait else random.randint(1500, 5000)
        min_timeout = int(base_timeout * 0.7)
        max_timeout = int(base_timeout * 1.5)
        
        return {
            "type": "waitTime",
            "config": {
                "timeoutType": "randomInterval",
                "timeout": base_timeout,
                "timeoutMin": min_timeout,
                "timeoutMax": max_timeout,
                "remark": f"{'Long wait for page processing' if is_long_wait else 'Wait between actions'}"
            }
        }
        
    def _generate_goto_url(self, url: str, page_num: int) -> Dict:
        """Generate a URL navigation action."""
        return {
            "type": "gotoUrl",
            "config": {
                "url": url,
                "timeout": random.randint(30000, 60000),
                "remark": f"Navigate to {url} (Page {page_num})"
            }
        }
        
    def _generate_scroll_action(self, position: str, distance: Optional[int] = None) -> Dict:
        """Generate a scroll action."""
        wheel_distance_min = random.randint(80, 150)
        wheel_distance_max = random.randint(wheel_distance_min + 50, wheel_distance_min + 150)
        
        return {
            "type": "scrollPage",
            "config": {
                "rangeType": "window",
                "selectorRadio": "CSS",
                "selector": "",
                "serial": 1,
                "distance": distance or 0,
                "type": "smooth",
                "scrollType": "position",
                "position": position,
                "remark": f"Scroll to {position}" + (f" ({distance}px)" if distance else ""),
                "randomWheelDistance": [
                    wheel_distance_min,
                    wheel_distance_max
                ],
                "randomWheelSleepTime": [
                    random.randint(200, 300),
                    random.randint(300, 450)
                ]
            }
        }
        
    def _generate_mouse_move(self) -> Dict:
        """Generate a mouse movement action."""
        return {
            "type": "mouseMove",
            "config": {
                "moveType": "random",
                "elementType": "viewport",
                "remark": "Random mouse movement for natural behavior"
            }
        }
        
    def _generate_click_action(self) -> Dict:
        """Generate a click action on a random position."""
        return {
            "type": "click",
            "config": {
                "clickType": "random",
                "elementType": "viewport",
                "remark": "Random click for engagement simulation"
            }
        }
        
    def _generate_keyboard_action(self) -> Dict:
        """Generate a keyboard action."""
        key_options = ["PageDown", "PageUp", "ArrowDown", "ArrowUp", "Tab"]
        selected_key = random.choice(key_options)
        
        return {
            "type": "keyboard",
            "config": {
                "type": selected_key,
                "remark": f"Random {selected_key} interaction for natural behavior"
            }
        }
        
    def _generate_new_page(self) -> Dict:
        """Generate a new page action."""
        return {
            "type": "newPage",
            "config": {}
        }
        
    def _generate_proxy_config(self, proxy: Dict) -> Dict:
        """Generate a proxy configuration action."""
        return {
            "type": "setProxy",
            "config": {
                "proxyType": proxy.get("type", "http"),
                "host": proxy.get("host", ""),
                "port": proxy.get("port", 0),
                "username": proxy.get("username", ""),
                "password": proxy.get("password", ""),
                "remark": f"Set proxy to {proxy.get('host')}:{proxy.get('port')}"
            }
        }
        
    def _should_include_action(self, action_type: str) -> bool:
        """Determine if an action should be included based on its probability."""
        return random.random() <= self.action_types.get(action_type, 0)
        
    def generate_page_actions(self, page_num: int, url: str, proxy: Optional[Dict] = None) -> List[Dict]:
        """Generate a sequence of actions for a single page visit."""
        actions = []
        
        # Initial wait
        actions.append(self._generate_wait_time())
        
        # Set proxy if available
        if proxy:
            actions.append(self._generate_proxy_config(proxy))
            
        # Navigate to URL
        actions.append(self._generate_goto_url(url, page_num))
        
        # Generate 3-7 random interactions
        interaction_count = random.randint(3, 7)
        
        # Always include at least one scroll to bottom
        actions.append(self._generate_scroll_action("bottom"))
        actions.append(self._generate_wait_time())
        
        # Random middle scroll with random distance
        if self._should_include_action("scrollPage"):
            middle_distance = random.randint(400, 800)
            actions.append(self._generate_scroll_action("middle", middle_distance))
            actions.append(self._generate_wait_time())
            
        # Additional random interactions
        for _ in range(interaction_count):
            # Randomly select an action type based on probabilities
            if self._should_include_action("mouseMove"):
                actions.append(self._generate_mouse_move())
                
            if self._should_include_action("click"):
                actions.append(self._generate_click_action())
                
            if self._should_include_action("keyboard"):
                actions.append(self._generate_keyboard_action())
                
            if self._should_include_action("scrollPage"):
                position = random.choice(["top", "middle", "bottom"])
                distance = random.randint(300, 900) if position == "middle" else 0
                actions.append(self._generate_scroll_action(position, distance))
                
            # Add wait time between actions
            actions.append(self._generate_wait_time())
            
        # Final scroll back to top
        actions.append(self._generate_scroll_action("top"))
        
        # Final longer wait
        actions.append(self._generate_wait_time(is_long_wait=True))
        
        return actions
        
    def generate(self) -> List[Dict]:
        """Generate the complete automation script."""
        script = []
        
        # Add metadata
        script.append(self._generate_metadata())
        
        # Generate actions for each page
        for i in range(self.page_count):
            page_num = i + 1
            url = self.urls[i]
            
            # Select a proxy if available
            proxy = random.choice(self.proxies) if self.proxies else None
            
            # Generate page actions
            page_actions = self.generate_page_actions(page_num, url, proxy)
            script.extend(page_actions)
            
            # Add new page action if not the last page
            if i < self.page_count - 1:
                script.append(self._generate_new_page())
                
        return script