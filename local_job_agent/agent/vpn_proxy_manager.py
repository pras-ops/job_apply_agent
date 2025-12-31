"""
VPN/Proxy Manager - Handles IP rotation to avoid Cloudflare blocks
Supports multiple providers: Proton VPN, residential proxies, etc.
"""
import subprocess
import time
import random
import os
from typing import Optional, Dict, Any


class VPNProxyManager:
    """
    Manages VPN/proxy connections to avoid Cloudflare blocks
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize VPN/Proxy manager
        
        Args:
            config: Configuration dict with VPN/proxy settings
        """
        self.config = config
        self.vpn_type = config.get("vpn_type", "none")  # "proton", "residential", "none"
        self.proxy_config = config.get("proxy", {})
        self.connected = False
    
    def connect(self) -> bool:
        """
        Connect to VPN/proxy
        
        Returns:
            True if connected successfully
        """
        if self.vpn_type == "none":
            return True
        
        try:
            if self.vpn_type == "proton":
                return self._connect_proton_vpn()
            elif self.vpn_type == "residential":
                return self._connect_residential_proxy()
            elif self.vpn_type == "tor":
                return self._connect_tor()
            else:
                print(f"Warning: Unknown VPN type: {self.vpn_type}")
                return False
        except Exception as e:
            print(f"Warning: VPN connection failed: {e}")
            print("Continuing without VPN (manual connection recommended)")
            return False
    
    def _connect_proton_vpn(self) -> bool:
        """Connect to Proton VPN"""
        try:
            # Try common Proton VPN paths
            paths = [
                r"C:\Program Files\Proton\VPN\ProtonVPN.exe",
                r"C:\Program Files (x86)\Proton\VPN\ProtonVPN.exe",
                "/usr/bin/protonvpn",
                "protonvpn"  # If in PATH
            ]
            
            for path in paths:
                try:
                    if os.path.exists(path) or path == "protonvpn":
                        # Try CLI connect
                        result = subprocess.run(
                            [path, "connect", "--fastest"],
                            capture_output=True,
                            timeout=30
                        )
                        if result.returncode == 0:
                            time.sleep(10)  # Wait for connection
                            self.connected = True
                            print("✓ Proton VPN connected")
                            return True
                except (FileNotFoundError, subprocess.TimeoutExpired):
                    continue
            
            print("⚠ Proton VPN not found. Please connect manually.")
            return False
        except Exception as e:
            print(f"Proton VPN connection error: {e}")
            return False
    
    def _connect_residential_proxy(self) -> bool:
        """Connect to residential proxy (for Cloudflare bypass)"""
        # This would integrate with services like Bright Data, Smartproxy, etc.
        # For now, return True if proxy config is provided
        if self.proxy_config.get("host"):
            self.connected = True
            print("✓ Residential proxy configured")
            return True
        return False
    
    def _connect_tor(self) -> bool:
        """Connect via Tor (for maximum anonymity)"""
        try:
            # Check if Tor is running
            result = subprocess.run(
                ["curl", "--socks5-hostname", "127.0.0.1:9050", "https://check.torproject.org/api/ip"],
                capture_output=True,
                timeout=5
            )
            if result.returncode == 0:
                self.connected = True
                print("✓ Tor connection active")
                return True
            else:
                print("⚠ Tor not running. Please start Tor service.")
                return False
        except Exception:
            print("⚠ Tor check failed. Please ensure Tor is running.")
            return False
    
    def get_proxy_config(self) -> Optional[Dict[str, str]]:
        """
        Get proxy configuration for Playwright
        
        Returns:
            Proxy dict or None
        """
        if self.vpn_type == "residential" and self.proxy_config.get("host"):
            return {
                "server": f"http://{self.proxy_config['host']}:{self.proxy_config.get('port', 8080)}",
                "username": self.proxy_config.get("username"),
                "password": self.proxy_config.get("password")
            }
        elif self.vpn_type == "tor":
            return {
                "server": "socks5://127.0.0.1:9050"
            }
        return None
    
    def rotate_ip(self) -> bool:
        """
        Rotate IP address (reconnect VPN/proxy)
        
        Returns:
            True if rotated successfully
        """
        if self.vpn_type == "proton":
            # Disconnect and reconnect
            try:
                subprocess.run(["protonvpn", "disconnect"], timeout=10)
                time.sleep(2)
                return self._connect_proton_vpn()
            except:
                return False
        elif self.vpn_type == "residential":
            # Residential proxies usually rotate automatically
            return True
        return True
    
    def disconnect(self):
        """Disconnect VPN/proxy"""
        if self.vpn_type == "proton" and self.connected:
            try:
                subprocess.run(["protonvpn", "disconnect"], timeout=10)
                self.connected = False
            except:
                pass

