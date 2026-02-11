# 🚀 Getting Started - Cisco Auditor Pro v6.0

## 5-Minute Quick Start

### Step 1: Install Dependencies

```bash
# Using pip
pip install -r requirements.txt

# Or using poetry (if preferred)
poetry install
```

### Step 2: Configure Target

Edit `config/settings.yaml`:

```yaml
target:
  url: "https://YOUR_PORTAL_URL:8005/index.php?zone=site_cisco"
  success_keywords: ["logout", "welcome"]
```

### Step 3: Create Wordlist

Create `wordlist.txt` (one code per line, exactly 11 characters):

```
EcU8zAPDaw6
A1b2C3d4E5f
6Tyjpyw64zt
Djelfa2025X
123456789__
```

### Step 4: Run Audit

```bash
python main.py
```

### Step 5: Check Results

Reports are saved in `reports/` directory:
- `audit_YYYYMMDD_HHMMSS.json` - Machine-readable
- `audit_YYYYMMDD_HHMMSS.html` - Human-readable

---

## 📋 Understanding the Workflow

```
┌─────────────────────────────────────────────────────────┐
│ Cisco Auditor Pro Architecture                          │
└─────────────────────────────────────────────────────────┘

1. CONFIGURATION LOAD
   ↓
   Reads config/settings.yaml
   Validates all parameters with Pydantic
   
2. WORDLIST VALIDATION
   ↓
   Loads wordlist.txt
   Filters codes (11 chars only)
   Counts total: N codes
   
3. TOKEN EXTRACTION
   ↓
   GET to target portal
   Parses hidden form fields
   Stores CSRF tokens
   
4. BASELINE CALIBRATION
   ↓
   Sends invalid code
   Records response fingerprint
   Sets detection baseline
   
5. WORKER POOL
   ↓
   Creates 10 async workers (configurable)
   Distributes codes to queue
   Workers process concurrently
   
6. REQUEST CYCLE (per worker)
   ├─ Apply Jitter (random delay)
   ├─ Rotate User-Agent
   ├─ Send POST with code + tokens
   ├─ Get response
   │
   7. ANALYSIS
   ├─ Check for keywords
   ├─ Compare with baseline
   ├─ Calculate anomaly score
   └─ Return result
   
8. AGGREGATION
   ↓
   Collect all results
   Calculate statistics
   
9. REPORTING
   ↓
   Generate JSON report
   Generate HTML report
   Save to reports/
```

---

## 🔧 Common Configuration Scenarios

### Scenario 1: Home/Test Environment (Safe)

Perfect for testing without detection concerns:

```yaml
performance:
  max_concurrent: 50      # Fast!
  timeout: 3
stealth:
  enable_jitter: false    # No delays
  rotate_user_agent: false
```

**Speed**: Very Fast (50+ req/sec)  
**Detection Risk**: High (only for testing!)

---

### Scenario 2: University Network (Balanced)

Good balance between speed and stealth:

```yaml
performance:
  max_concurrent: 10
  timeout: 5
stealth:
  enable_jitter: true
  jitter_range: [0.5, 1.5]
  rotate_user_agent: true
```

**Speed**: Fast (10-20 req/sec)  
**Detection Risk**: Low

---

### Scenario 3: Highly Protected Network (Stealth)

For networks with strong security monitoring:

```yaml
performance:
  max_concurrent: 3       # Slow but safe
  timeout: 10
stealth:
  enable_jitter: true
  jitter_range: [2.0, 5.0]  # Long delays
  rotate_user_agent: true
```

**Speed**: Slow (1-3 req/sec)  
**Detection Risk**: Very Low

---

## 📊 Monitoring Progress

### Real-Time Console Output

```
✅ [SUCCESS] EcU8zAPDaw6 | Keyword detected: 'logout'
[~] Progress: 10 probes sent
[~] Progress: 20 probes sent
⚠️  [ANOMALY] A1b2C3d4E5f | Content length +15.3%
```

### Statistics During Run

The engine tracks:
- Total probes sent
- Successful authentications
- Anomalies detected
- Failed attempts
- Network errors

---

## 📁 File Organization

```
cisco_auditor/
├── wordlist.txt              ← Your input codes here
├── config/
│   └── settings.yaml         ← Your settings here
├── reports/                  ← Output goes here
│   ├── audit_20240210_112350.json
│   └── audit_20240210_112350.html
└── src/                      ← Don't modify
    ├── config.py
    ├── network.py
    ├── analyzer.py
    ├── engine.py
    └── reporter.py
```

---

## ⚡ Performance Tips

### ✅ DO
- Use `max_concurrent: 10-20` on well-connected networks
- Enable `jitter` for operational security
- Rotate `User-Agent` headers
- Run multiple workers concurrently

### ❌ DON'T
- Don't set `max_concurrent > 50` (triggers rate limiting)
- Don't disable `response_timeout` entirely
- Don't use the same URL twice simultaneously
- Don't share credentials in code (use config files)

---

## 🐛 Troubleshooting

### Q: "Connection refused"
**A**: 
- Verify target URL is correct
- Check network connectivity
- Try the URL in browser first

### Q: "No valid codes found"
**A**:
- Verify codes are exactly 11 characters
- Check `success_keywords` in config
- Try manually testing one code in browser

### Q: "Too many requests / Rate limited"
**A**:
- Reduce `max_concurrent` to 5
- Increase `jitter_range` to [1.0, 3.0]
- Enable longer delays between requests

### Q: "SSL certificate verification failed"
**A**:
- This is normal for university portals
- `ssl_verification: false` is already set

### Q: "Memory usage high"
**A**:
- Reduce `max_concurrent` workers
- Use smaller wordlists (test first)
- Run multiple smaller audits instead

---

## 🎓 Learning Resources

### Module-by-Module Breakdown

#### 1. `config.py` - Configuration Management
- Demonstrates Pydantic data validation
- Type-safe configuration loading
- YAML parsing with error handling

#### 2. `network.py` - Async HTTP Client
- Shows AsyncIO + aiohttp patterns
- Context managers for resource cleanup
- HTML parsing with Selectolax
- Header rotation and jitter

#### 3. `analyzer.py` - Fingerprinting
- Baseline response comparison
- Anomaly detection algorithms
- Statistical analysis patterns

#### 4. `engine.py` - Orchestration
- AsyncIO task management
- Worker pool pattern
- Queue-based work distribution

#### 5. `reporter.py` - Output Generation
- JSON report generation
- HTML template rendering
- Statistical summaries

---

## 🔐 Security Best Practices

> ⚠️ This tool is for authorized testing ONLY

1. **Get Permission First**
   - Always have written authorization
   - Document your testing scope
   - Follow responsible disclosure

2. **Protect Results**
   - Store reports securely
   - Don't share valid credentials
   - Delete test data after use

3. **Network Safety**
   - Don't run against production systems
   - Use separate test environments
   - Monitor for security alerts

4. **Ethical Considerations**
   - Don't attempt unauthorized access
   - Respect system resource limits
   - Report vulnerabilities responsibly

---

## 📈 Next Steps

1. ✅ Install dependencies
2. ✅ Configure target URL
3. ✅ Prepare wordlist
4. ✅ Run first audit: `python main.py`
5. ✅ Review generated reports
6. ✅ Analyze results
7. ✅ Adjust config for better results
8. ✅ Run subsequent audits

---

## 📞 Help & Support

- Check `README.md` for full documentation
- Review `config/ADVANCED_CONFIG.yaml` for tuning
- See `examples.py` for programmatic usage
- Enable DEBUG logging: `level: "DEBUG"` in config

---

**Ready? Start with:** `python main.py`

🚀 Happy auditing!
