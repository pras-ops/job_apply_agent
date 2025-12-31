# VPN/Proxy Setup Guide

## Overview

The agent supports multiple VPN/proxy options to avoid Cloudflare blocks and IP bans:

1. **Proton VPN** (Free/Paid)
2. **Residential Proxies** (Bright Data, Smartproxy, etc.)
3. **Tor** (Maximum anonymity)
4. **None** (No VPN, not recommended for production)

## Configuration

Edit `config.json`:

```json
{
  "vpn": {
    "vpn_type": "proton",
    "proxy": {
      "host": "",
      "port": 8080,
      "username": "",
      "password": ""
    }
  }
}
```

## Option 1: Proton VPN (Recommended for Cloudflare Bypass)

### Setup:
1. Install Proton VPN: https://protonvpn.com/download
2. Create account (free tier available)
3. Set in config:
   ```json
   "vpn_type": "proton"
   ```

### How it works:
- Agent automatically connects to fastest server
- Rotates IP on retries
- Free tier: 3 countries, medium speed
- Paid tier: All countries, faster speeds

### Manual Connection:
If auto-connect fails, manually connect Proton VPN before running agent.

---

## Option 2: Residential Proxies (Best for Cloudflare)

### Providers:
- **Bright Data** (formerly Luminati): https://brightdata.com
- **Smartproxy**: https://smartproxy.com
- **Oxylabs**: https://oxylabs.io

### Setup:
1. Sign up for residential proxy service
2. Get proxy credentials (host, port, username, password)
3. Set in config:
   ```json
   "vpn_type": "residential",
   "proxy": {
     "host": "your-proxy-host.com",
     "port": 8080,
     "username": "your-username",
     "password": "your-password"
   }
   ```

### Advantages:
- ✅ Best Cloudflare bypass (real residential IPs)
- ✅ Automatic IP rotation
- ✅ High success rate
- ❌ Costs money (~$75-500/month)

---

## Option 3: Tor (Maximum Anonymity)

### Setup:
1. Install Tor Browser: https://www.torproject.org
2. Start Tor service (runs on port 9050)
3. Set in config:
   ```json
   "vpn_type": "tor"
   ```

### Advantages:
- ✅ Free
- ✅ Maximum anonymity
- ✅ IP rotation
- ❌ Slower speeds
- ❌ Some sites block Tor

---

## Option 4: No VPN (Not Recommended)

```json
"vpn_type": "none"
```

**Warning**: Without VPN, you risk:
- IP bans from search engines
- Cloudflare blocks
- Rate limiting

---

## Cloudflare Bypass Features

The agent includes additional Cloudflare bypass techniques:

1. **Stealth Scripts**: Removes automation indicators
2. **Realistic Browser Fingerprint**: Real user agent, viewport, etc.
3. **Human-like Delays**: Random delays between actions
4. **IP Rotation**: Automatic rotation on retries

---

## Testing VPN Connection

Run this to test:

```python
from agent.vpn_proxy_manager import VPNProxyManager

config = {"vpn_type": "proton"}
vpn = VPNProxyManager(config)
if vpn.connect():
    print("VPN connected!")
    proxy = vpn.get_proxy_config()
    print(f"Proxy config: {proxy}")
else:
    print("VPN connection failed")
```

---

## Troubleshooting

### Proton VPN not connecting:
- Check if Proton VPN is installed
- Try manual connection first
- Check firewall settings

### Residential proxy errors:
- Verify credentials
- Check proxy host/port
- Test proxy with curl: `curl -x http://user:pass@host:port https://api.ipify.org`

### Tor not working:
- Ensure Tor service is running
- Check if port 9050 is open
- Try: `curl --socks5-hostname 127.0.0.1:9050 https://check.torproject.org/api/ip`

### Cloudflare still blocking:
- Use residential proxies (best option)
- Increase delays between requests
- Rotate IP more frequently

---

## Recommended Setup for Production

For best results avoiding Cloudflare:

1. **Use Residential Proxies** (Bright Data or Smartproxy)
2. Set `vpn_type: "residential"` with your proxy credentials
3. Enable IP rotation on retries
4. Use realistic delays (already configured)

This combination provides the highest success rate for bypassing Cloudflare protection.

