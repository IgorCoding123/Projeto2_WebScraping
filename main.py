import json
import time
import os
from scraper import ProductScraper
from notifier import Notifier
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

console = Console()

class MonitorApp:
    def __init__(self, config_path="config.json"):
        self.config_path = config_path
        self.config = self._load_config()
        self.scraper = ProductScraper()
        self.notifier = Notifier(self.config["notifications"])
        self.history = {}

    def _load_config(self):
        if not os.path.exists(self.config_path):
            default_config = {
                "check_interval_seconds": 300,
                "notifications": {
                    "console": {"enabled": True},
                    "telegram": {"enabled": False, "bot_token": "", "chat_id": ""},
                    "email": {"enabled": False, "smtp_server": "smtp.gmail.com", "smtp_port": 587, "sender_email": "", "sender_password": "", "receiver_email": ""}
                },
                "products": []
            }
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=4)
            return default_config
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def _save_config(self):
        with open(self.config_path, 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=4)

    def setup_wizard(self):
        """Menu interativo para adicionar produtos ou configurar alertas."""
        console.print(Panel("[bold yellow]Menu de Configuração Rápida[/bold yellow]", border_style="yellow"))
        
        while True:
            action = Prompt.ask(
                "O que deseja fazer?",
                choices=["Adicionar Produto", "Configurar Notificações", "Iniciar Monitor", "Sair"],
                default="Iniciar Monitor"
            )

            if action == "Adicionar Produto":
                name = Prompt.ask("Nome do produto")
                url = Prompt.ask("URL do produto")
                price_selector = Prompt.ask("Seletor CSS do Preço", default=".a-price-whole")
                stock_selector = Prompt.ask("Seletor CSS do Estoque", default="#availability")
                
                self.config["products"].append({
                    "name": name,
                    "url": url,
                    "use_selenium": True,
                    "selectors": {"price": price_selector, "stock": stock_selector}
                })
                self._save_config()
                console.print("[green]✅ Produto adicionado com sucesso![/green]")

            elif action == "Configurar Notificações":
                option = Prompt.ask("Qual canal?", choices=["Telegram", "Email", "Voltar"], default="Voltar")
                if option == "Telegram":
                    self.config["notifications"]["telegram"]["enabled"] = Confirm.ask("Ativar Telegram?")
                    if self.config["notifications"]["telegram"]["enabled"]:
                        self.config["notifications"]["telegram"]["bot_token"] = Prompt.ask("Token do Bot")
                        self.config["notifications"]["telegram"]["chat_id"] = Prompt.ask("Chat ID")
                elif option == "Email":
                    self.config["notifications"]["email"]["enabled"] = Confirm.ask("Ativar Email?")
                    if self.config["notifications"]["email"]["enabled"]:
                        self.config["notifications"]["email"]["sender_email"] = Prompt.ask("Seu Email")
                        self.config["notifications"]["email"]["sender_password"] = Prompt.ask("Senha de App", password=True)
                        self.config["notifications"]["email"]["receiver_email"] = Prompt.ask("Email de Destino")
                self._save_config()
                console.print("[green]✅ Notificações atualizadas![/green]")

            elif action == "Iniciar Monitor":
                if not self.config["products"]:
                    console.print("[red]❌ Nenhum produto cadastrado! Adicione um antes de iniciar.[/red]")
                    continue
                break
            
            elif action == "Sair":
                exit()

    def generate_status_table(self):
        table = Table(title="[bold blue]Monitor de Produtos Ativo[/bold blue]")
        table.add_column("Produto", style="cyan")
        table.add_column("Último Preço", style="green")
        table.add_column("Estoque", style="magenta")
        table.add_column("Última Verificação", style="yellow")

        for product in self.config["products"]:
            name = product["name"]
            state = self.history.get(name, {"price": "-", "stock": "-", "time": "-"})
            table.add_row(name, state["price"], state["stock"], state["time"])
        
        return table

    def run(self):
        self.setup_wizard()
        console.clear()
        console.print("[bold green]Iniciando Monitor de Produtos...[/bold green]\n")
        
        while True:
            for product in self.config["products"]:
                name = product["name"]
                console.print(f"🔍 Verificando [bold yellow]{name}[/bold yellow]...")
                
                new_data = self.scraper.scrape(product)
                
                if name in self.history:
                    old_data = self.history[name]
                    changes = []
                    
                    if new_data.get("price") != old_data["price"]:
                        changes.append(f"Preço mudou de {old_data['price']} para {new_data.get('price')}")
                    
                    if new_data.get("stock") != old_data["stock"]:
                        changes.append(f"Estoque mudou de {old_data['stock']} para {new_data.get('stock')}")
                    
                    if changes:
                        self.notifier.notify(name, "\n".join(changes))

                self.history[name] = {
                    "price": new_data.get("price", "N/A"),
                    "stock": new_data.get("stock", "N/A"),
                    "time": time.strftime("%H:%M:%S")
                }

            console.print(self.generate_status_table())
            
            interval = self.config.get("check_interval_seconds", 300)
            console.print(f"\n[dim]Aguardando {interval}s para a próxima verificação...[/dim]")
            time.sleep(interval)

if __name__ == "__main__":
    app = MonitorApp()
    try:
        app.run()
    except KeyboardInterrupt:
        console.print("\n[bold red]Monitor encerrado pelo usuário.[/bold red]")
