#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Proxy Manager Module
-------------------
Scrapes, validates, and manages proxies for use with AdsPower browser.
"""

import requests
import concurrent.futures
import random
import time
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('proxy_manager')

@dataclass
class Proxy:
    """Represents a proxy with its details and status."""
    host: str
    port: int
    type: str = "http"
    username: str = ""
    password: str = ""
    country: str = ""
    anonymity: str = ""
    response_time: float = 0.0
    is_valid: bool = False
    
    def to_dict(self) -> Dict:
        """Convert proxy to dictionary format."""
        return {
            "host": self.host,
            "port": self.port,
            "type": self.type,
            "username": self.username,
            "password": self.password,
            "country": self.country,
            "anonymity": self.anonymity,
            "response_time": self.response_time,
            "is_valid": self.is_valid
        }
    
    def to_url(self) -> str:
        """Convert proxy to URL format."""
        auth = f"{self.username}:{self.password}@" if self.username and self.password else ""
        return f"{self.type}://{auth}{self.host}:{self.port}"
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Proxy':
        """Create a Proxy instance from a dictionary."""
        return cls(
            host=data.get("host", ""),
            port=data.get("port", 0),
            type=data.get("type", "http"),
            username=data.get("username", ""),
            password=data.get("password", ""),
            country=data.get("country", ""),
            anonymity=data.get("anonymity", ""),
            response_time=data.get("response_time", 0.0),
            is_valid=data.get("is_valid", False)
        )


class ProxyManager:
    """Manages proxy scraping, validation, and selection."""
    
    # Free proxy provider URLs
    PROXY_SOURCES = [
        "https://www.proxy-list.download/api/v1/get?type=http",
        "https://www.proxy-list.download/api/v1/get?type=https",
        "https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/http.txt",
        "https://raw.githubusercontent.com/ShiftyTR/Proxy-List/master/https.txt",
        "https://raw.githubusercontent.com/clarketm/proxy-list/master/proxy-list.txt"
    ]
    
    # Test URLs for proxy validation
    TEST_URLS = [
        "https://www.google.com",
        "https://www.bing.com",
        "https://www.cloudflare.com"
    ]
    
    def __init__(self, timeout: int = 10, max_workers: int = 20):
        """
        Initialize the proxy manager.
        
        Args:
            timeout: Timeout in seconds for proxy validation
            max_workers: Maximum number of concurrent workers for validation
        """
        self.timeout = timeout
        self.max_workers = max_workers
        self.proxies: List[Proxy] = []
        
    def scrape_proxies(self) -> int:
        """
        Scrape proxies from various sources.
        
        Returns:
            Number of proxies scraped
        """
        logger.info("Starting proxy scraping...")
        raw_proxies = set()
        
        for source in self.PROXY_SOURCES:
            try:
                logger.info(f"Scraping from {source}")
                response = requests.get(source, timeout=self.timeout)
                
                if response.status_code == 200:
                    # Process the response based on expected format
                    if "githubusercontent.com" in source:
                        # Plain text format with one proxy per line
                        lines = response.text.strip().split("\n")
                        raw_proxies.update(lines)
                    elif "proxy-list.download" in source:
                        # Plain text format with one proxy per line
                        lines = response.text.strip().split("\n")
                        raw_proxies.update(lines)
                    elif "clarketm" in source:
                        # Special format parsing for clarketm list
                        lines = response.text.strip().split("\n")
                        for line in lines:
                            if ":" in line and not line.startswith("#"):
                                parts = line.split()
                                if parts:
                                    raw_proxies.add(parts[0])
            except Exception as e:
                logger.error(f"Error scraping from {source}: {str(e)}")
        
        # Process raw proxies into Proxy objects
        for raw_proxy in raw_proxies:
            try:
                if ":" in raw_proxy:
                    host, port = raw_proxy.split(":")
                    port = int(port.strip())
                    proxy = Proxy(host=host.strip(), port=port)
                    self.proxies.append(proxy)
            except Exception as e:
                logger.debug(f"Error parsing proxy {raw_proxy}: {str(e)}")
        
        logger.info(f"Scraped {len(self.proxies)} proxies")
        return len(self.proxies)
    
    def validate_proxy(self, proxy: Proxy) -> Tuple[Proxy, bool]:
        """
        Validate a single proxy by testing connectivity.
        
        Args:
            proxy: Proxy to validate
            
        Returns:
            Tuple of (updated proxy, is_valid)
        """
        test_url = random.choice(self.TEST_URLS)
        proxies = {
            "http": proxy.to_url(),
            "https": proxy.to_url()
        }
        
        start_time = time.time()
        try:
            response = requests.get(
                test_url,
                proxies=proxies,
                timeout=self.timeout,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            )
            
            elapsed = time.time() - start_time
            proxy.response_time = elapsed
            
            if response.status_code == 200:
                proxy.is_valid = True
                # Try to get country info from response headers
                if "X-Country" in response.headers:
                    proxy.country = response.headers["X-Country"]
                return proxy, True
        except Exception:
            pass
        
        proxy.is_valid = False
        return proxy, False
    
    def validate_proxies(self) -> int:
        """
        Validate all scraped proxies in parallel.
        
        Returns:
            Number of valid proxies
        """
        if not self.proxies:
            logger.warning("No proxies to validate. Run scrape_proxies() first.")
            return 0
        
        logger.info(f"Validating {len(self.proxies)} proxies...")
        valid_count = 0
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_proxy = {executor.submit(self.validate_proxy, proxy): proxy for proxy in self.proxies}
            
            for future in concurrent.futures.as_completed(future_to_proxy):
                proxy, is_valid = future.result()
                if is_valid:
                    valid_count += 1
                    logger.debug(f"Valid proxy: {proxy.host}:{proxy.port} ({proxy.response_time:.2f}s)")
        
        # Sort proxies by response time (fastest first)
        self.proxies.sort(key=lambda p: float('inf') if not p.is_valid else p.response_time)
        
        logger.info(f"Found {valid_count} valid proxies")
        return valid_count
    
    def get_valid_proxies(self) -> List[Dict]:
        """
        Get all valid proxies.
        
        Returns:
            List of valid proxies as dictionaries
        """
        return [proxy.to_dict() for proxy in self.proxies if proxy.is_valid]
    
    def get_fastest_proxies(self, count: int = 10) -> List[Dict]:
        """
        Get the fastest valid proxies.
        
        Args:
            count: Number of proxies to return
            
        Returns:
            List of fastest valid proxies as dictionaries
        """
        valid_proxies = [proxy for proxy in self.proxies if proxy.is_valid]
        return [proxy.to_dict() for proxy in valid_proxies[:count]]
    
    def add_proxy(self, host: str, port: int, proxy_type: str = "http", 
                 username: str = "", password: str = "") -> None:
        """
        Add a custom proxy to the list.
        
        Args:
            host: Proxy host
            port: Proxy port
            proxy_type: Proxy type (http, https, socks4, socks5)
            username: Proxy username (optional)
            password: Proxy password (optional)
        """
        proxy = Proxy(
            host=host,
            port=port,
            type=proxy_type,
            username=username,
            password=password
        )
        self.proxies.append(proxy)
        
    def load_from_file(self, filepath: str) -> int:
        """
        Load proxies from a file.
        
        Args:
            filepath: Path to the proxy file
            
        Returns:
            Number of proxies loaded
        """
        try:
            with open(filepath, 'r') as f:
                lines = f.readlines()
                
            count = 0
            for line in lines:
                line = line.strip()
                if line and ":" in line:
                    parts = line.split(":")
                    if len(parts) >= 2:
                        host = parts[0]
                        port = int(parts[1])
                        
                        # Check for auth credentials
                        username = ""
                        password = ""
                        if "@" in host:
                            auth, host = host.split("@")
                            if ":" in auth:
                                username, password = auth.split(":")
                        
                        proxy_type = "http"
                        if len(parts) > 2:
                            proxy_type = parts[2].lower()
                            
                        self.add_proxy(host, port, proxy_type, username, password)
                        count += 1
                        
            logger.info(f"Loaded {count} proxies from {filepath}")
            return count
        except Exception as e:
            logger.error(f"Error loading proxies from file: {str(e)}")
            return 0
    
    def save_to_file(self, filepath: str, valid_only: bool = True) -> int:
        """
        Save proxies to a file.
        
        Args:
            filepath: Path to save the proxy file
            valid_only: Whether to save only valid proxies
            
        Returns:
            Number of proxies saved
        """
        try:
            proxies_to_save = [p for p in self.proxies if p.is_valid or not valid_only]
            
            with open(filepath, 'w') as f:
                for proxy in proxies_to_save:
                    auth = f"{proxy.username}:{proxy.password}@" if proxy.username and proxy.password else ""
                    f.write(f"{auth}{proxy.host}:{proxy.port}:{proxy.type}\n")
                    
            logger.info(f"Saved {len(proxies_to_save)} proxies to {filepath}")
            return len(proxies_to_save)
        except Exception as e:
            logger.error(f"Error saving proxies to file: {str(e)}")
            return 0