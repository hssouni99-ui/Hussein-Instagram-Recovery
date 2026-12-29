Hussein Instagram Recovery - starter bot

1) Install Python 3.10+.
2) Install dependencies: pip install -r requirements.txt
3) Set environment variable BOT_TOKEN to your NEW Telegram bot token.
   Do not send the token to anyone or commit it to GitHub.
4) Run: python bot.py

Commands:
 /start, /help, /check, /appeal

Important:
- /check performs a limited public-page HTTP check only. Instagram may block or
  limit automated requests. It cannot determine an account's true disabled/ban
  status, and results are not official.
- /appeal creates a draft for the user to submit through Instagram's official
  process. It does not submit appeals or bypass Meta enforcement.
- Never request Instagram passwords, 2FA codes, or recovery codes.
