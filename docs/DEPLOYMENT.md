# Production Deployment Guide

## Overview

This guide covers deploying DLI-TEA in production environments for reliable 24/7 operation.

## System Requirements

### Hardware
- **CPU**: Multi-core processor (2+ cores recommended)
- **RAM**: 4GB minimum, 8GB recommended for 24-channel streaming
- **Storage**: 10GB minimum, SSD recommended for performance
- **Network**: Gigabit Ethernet for high-bandwidth streaming
- **USB**: Dedicated USB 3.0 port for Digital Loggers device

### Operating System
- **Linux Distribution**: Ubuntu 20.04 LTS, Debian 11, CentOS 8, RHEL 8
- **Kernel**: 5.4+ with USB support
- **Architecture**: x86_64 (Intel/AMD 64-bit)

## Installation

### 1. System Preparation

```bash
# Update system
sudo apt-get update && sudo apt-get upgrade -y

# Install system dependencies
sudo apt-get install -y \
    libusb-1.0-0-dev \
    python3-dev \
    python3-pip \
    icecast2 \
    nginx \
    curl \
    git \
    htop \
    iotop \
    screen \
    logrotate
```

### 2. User and Permissions

```bash
# Create dedicated user
sudo useradd -r -s /bin/bash -d /opt/dli-tea -m dli-audio

# Add to required groups
sudo usermod -a -G dialout,audio dli-audio

# Create directories
sudo mkdir -p /opt/dli-tea
sudo mkdir -p /var/log/dli-audio
sudo mkdir -p /var/lib/dli-audio

# Set ownership
sudo chown -R dli-audio:dli-audio /opt/dli-tea /var/log/dli-audio /var/lib/dli-audio
```

### 3. Application Deployment

```bash
# Switch to application user
sudo -u dli-audio -i

# Deploy application
cd /opt/dli-tea
git clone <repository-url> .

# Install Python dependencies
curl -LsSf https://astral.sh/uv/install.sh | sh
source ~/.bashrc
uv sync
```

### 4. Device Configuration

```bash
# Create udev rule for device
sudo tee /etc/udev/rules.d/99-dli-audio.rules << 'EOF'
# Digital Loggers Inc. 24-Channel Audio Device
SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6001", MODE="0666", GROUP="dialout", OWNER="dli-audio"
EOF

# Reload udev rules
sudo udevadm control --reload-rules
sudo udevadm trigger
```

## Icecast Configuration

### 1. Production Icecast Setup

```bash
# Backup default config
sudo cp /etc/icecast2/icecast.xml /etc/icecast2/icecast.xml.backup

# Create production configuration
sudo tee /etc/icecast2/icecast.xml << 'EOF'
<icecast>
    <location>Emergency Communications Center</location>
    <admin>admin@your-domain.com</admin>

    <limits>
        <clients>500</clients>
        <sources>50</sources>
        <queue-size>1048576</queue-size>
        <client-timeout>30</client-timeout>
        <header-timeout>15</header-timeout>
        <source-timeout>10</source-timeout>
        <burst-on-connect>1</burst-on-connect>
        <burst-size>65536</burst-size>
    </limits>

    <authentication>
        <source-password>CHANGE_THIS_PASSWORD</source-password>
        <relay-password>CHANGE_THIS_PASSWORD</relay-password>
        <admin-user>admin</admin-user>
        <admin-password>CHANGE_THIS_PASSWORD</admin-password>
    </authentication>

    <hostname>your-server.domain.com</hostname>
    
    <listen-socket>
        <port>8000</port>
        <bind-address>0.0.0.0</bind-address>
    </listen-socket>

    <mount type="normal">
        <mount-name>/emergency</mount-name>
        <password>CHANGE_THIS_PASSWORD</password>
        <stream-name>Emergency Services</stream-name>
        <stream-description>Emergency and public safety communications</stream-description>
        <stream-url>http://your-server.domain.com</stream-url>
        <genre>Public Safety</genre>
        <type>application/ogg</type>
        <bitrate>128</bitrate>
        <public>0</public>
    </mount>

    <fileserve>1</fileserve>
    
    <paths>
        <basedir>/usr/share/icecast2</basedir>
        <logdir>/var/log/icecast2</logdir>
        <pidfile>/var/run/icecast2/icecast2.pid</pidfile>
        <webroot>/usr/share/icecast2/web</webroot>
        <adminroot>/usr/share/icecast2/admin</adminroot>
        <alias source="/" destination="/status.xsl"/>
    </paths>

    <logging>
        <accesslog>access.log</accesslog>
        <errorlog>error.log</errorlog>
        <playlistlog>playlist.log</playlistlog>
        <loglevel>3</loglevel>
        <logsize>10000</logsize>
        <logarchive>1</logarchive>
    </logging>

    <security>
        <chroot>0</chroot>
    </security>
</icecast>
EOF
```

### 2. SSL/TLS Configuration

```bash
# Install SSL certificate (Let's Encrypt example)
sudo apt-get install certbot

# Obtain certificate
sudo certbot certonly --standalone -d your-server.domain.com

# Configure Icecast for SSL
# Add to icecast.xml:
```

```xml
<listen-socket>
    <port>8443</port>
    <bind-address>0.0.0.0</bind-address>
    <ssl>1</ssl>
</listen-socket>

<paths>
    <ssl-certificate>/etc/letsencrypt/live/your-server.domain.com/fullchain.pem</ssl-certificate>
    <ssl-private-key>/etc/letsencrypt/live/your-server.domain.com/privkey.pem</ssl-private-key>
</paths>
```

## Application Configuration

### 1. Production Config

```bash
# Create production configuration
sudo -u dli-audio tee /opt/dli-tea/config.json << 'EOF'
{
  "device": {
    "name": "Digital Loggers Inc. 24-Channel Audio Recorder",
    "sample_rate": 8000,
    "bits_per_sample": 16,
    "total_channels": 24
  },
  "global_settings": {
    "logging_level": "INFO",
    "chunk_size": 2048,
    "buffer_size": 200,
    "stream_timeout": 5000,
    "reconnect_attempts": 5,
    "reconnect_delay": 10
  },
  "default_icecast": {
    "server": "localhost",
    "port": 8000,
    "password": "CHANGE_THIS_PASSWORD",
    "username": "source",
    "description": "Emergency Communications Audio",
    "genre": "Public Safety",
    "public": false,
    "bitrate": 128,
    "format": "mp3",
    "encoding": "utf-8"
  },
  "archive": {
    "enabled": true,
    "path": "/var/lib/dli-audio/archive",
    "format": "wav",
    "max_file_size_mb": 500,
    "rotation_hours": 6,
    "keep_days": 90,
    "compress": true
  },
  "monitoring": {
    "enabled": true,
    "stats_interval_seconds": 300,
    "log_channel_activity": true,
    "log_connection_status": true,
    "alert_on_disconnection": true,
    "metrics_port": 9090
  }
}
EOF
```

## Systemd Service

### 1. Create Service File

```bash
sudo tee /etc/systemd/system/dli-audio.service << 'EOF'
[Unit]
Description=Digital Loggers Audio Streamer
Documentation=https://github.com/your-org/dli-tea
After=network.target icecast2.service
Wants=icecast2.service
StartLimitIntervalSec=60
StartLimitBurst=3

[Service]
Type=exec
User=dli-audio
Group=dli-audio
WorkingDirectory=/opt/dli-tea
Environment=PATH=/opt/dli-tea/.venv/bin:/usr/local/bin:/usr/bin:/bin
ExecStart=/opt/dli-tea/.venv/bin/python main_configurable.py
ExecReload=/bin/kill -HUP $MAINPID
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal
SyslogIdentifier=dli-audio

# Security settings
NoNewPrivileges=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/var/log/dli-audio /var/lib/dli-audio
PrivateTmp=true
ProtectKernelTunables=true
ProtectKernelModules=true
ProtectControlGroups=true

# Resource limits
LimitNOFILE=65536
LimitNPROC=4096

[Install]
WantedBy=multi-user.target
EOF
```

### 2. Enable and Start Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable services
sudo systemctl enable icecast2
sudo systemctl enable dli-audio

# Start services
sudo systemctl start icecast2
sudo systemctl start dli-audio

# Check status
sudo systemctl status icecast2
sudo systemctl status dli-audio
```

## Monitoring and Logging

### 1. Log Configuration

```bash
# Create logrotate configuration
sudo tee /etc/logrotate.d/dli-audio << 'EOF'
/var/log/dli-audio/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 dli-audio dli-audio
    postrotate
        /bin/systemctl reload dli-audio > /dev/null 2>&1 || true
    endscript
}
EOF
```

### 2. Monitoring Scripts

```bash
# Create monitoring script
sudo tee /usr/local/bin/dli-audio-monitor << 'EOF'
#!/bin/bash

# DLI-TEA Health Monitor
LOGFILE="/var/log/dli-audio/monitor.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# Check service status
if ! systemctl is-active --quiet dli-audio; then
    echo "[$TIMESTAMP] ERROR: dli-audio service is not running" >> "$LOGFILE"
    systemctl restart dli-audio
    exit 1
fi

# Check Icecast status
if ! systemctl is-active --quiet icecast2; then
    echo "[$TIMESTAMP] ERROR: icecast2 service is not running" >> "$LOGFILE"
    systemctl restart icecast2
    exit 1
fi

# Check device connectivity
if ! lsusb | grep -q "0403:6001"; then
    echo "[$TIMESTAMP] ERROR: Digital Loggers device not detected" >> "$LOGFILE"
    exit 1
fi

# Check Icecast connectivity
if ! curl -s http://localhost:8000/ > /dev/null; then
    echo "[$TIMESTAMP] ERROR: Icecast server not responding" >> "$LOGFILE"
    exit 1
fi

echo "[$TIMESTAMP] All systems operational" >> "$LOGFILE"
EOF

sudo chmod +x /usr/local/bin/dli-audio-monitor
```

### 3. Cron Jobs

```bash
# Add monitoring cron job
sudo crontab -e
# Add the following line:
# */5 * * * * /usr/local/bin/dli-audio-monitor

# Add log cleanup
echo "0 2 * * * find /var/log/dli-audio -name '*.log' -mtime +30 -delete" | sudo crontab -
```

## Security

### 1. Firewall Configuration

```bash
# Install and configure UFW
sudo ufw enable

# Allow SSH
sudo ufw allow ssh

# Allow Icecast
sudo ufw allow 8000/tcp
sudo ufw allow 8443/tcp

# Allow monitoring (if needed)
sudo ufw allow 9090/tcp

# Check status
sudo ufw status
```

### 2. Network Security

```bash
# Configure fail2ban for Icecast
sudo apt-get install fail2ban

sudo tee /etc/fail2ban/jail.local << 'EOF'
[icecast]
enabled = true
port = 8000,8443
filter = icecast
logpath = /var/log/icecast2/error.log
maxretry = 5
bantime = 3600
EOF

sudo systemctl restart fail2ban
```

## Performance Tuning

### 1. System Optimization

```bash
# Increase file descriptor limits
echo "dli-audio soft nofile 65536" | sudo tee -a /etc/security/limits.conf
echo "dli-audio hard nofile 65536" | sudo tee -a /etc/security/limits.conf

# Optimize network settings
sudo tee -a /etc/sysctl.conf << 'EOF'
# Network optimizations for streaming
net.core.rmem_max = 134217728
net.core.wmem_max = 134217728
net.ipv4.tcp_rmem = 4096 87380 134217728
net.ipv4.tcp_wmem = 4096 65536 134217728
net.core.netdev_max_backlog = 5000
EOF

sudo sysctl -p
```

### 2. USB Optimization

```bash
# Increase USB buffer sizes
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6001", ATTR{bConfigurationValue}="1"' | sudo tee -a /etc/udev/rules.d/99-dli-audio.rules

# Disable USB autosuspend for the device
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6001", ATTR{power/autosuspend}="-1"' | sudo tee -a /etc/udev/rules.d/99-dli-audio.rules
```

## Backup and Recovery

### 1. Configuration Backup

```bash
# Create backup script
sudo tee /usr/local/bin/dli-audio-backup << 'EOF'
#!/bin/bash
BACKUP_DIR="/var/backups/dli-audio"
DATE=$(date +%Y%m%d_%H%M%S)

mkdir -p "$BACKUP_DIR"

# Backup configuration
tar -czf "$BACKUP_DIR/config_$DATE.tar.gz" -C /opt/dli-tea config.json

# Backup Icecast config
cp /etc/icecast2/icecast.xml "$BACKUP_DIR/icecast_$DATE.xml"

# Backup service file
cp /etc/systemd/system/dli-audio.service "$BACKUP_DIR/service_$DATE.service"

# Remove old backups (keep 30 days)
find "$BACKUP_DIR" -name "*.tar.gz" -mtime +30 -delete
find "$BACKUP_DIR" -name "*.xml" -mtime +30 -delete
find "$BACKUP_DIR" -name "*.service" -mtime +30 -delete

echo "Backup completed: $DATE"
EOF

sudo chmod +x /usr/local/bin/dli-audio-backup

# Schedule daily backups
echo "0 3 * * * /usr/local/bin/dli-audio-backup" | sudo crontab -e
```

## Troubleshooting

### 1. Service Issues

```bash
# Check service status
sudo systemctl status dli-audio
sudo journalctl -u dli-audio -f

# Check device detection
lsusb | grep "0403:6001"

# Check permissions
ls -la /dev/bus/usb/*/
groups dli-audio
```

### 2. Performance Issues

```bash
# Monitor system resources
htop
iotop
netstat -i

# Check USB bandwidth
lsusb -v | grep -A 10 -B 10 "0403:6001"

# Monitor network connections
ss -tuln | grep :8000
```

### 3. Audio Quality Issues

```bash
# Check audio buffer settings in config.json
# Monitor for buffer underruns in logs
grep -i "buffer\|underrun" /var/log/dli-audio/*.log

# Test individual channels
sudo -u dli-audio /opt/dli-tea/.venv/bin/python tests/test_data_reading.py
```

## Maintenance

### 1. Regular Maintenance Tasks

- **Daily**: Check service status and logs
- **Weekly**: Review performance metrics and audio quality
- **Monthly**: Update system packages and security patches
- **Quarterly**: Review and rotate passwords
- **Annually**: Hardware inspection and replacement planning

### 2. Update Procedure

```bash
# Backup current configuration
/usr/local/bin/dli-audio-backup

# Stop services
sudo systemctl stop dli-audio

# Update application
sudo -u dli-audio -i
cd /opt/dli-tea
git pull
uv sync

# Restart services
sudo systemctl start dli-audio
sudo systemctl status dli-audio
```

This deployment guide provides a robust foundation for production operation of DLI-TEA in professional environments.
