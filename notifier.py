import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import requests
from rich.console import Console
from rich.panel import Panel

console = Console()

class Notifier:
    def __init__(self, config):
        self.config = config

    def notify(self, product_name, message):
        """Dispara alertas para todos os canais habilitados."""
        if self.config["console"]["enabled"]:
            self._send_console(product_name, message)
        
        if self.config["telegram"]["enabled"]:
            self._send_telegram(product_name, message)
            
        if self.config["email"]["enabled"]:
            self._send_email(product_name, message)

    def _send_console(self, product_name, message):
        console.print(Panel(
            f"[bold cyan]{product_name}[/bold cyan]\n{message}",
            title="🔔 Alerta de Mudança",
            border_style="green"
        ))

    def _send_telegram(self, product_name, message):
        token = self.config["telegram"]["bot_token"]
        chat_id = self.config["telegram"]["chat_id"]
        text = f"🚨 *Alerta: {product_name}*\n{message}"
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        try:
            requests.post(url, data={"chat_id": chat_id, "text": text, "parse_mode": "Markdown"})
        except Exception as e:
            console.print(f"[bold red]Erro ao enviar Telegram:[/bold red] {e}")

    def _send_email(self, product_name, message):
        cfg = self.config["email"]
        msg = MIMEMultipart()
        msg['From'] = cfg['sender_email']
        msg['To'] = cfg['receiver_email']
        msg['Subject'] = f"Alerta de Preço: {product_name}"

        body = f"O produto {product_name} teve uma alteração:\n\n{message}"
        msg.attach(MIMEText(body, 'plain'))

        try:
            server = smtplib.SMTP(cfg['smtp_server'], cfg['smtp_port'])
            server.starttls()
            server.login(cfg['sender_email'], cfg['sender_password'])
            server.send_message(msg)
            server.quit()
        except Exception as e:
            console.print(f"[bold red]Erro ao enviar Email:[/bold red] {e}")
