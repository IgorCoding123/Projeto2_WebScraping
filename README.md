# 🛒 Comparador de Preços Global - Web Scraping com Python

Fala galera! Beleza? 👋

Este aqui é o meu segundo projeto da jornada de Web Scraping. A ideia inicial era só monitorar um link fixo, mas eu percebi que seria muito mais útil ter uma ferramenta onde eu pudesse simplesmente digitar o nome de qualquer produto e ela me devolvesse os 10 melhores preços da internet na hora.

## 🧠 O que eu aprendi nesse projeto:

*   **Selenium Stealth**: Enfrentei o desafio de sites que bloqueiam robôs (tipo a Amazon) e aprendi a configurar o navegador para parecer um usuário real.
*   **Pivot de Ideia**: Mudei o rumo do projeto no meio do caminho para criar algo focado em busca global, integrando resultados do Mercado Livre para ganhar velocidade.
*   **Interface no Terminal**: Usei a biblioteca `Rich` para deixar o terminal bonitão, com tabela colorida, barra de progresso e links clicáveis.

## 🛠️ Tecnologias que usei:

*   **Python**: A base de tudo.
*   **Selenium**: Para navegar e extrair dados de sites dinâmicos.
*   **Webdriver-Manager**: Para não ter que ficar baixando driver do Chrome na mão.
*   **Rich**: Para a interface visual (as tabelas e progress bars).

## 🚀 Como testar no seu PC:

1. Clone o repositório:
   ```bash
   git clone https://github.com/IgorCoding123/Projeto2_WebScraping.git
   ```
2. Instale as bibliotecas:
   ```bash
   pip install -r requirements.txt
   ```
3. Rode o comparador:
   ```bash
   python comparador.py
   ```

## 📈 Próximos passos:
Quem sabe no futuro eu não adiciono outros sites como Magalu ou Shopee? Mas por enquanto, o buscador via ML já tá quebrando um galhão!

---
*Projeto feito para estudos de automação e scraping.* 🚀
