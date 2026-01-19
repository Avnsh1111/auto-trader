# Deployment Guide

This guide covers deploying the AI Auto Trading System to production environments.

## Deployment Options

1. **Self-Hosted VPS** (Recommended)
2. **Cloud Platforms** (AWS, GCP, Azure)
3. **Docker** (Any environment)
4. **Local Server** (Development only)

---

## Option 1: Self-Hosted VPS Deployment

### Prerequisites

- Ubuntu 20.04+ or similar Linux VPS
- Minimum 2GB RAM, 2 CPU cores
- 20GB storage
- Static IP address
- SSH access

### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.11
sudo apt install software-properties-common -y
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install python3.11 python3.11-venv python3.11-dev -y

# Install PostgreSQL
sudo apt install postgresql postgresql-contrib -y

# Install required system packages
sudo apt install build-essential libpq-dev git nginx -y
```

### Step 2: PostgreSQL Configuration

```bash
# Switch to postgres user
sudo -u postgres psql

# Create database and user
CREATE DATABASE auto_trader;
CREATE USER trader WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE auto_trader TO trader;
\q
```

### Step 3: Application Setup

```bash
# Create application user
sudo adduser --system --group --home /opt/trading trading

# Clone repository
cd /opt/trading
sudo git clone <your-repo-url> app
cd app

# Create virtual environment
sudo -u trading python3.11 -m venv venv
sudo -u trading venv/bin/pip install -r requirements.txt

# Setup environment
sudo -u trading cp .env.example .env
sudo -u trading nano .env  # Edit with your credentials
```

### Step 4: Systemd Service

Create `/etc/systemd/system/trading.service`:

```ini
[Unit]
Description=AI Auto Trading System
After=network.target postgresql.service

[Service]
Type=simple
User=trading
Group=trading
WorkingDirectory=/opt/trading/app
Environment="PATH=/opt/trading/app/venv/bin"
ExecStart=/opt/trading/app/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable trading
sudo systemctl start trading
sudo systemctl status trading
```

### Step 5: Nginx Reverse Proxy

Create `/etc/nginx/sites-available/trading`:

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/trading /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### Step 6: SSL Certificate (Optional but Recommended)

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot --nginx -d your-domain.com
```

### Step 7: Firewall Configuration

```bash
# Allow SSH, HTTP, HTTPS
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

---

## Option 2: Docker Deployment

### Using Docker Compose

```bash
# Clone repository
git clone <your-repo-url>
cd slider

# Copy and edit environment
cp .env.example .env
nano .env  # Edit credentials

# Start services
docker-compose up -d

# View logs
docker-compose logs -f trading_app

# Stop services
docker-compose down
```

### Manual Docker Deployment

```bash
# Build image
docker build -t auto-trader .

# Create network
docker network create trading-net

# Run PostgreSQL
docker run -d \
  --name trading-db \
  --network trading-net \
  -e POSTGRES_DB=auto_trader \
  -e POSTGRES_USER=trader \
  -e POSTGRES_PASSWORD=secure_password \
  -v postgres-data:/var/lib/postgresql/data \
  postgres:15-alpine

# Run application
docker run -d \
  --name trading-app \
  --network trading-net \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/logs:/app/logs \
  --restart unless-stopped \
  auto-trader
```

---

## Option 3: AWS Deployment

### Using EC2

1. **Launch EC2 Instance**
   - AMI: Ubuntu 20.04 LTS
   - Instance Type: t3.small (minimum)
   - Storage: 20GB
   - Security Group: Allow ports 22, 80, 443

2. **Follow VPS deployment steps** above

### Using ECS (Elastic Container Service)

1. Push Docker image to ECR
2. Create ECS cluster
3. Create task definition
4. Create service
5. Configure load balancer

### Using RDS for Database

```bash
# Update .env with RDS endpoint
DATABASE_URL=postgresql+asyncpg://trader:password@your-rds-endpoint:5432/auto_trader
```

---

## Option 4: Cloud Platform Deployment

### Google Cloud Platform (Cloud Run)

```bash
# Build and push
gcloud builds submit --tag gcr.io/PROJECT-ID/trading-app

# Deploy
gcloud run deploy trading-app \
  --image gcr.io/PROJECT-ID/trading-app \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

### Azure (Container Instances)

```bash
# Login
az login

# Create resource group
az group create --name trading-rg --location eastus

# Create container
az container create \
  --resource-group trading-rg \
  --name trading-app \
  --image your-registry/auto-trader \
  --dns-name-label trading-unique \
  --ports 8000
```

---

## Production Checklist

### Security

- [ ] Change all default passwords
- [ ] Use environment variables for secrets
- [ ] Enable HTTPS/SSL
- [ ] Configure firewall
- [ ] Set up SSH key authentication
- [ ] Disable root login
- [ ] Enable automatic security updates
- [ ] Set up fail2ban
- [ ] Use database encryption at rest
- [ ] Implement API rate limiting

### Monitoring

- [ ] Set up application monitoring
- [ ] Configure log aggregation
- [ ] Set up alerting (email/SMS)
- [ ] Monitor disk space
- [ ] Monitor database performance
- [ ] Set up uptime monitoring
- [ ] Configure backup verification

### Backups

- [ ] Database daily backups
- [ ] Configuration file backups
- [ ] Log file rotation
- [ ] Test backup restoration
- [ ] Off-site backup storage

### Performance

- [ ] Configure database connection pooling
- [ ] Set up Redis for caching (optional)
- [ ] Enable gzip compression
- [ ] Optimize database queries
- [ ] Set up CDN (if serving static files)

### Reliability

- [ ] Configure automatic restarts
- [ ] Set up health checks
- [ ] Configure graceful shutdowns
- [ ] Test failover procedures
- [ ] Document recovery procedures

---

## Environment Variables for Production

```bash
# Application
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO

# Trading Mode
TRADING_MODE=paper  # Start with paper!
LIVE_TRADING_ENABLED=false

# Database (use strong password!)
DATABASE_URL=postgresql+asyncpg://trader:STRONG_PASSWORD@localhost:5432/auto_trader
DATABASE_POOL_SIZE=10

# Security (generate strong keys!)
SECRET_KEY=generate-strong-random-key-min-32-chars
ENCRYPTION_KEY=generate-fernet-key-here

# API Credentials
KITE_API_KEY=your_api_key
KITE_API_SECRET=your_api_secret
KITE_ACCESS_TOKEN=your_access_token
OPENAI_API_KEY=your_openai_key

# Monitoring
ENABLE_PROMETHEUS=true
ALERT_EMAIL=your-email@example.com
```

### Generate Strong Keys

```python
# Generate SECRET_KEY
import secrets
print(secrets.token_urlsafe(32))

# Generate ENCRYPTION_KEY
from cryptography.fernet import Fernet
print(Fernet.generate_key().decode())
```

---

## Monitoring & Maintenance

### Log Management

```bash
# View logs
sudo journalctl -u trading -f

# Rotate logs
sudo nano /etc/logrotate.d/trading
```

Add:
```
/opt/trading/app/logs/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 640 trading trading
    sharedscripts
}
```

### Database Maintenance

```sql
-- Weekly vacuum
VACUUM ANALYZE;

-- Check database size
SELECT pg_size_pretty(pg_database_size('auto_trader'));

-- Check table sizes
SELECT relname, pg_size_pretty(pg_relation_size(relid))
FROM pg_stat_user_tables
ORDER BY pg_relation_size(relid) DESC;
```

### Application Updates

```bash
cd /opt/trading/app
sudo -u trading git pull
sudo -u trading venv/bin/pip install -r requirements.txt
sudo systemctl restart trading
```

---

## Backup Strategy

### Database Backup

```bash
# Create backup script
sudo nano /opt/trading/backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/opt/trading/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql.gz"

# Create backup
pg_dump -U trader auto_trader | gzip > $BACKUP_FILE

# Keep only last 30 days
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +30 -delete

echo "Backup completed: $BACKUP_FILE"
```

```bash
# Make executable
sudo chmod +x /opt/trading/backup.sh

# Add to cron (daily at 2 AM)
sudo crontab -e
# Add: 0 2 * * * /opt/trading/backup.sh
```

### Restore from Backup

```bash
gunzip -c backup_file.sql.gz | psql -U trader auto_trader
```

---

## Troubleshooting

### Service Won't Start

```bash
# Check logs
sudo journalctl -u trading -n 50

# Check configuration
sudo -u trading /opt/trading/app/venv/bin/python -c "from app.config import settings; print(settings.dict())"

# Check database connection
sudo -u trading /opt/trading/app/venv/bin/python -c "from app.database import engine; print('OK')"
```

### High Memory Usage

```bash
# Check processes
htop

# Restart service
sudo systemctl restart trading

# Check for memory leaks
sudo -u trading /opt/trading/app/venv/bin/python -m memory_profiler app/main.py
```

### Database Connection Issues

```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check connections
sudo -u postgres psql -c "SELECT count(*) FROM pg_stat_activity;"

# Restart PostgreSQL
sudo systemctl restart postgresql
```

---

## Performance Tuning

### PostgreSQL Configuration

Edit `/etc/postgresql/14/main/postgresql.conf`:

```conf
# Memory
shared_buffers = 256MB
effective_cache_size = 1GB
work_mem = 16MB

# Connections
max_connections = 100

# Checkpoints
checkpoint_completion_target = 0.9
```

### Application Configuration

```bash
# .env adjustments
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10
```

---

## Switching to Live Trading

**⚠️ WARNING: Only after extensive testing!**

1. **Verify paper trading results** (minimum 2 weeks)
2. **Review all configuration**
3. **Start with minimal budget**
4. **Update environment**:

```bash
sudo -u trading nano /opt/trading/app/.env
# Set: TRADING_MODE=live
# Set: LIVE_TRADING_ENABLED=true
```

5. **Restart service**:
```bash
sudo systemctl restart trading
```

6. **Monitor actively** for first few trades

---

## Support Resources

- Application logs: `/opt/trading/app/logs/`
- System logs: `sudo journalctl -u trading`
- Database logs: `/var/log/postgresql/`
- Nginx logs: `/var/log/nginx/`

---

**Remember**: Start with paper trading in production too! Test thoroughly before enabling live trading.
