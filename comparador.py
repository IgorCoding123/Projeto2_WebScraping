import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt
from rich.progress import Progress

console = Console()

class PriceComparator:
    def __init__(self):
        self.options = Options()
        self.options.add_argument("--headless")
        self.options.add_argument("--window-size=1920,1080")
        self.options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")

    def search_mercadolivre(self, product_name):
        # Usamos uma busca mais genérica e ordenamos por preço
        url = f"https://lista.mercadolivre.com.br/{product_name.replace(' ', '-')}_OrderId_PRICE_ASC" 
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=self.options)
        
        results = []
        try:
            driver.get(url)
            time.sleep(3) # Tempo extra para carregar o novo layout
            
            # Tenta encontrar os itens pelo layout novo (Polycard) ou pelo antigo
            items = driver.find_elements(By.CSS_SELECTOR, ".poly-card, .ui-search-result__wrapper")[:10]
            
            for item in items:
                try:
                    # Tenta seletores do layout novo e cai no antigo se falhar
                    selectors = {
                        "title": [".poly-component__title", ".ui-search-item__title"],
                        "link": [".poly-component__title", ".ui-search-link"],
                        "price": [".poly-price__current .andes-money-amount__fraction", ".ui-search-price__second-line .andes-money-amount__fraction"]
                    }
                    
                    data = {}
                    for key, paths in selectors.items():
                        for path in paths:
                            try:
                                el = item.find_element(By.CSS_SELECTOR, path)
                                if key == "link":
                                    data[key] = el.get_attribute("href")
                                else:
                                    data[key] = el.text.strip()
                                if data[key]: break
                            except: continue

                    if "title" in data and "price" in data:
                        # Adiciona o símbolo da moeda se faltar
                        price_str = data["price"] if "R$" in data["price"] else f"R$ {data['price']}"
                        results.append({"title": data["title"], "price": price_str, "link": data.get("link", "#")})
                except Exception:
                    continue
            
            return results
        finally:
            driver.quit()

def run():
    console.clear()
    console.print("[bold green]🛒 Comparador de Preços Relâmpago[/bold green]", style="bold white on blue", justify="center")
    
    product = Prompt.ask("\n🔍 Qual produto você deseja buscar?")
    
    with Progress() as progress:
        task = progress.add_task("[cyan]Vasculhando a web por melhores preços...", total=100)
        comparator = PriceComparator()
        progress.update(task, advance=50)
        results = comparator.search_mercadolivre(product)
        progress.update(task, advance=50)

    if not results:
        console.print("[red]❌ Nenhum resultado encontrado. Tente outro nome.[/red]")
        return

    # Exibe os resultados em uma tabela elegante
    table = Table(title=f"Resultados para: [bold cyan]{product}[/bold cyan]")
    table.add_column("Rank", style="dim", width=6)
    table.add_column("Produto", style="white")
    table.add_column("Preço", style="bold green")
    table.add_column("Link (Clique para abrir)", style="blue", no_wrap=False)

    for i, item in enumerate(results, 1):
        # Criamos o link no formato [link=URL]Texto[/link] que o Rich entende
        # Se o terminal suportar, o link fica clicável. 
        full_link = item['link']
        table.add_row(
            str(i), 
            item['title'], 
            item['price'], 
            f"[bold blue][link={full_link}]Clique aqui para abrir[/link][/bold blue]"
        )

    console.print(table)
    console.print("\n[dim]Nota: No Windows Terminal ou VS Code, segure [bold]Ctrl + Clique[/bold] no link para abrir.[/dim]")

if __name__ == "__main__":
    run()
