whatsappGroup.py - WhatsApp Group Automation Tool
📋 Overview
A Python automation script that creates WhatsApp groups and adds participants from a CSV file using WhatsApp Web. Features human-like mouse movements and anti-detection measures to prevent blocking.

🚀 Features
✅ Automated WhatsApp group creation

✅ Add participants from CSV file

✅ Human-like mouse movements (Bezier curves)

✅ Anti-detection techniques

✅ Configurable participant limits

✅ Command-line interface with arguments

📁 Project Structure
text
whatsappAutomation-tools/
├── whatsappGroup.py        # Main script
├── unique_phones_with_names.csv  # Example CSV file
└── README.md              # This file
🛠️ Installation
1. Prerequisites
Python 3.8+

Chrome/Chromium browser

WhatsApp account (for QR code login)

2. Install Dependencies
bash
pip install playwright
playwright install chromium
📝 CSV File Format
Create a CSV file with phone numbers:

csv
phone,name
+201234567890,John Doe
01234567890,Jane Smith
+20 123 456 7890,Bob Wilson
Note: The script automatically formats phone numbers to international format.

💻 Usage
Basic Commands
bash
# Basic usage with default CSV
python whatsappGroup.py

# Specify CSV and group name
python whatsappGroup.py contacts.csv "My Group"

# With participant limit
python whatsappGroup.py contacts.csv "Business Group" --limit 50

# Using named arguments
python whatsappGroup.py --csv contacts.csv --name "Family" --limit 100 --stealth

# Enable stealth mode (recommended for large groups)
python whatsappGroup.py --csv contacts.csv --name "Test" --stealth
Command-line Arguments
Argument	Short	Description	Default
csv_file	-	CSV file path	./unique_phones_with_names.csv
group_name	-	Group name	"Chatgpt Business"
--limit	-l	Max participants	No limit
--name	-n	Group name (alt)	-
--csv	-c	CSV file path (alt)	-
--stealth	-s	Enable stealth mode	Disabled
🔒 Stealth Mode Features
When using --stealth flag:

✅ Realistic mouse movements (not straight lines)

✅ Random delays between actions

✅ Variable typing speeds

✅ Random scrolling

✅ Browser fingerprint masking

✅ Anti-bot detection scripts

⚠️ Important Notes
WhatsApp Limits
Maximum group size: 256 participants

Rate limiting: Adding too fast may trigger restrictions

Daily limits: Unknown, use cautiously

Safety Tips
Start small: Test with 5-10 contacts first

Use --stealth for large operations

Monitor console output for errors

Keep sessions under 30 minutes

Have phone verification ready if needed

🐛 Troubleshooting
Common Issues
QR code not working

Clear browser cookies

Use incognito mode in script

Ensure WhatsApp Web is not logged in elsewhere

Contacts not found

Verify phone format in CSV

Ensure contacts are in your WhatsApp

Try with country code (+20 for Egypt)

Script too slow

Remove --stealth flag

Reduce --delay value

Process fewer contacts

Browser detection

Always use --stealth flag

Take breaks between sessions

Use different IP if possible

📊 Example Workflow
bash
# 1. Prepare your CSV
# contacts.csv:
# phone
# +201234567890
# +201987654321

# 2. Run with stealth
python whatsappGroup.py contacts.csv "My Group" --stealth --limit 20

# 3. Scan QR code when prompted
# 4. Watch real-time progress
# 5. Group created automatically
📈 Progress Indicators
text
Processing 1: +201234567890 ...
   ✓ Added +201234567890 (1/20)
Processing 2: +201987654321 ...
   ✓ Added +201987654321 (2/20)

SUMMARY
========================================
Processed: 20
Added    : 18
Skipped  : 2
Limit    : 20
========================================

✅ Group 'My Group' created with 18 members!
⚡ Performance Tips
Small batches: Process 20-50 contacts at a time

Use delays: Minimum 0.5s between actions

Monitor logs: Check for "Skipped" contacts

Verify CSV: Clean phone numbers before processing

🚨 Warnings
DO NOT use for spam or unauthorized groups

DO NOT add people without consent

DO NOT violate WhatsApp Terms of Service

ALWAYS backup your data before automation

🔧 Technical Details
Phone Number Processing
The script automatically formats:

01234567890 → +201234567890

1234567890 → +201234567890

+20 123 456 7890 → +201234567890

Anti-Detection Methods
JavaScript injection to hide automation

Realistic viewport (1366×768)

Human typing patterns (40-100ms per char)

Random mouse trajectories

Natural pause patterns
