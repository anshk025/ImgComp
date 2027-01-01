# ImgComp

A Telegram bot for compressing JPEG, PNG and PDF documents and converting PNG images to PDF.

## Run locally

Install Python 3.11 or later and the Ghostscript command-line program (`gs`) for PDF compression. From the project directory, run these commands in Bash.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
read -rsp "Telegram bot token: " TELEGRAM_BOT_TOKEN
echo
export TELEGRAM_BOT_TOKEN
python main.py
```

Get a token from [BotFather](https://t.me/BotFather). For a hosted bot, set `TELEGRAM_BOT_TOKEN` in the service's secret settings. Both entry points read it from the environment. They do not load a .env file automatically.

Send the bot a file as a **document**, then choose **Compress** or, for a PNG, **Convert**. Use `/cancel` to stop a pending operation.
