# Python Learning Path: 8 Complete Projects

A comprehensive, hands-on guide to mastering Python from local scripts to cloud architecture.

## Quick Start

```bash
# Clone or navigate to this repository
cd project-learning

# Start with Phase 1, Project 1
cd phase1-local-python/01-budget-tracker
python budget_tracker.py
```

## Project Structure

```
project-learning/
├── MASTER_GUIDE.md              ← Start here! Complete guide
│
├── phase1-local-python/         ← 4 local Python projects
│   ├── 01-budget-tracker/       ⭐ Easy: JSON persistence
│   ├── 02-file-cleaner/         ⭐⭐ Medium: Event-driven automation
│   ├── 03-weather-app/          ⭐ Easy: API integration
│   └── 04-csv-report-bot/       ⭐⭐ Medium: Data analysis with Pandas
│
└── phase2-hybrid-cloud/         ← 4 cloud/hybrid projects
    ├── 05-notes-app/            ⭐⭐⭐ Harder: GUI + DynamoDB
    ├── 06-job-scraper/          ⭐⭐⭐⭐ Advanced: Lambda + Web scraping
    ├── 07-mail-notifier/        ⭐⭐⭐ Harder: AWS SES integration
    └── 08-url-shortener/        ⭐⭐⭐⭐ Advanced: Public REST API
```

## What's Included

Each project contains:
- ✅ Complete, working code
- ✅ `requirements.txt` for dependencies
- ✅ Comprehensive README with setup instructions
- ✅ Challenges to extend your learning
- ✅ Troubleshooting guides

## Learning Path

### Phase 1: Local Python (2-4 weeks)
Master Python fundamentals through practical projects.

| Project | Time | Key Skills |
|---------|------|------------|
| Budget Tracker | 3-4 hours | File I/O, JSON, CRUD |
| File Cleaner | 4-5 hours | OS operations, Events |
| Weather App | 3-4 hours | REST APIs, Environment variables |
| CSV Report Bot | 4-6 hours | Pandas, Data analysis |

### Phase 2: Cloud & Hybrid (3-5 weeks)
Build real-world cloud applications with AWS.

| Project | Time | Key Skills |
|---------|------|------------|
| Notes App | 5-6 hours | Tkinter GUI, DynamoDB |
| Job Scraper | 6-8 hours | Lambda, Web scraping, EventBridge |
| Mail Notifier | 4-5 hours | SES, Email formatting |
| URL Shortener | 5-7 hours | Function URLs, HTTP redirects |

## Prerequisites

### Phase 1
- Python 3.8+ installed
- Basic programming knowledge
- Text editor or IDE

### Phase 2 (Cloud Projects)
- AWS account (free tier available)
- AWS CLI installed and configured
- Everything from Phase 1

## Quick Setup

### For Phase 1 Projects
```bash
cd phase1-local-python/01-budget-tracker
pip install -r requirements.txt
python budget_tracker.py
```

### For Phase 2 Projects
```bash
# Configure AWS first
aws configure

# Then deploy any project
cd phase2-hybrid-cloud/06-job-scraper
chmod +x deploy.sh
./deploy.sh
```

## Documentation

- **[MASTER_GUIDE.md](MASTER_GUIDE.md)** - Complete learning guide (READ THIS FIRST!)
- **Project READMEs** - Detailed instructions for each project
- **Code Comments** - Inline explanations in every file

## Features

### Phase 1 Projects

#### 1. Budget Tracker
- Track expenses by category
- JSON data persistence
- View spending summaries
- Generate category reports

#### 2. File Cleaner
- Automatic file organization by extension
- Real-time folder monitoring
- Duplicate filename handling
- Background process operation

#### 3. Weather App
- Live weather data from OpenWeatherMap
- Multiple city comparison
- Secure API key management
- Error handling and retries

#### 4. CSV Report Bot
- CSV/Excel file analysis
- Sales summaries and groupings
- Automated report generation
- Date-based filtering

### Phase 2 Projects

#### 5. Notes App
- Desktop GUI with Tkinter
- Cloud storage in DynamoDB
- CRUD operations
- Cross-device sync

#### 6. Job Scraper
- Serverless web scraping
- Keyword filtering
- Scheduled daily runs
- DynamoDB storage

#### 7. Mail Notifier
- HTML and plain text emails
- AWS SES integration
- Job alert formatting
- Service integration

#### 8. URL Shortener
- Public HTTPS API
- Custom short IDs
- Click tracking
- 301 redirects

## Cost Information

### Phase 1
**Cost: $0** - All projects run locally

### Phase 2 (AWS)
**Monthly Cost: $0** (under free tier)
- Lambda: 1M requests free
- DynamoDB: 25 GB storage free
- SES: 62,000 emails free

Even after free tier expires: **<$1/month** with typical hobby usage

## What You'll Learn

### Programming Concepts
- File I/O and data persistence
- JSON and CSV handling
- Error handling and logging
- Event-driven programming
- API consumption
- Web scraping

### Python Libraries
- `json`, `os`, `shutil` (standard library)
- `requests` (HTTP requests)
- `pandas` (data analysis)
- `tkinter` (GUI)
- `beautifulsoup4` (web scraping)
- `boto3` (AWS SDK)

### AWS Services
- Lambda (serverless functions)
- DynamoDB (NoSQL database)
- SES (email service)
- EventBridge (scheduling)
- Function URLs (public APIs)
- IAM (permissions)

### Professional Skills
- Environment variable management
- Deployment automation
- REST API design
- HTTP status codes
- Cloud architecture
- Cost optimization

## Recommended Learning Order

### For Beginners
1. Budget Tracker → Weather App → CSV Report Bot → File Cleaner
2. Then tackle Phase 2 projects in order

### For Those with Python Experience
1. File Cleaner → CSV Report Bot
2. Jump straight to Phase 2 projects

### For Career-Focused
Focus on Phase 2 (cloud projects) as they demonstrate production-ready skills.

## Common Issues & Solutions

### "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

### "NoCredentialsError" (AWS)
```bash
aws configure
```

### "FileNotFoundError"
Check you're in the correct directory with `pwd`

### More Help
See the **Common Pitfalls** section in MASTER_GUIDE.md

## Portfolio Showcase

These projects are perfect for:
- GitHub portfolio
- Resume projects section
- Technical interviews
- Freelance work samples

## Next Steps

After completing these projects:

1. **Add to Portfolio**
   - Push to GitHub
   - Write detailed README files
   - Add screenshots/demos

2. **Extend Projects**
   - Try the "Challenges" in each README
   - Combine multiple projects
   - Add new features

3. **Build Original Projects**
   - Apply learned concepts to your own ideas
   - Solve real problems you face
   - Share with the community

4. **Continue Learning**
   - Web frameworks (Flask, Django)
   - Frontend (React, Vue)
   - DevOps (Docker, Kubernetes)
   - Certifications (AWS, Python)

## Resources

- **AWS Free Tier**: https://aws.amazon.com/free
- **Python Documentation**: https://docs.python.org/3/
- **AWS Documentation**: https://docs.aws.amazon.com/
- **Real Python**: https://realpython.com/
- **r/learnpython**: https://reddit.com/r/learnpython

## Support

- **Issues?** Check project README troubleshooting sections
- **Questions?** See MASTER_GUIDE.md for detailed explanations
- **Stuck?** Google the error message or ask on Stack Overflow

## Time Commitment

- **Phase 1**: 2-4 weeks (1-2 hours/day)
- **Phase 2**: 3-5 weeks (1-2 hours/day)
- **Total**: 5-9 weeks to complete all projects

But remember: **Learn at your own pace!** Some people finish faster, some slower. What matters is understanding, not speed.

## License

Educational use - feel free to use, modify, and build upon these projects.

---

## Ready to Start?

1. Read [MASTER_GUIDE.md](MASTER_GUIDE.md) for the complete overview
2. Navigate to `phase1-local-python/01-budget-tracker/`
3. Open the README and start building!

**Remember:** Every expert was once a beginner. You've got this! 🚀
