import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from rich.console import Console

console = Console()

class ProductScraper:
    def __init__(self):
        self._chrome_options = Options()
        self._chrome_options.add_argument("--headless")
        self._chrome_options.add_argument("--no-sandbox")
        self._chrome_options.add_argument("--disable-dev-shm-usage")
        self._chrome_options.add_argument("--window-size=1920,1080")
        self._chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36")
        self._chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self._chrome_options.add_experimental_option('useAutomationExtension', False)

    def scrape(self, product_config):
        """Decide entre Selenium ou Requests baseado na config."""
        if product_config.get("use_selenium", False):
            return self._scrape_with_selenium(product_config)
        else:
            return self._scrape_with_requests(product_config)

    def _scrape_with_selenium(self, cfg):
        driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=self._chrome_options)
        # Esconder que é um bot
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        try:
            driver.get(cfg["url"])
            wait = WebDriverWait(driver, 15)
            
            data = {}
            for key, selector in cfg["selectors"].items():
                # Suporta um seletor único ou uma lista de seletores (fallback)
                selectors = [selector] if isinstance(selector, str) else selector
                found = False
                
                for s in selectors:
                    try:
                        element = wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, s)))
                        text = element.text.strip()
                        if text:
                            data[key] = text
                            found = True
                            break
                    except:
                        continue
                
                if not found:
                    data[key] = "Erro/Bloqueado"
                    
            return data
        finally:
            driver.quit()

    def _scrape_with_requests(self, cfg):
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
        try:
            response = requests.get(cfg["url"], headers=headers, timeout=10)
            response.raise_for_status()
            
            # Nota: Isso assume que o seletor para requests pode ser um campo JSON ou texto simples.
            # Para simplificar, vamos retornar o status ou texto se for HTML simples.
            # Se for uma API, o usuário precisaria implementar o parse.
            return {"status_code": response.status_code, "content_preview": response.text[:100]}
        except Exception as e:
            return {"error": str(e)}
