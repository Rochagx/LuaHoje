import google.generativeai as genai
import schedule
import time
from bs4 import BeautifulSoup
from datetime import datetime
import locale
import random
import re
import requests
import os

# Configurar a localização para português do Brasil
locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')

# Chave da API do Google (Gemini), lida do ambiente
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise SystemExit("Defina a variável de ambiente GEMINI_API_KEY (veja o README).")
genai.configure(api_key=GEMINI_API_KEY)

# Escolha um modelo
model = genai.GenerativeModel('gemini-pro')

def generate_moon_article():
    prompt = """
    Escreva um artigo detalhado sobre um fato interessante ou notícia recente relacionada à lua. O artigo deve incluir:
    1. Um título atraente
    2. Uma introdução que capte a atenção do leitor (para ser usada como destaque)
    3. Dois parágrafos de conteúdo principal
    4. Cinco destaques da missão ou do tópico em questão (liste cada destaque em uma linha separada)
    5. Dois parágrafos adicionais de conteúdo
    6. Um destaque final importante
    7. Um parágrafo de conclusão
    O artigo deve ter aproximadamente 400 palavras no total. Não use marcações como "Parágrafo 1:", "Destaque:", etc. Apenas escreva o conteúdo diretamente. Não use asteriscos ou qualquer outra formatação especial para destacar texto. Certifique-se de que cada seção esteja completa e não seja cortada no meio.
    """
    response = model.generate_content(prompt)
    content = response.text.replace('*', '')
    
    # Dividir o conteúdo em seções
    sections = content.split('\n\n')
    
    # Garantir que temos pelo menos 8 seções (título + 7 seções de conteúdo)
    while len(sections) < 8:
        sections.append("")  # Adicionar seções vazias se necessário
    
    # Garantir que a seção de destaques tenha 5 itens
    destaques_section = sections[4].split('\n')
    while len(destaques_section) < 5:
        destaques_section.append("")  # Adicionar destaques vazios se necessário
    sections[4] = '\n'.join(destaques_section)
    
    # Reconstruir o conteúdo
    return '\n\n'.join(sections)

def process_content(content):
    # Lista expandida de palavras-chave relacionadas à astronomia e exploração espacial
    keywords = [
        'Lua', 'NASA', 'missão', 'exploração', 'astronautas', 'descoberta', 'tecnologia', 'ciência',
        'espaço', 'galáxia', 'planeta', 'estrela', 'cosmos', 'universo', 'satélite', 'foguete',
        'órbita', 'gravidade', 'telescópio', 'sonda', 'Artemis', 'Apollo', 'cratera', 'eclipse',
        'meteorito', 'asteroide', 'cometa', 'nebulosa', 'Via Láctea', 'buraco negro', 'exoplaneta'
    ]
    
    # Cria um padrão regex que corresponde a qualquer palavra-chave, ignorando maiúsculas/minúsculas
    pattern = r'\b(' + '|'.join(re.escape(kw) for kw in keywords) + r')\b'
    
    # Substitui as palavras-chave encontradas com a versão envolta em span
    def replace_keyword(match):
        return f'<span class="key-point">{match.group(1)}</span>'
    
    content = re.sub(pattern, replace_keyword, content, flags=re.IGNORECASE)
    
    return content

def get_image_url(topic):
    # Lista de termos de busca relacionados à astronomia, lua, sistema solar e NASA
    astronomy_terms = [
        'moon', 'lunar', 'space', 'astronomy', 'planet', 'solar system', 'NASA',
        'galaxy', 'stars', 'cosmos', 'telescope', 'rocket', 'astronaut', 'satellite'
    ]
    
    # Seleciona aleatoriamente dois termos da lista de astronomia
    random_terms = random.sample(astronomy_terms, 2)
    
    # Combina o tópico do artigo com os termos de astronomia
    query = f"{topic},{','.join(random_terms)}"
    
    unsplash_access_key = os.environ.get('UNSPLASH_ACCESS_KEY')
    search_url = f"https://api.unsplash.com/photos/random?query={query}&client_id={unsplash_access_key}&orientation=landscape"
    
    response = requests.get(search_url)
    if response.status_code == 200:
        data = response.json()
        return data['urls']['regular']
    else:
        # Fallback para uma busca genérica de astronomia se a busca específica falhar
        fallback_query = ','.join(random.sample(astronomy_terms, 3))
        return f"https://source.unsplash.com/random/800x400/?{fallback_query}"

def update_blog():
    # Gerar novo artigo
    article_content = generate_moon_article()
    
    # Ler o arquivo HTML existente
    with open('blog.html', 'r', encoding='utf-8') as file:
        soup = BeautifulSoup(file, 'html.parser')
    
    # Criar novo artigo
    new_article = soup.new_tag('article', **{'class': 'blog-post'})
    
    # Processar o conteúdo do artigo
    sections = article_content.split('\n\n')
    title = sections[0].strip()
    
    # Adicionar imagem relacionada ao tema
    img_url = get_image_url(title)
    img = soup.new_tag('img', src=img_url, **{'class': 'blog-post-image', 'alt': 'Imagem relacionada ao artigo'})
    new_article.append(img)
    
    # Adicionar título
    h2 = soup.new_tag('h2')
    h2.string = title
    new_article.append(h2)
    
    # Adicionar data
    date = soup.new_tag('div', **{'class': 'date'})
    date.string = f"Publicado em {datetime.now().strftime('%d de %B de %Y')}"
    new_article.append(date)
    
    # Adicionar conteúdo
    content_div = soup.new_tag('div', **{'class': 'content'})
    
    # Adicionar destaque inicial
    if len(sections) > 1 and sections[1].strip():
        highlight = soup.new_tag('div', **{'class': 'highlight'})
        highlight.append(BeautifulSoup(process_content(sections[1]), 'html.parser'))
        content_div.append(highlight)
    
    # Adicionar parágrafos principais
    for i in range(2, 4):
        if i < len(sections) and sections[i].strip():
            p = soup.new_tag('p')
            p.append(BeautifulSoup(process_content(sections[i]), 'html.parser'))
            content_div.append(p)
    
    # Adicionar destaques da missão
    if len(sections) > 4 and sections[4].strip():
        h3 = soup.new_tag('h3')
        h3.string = "Destaques da Missão:"
        content_div.append(h3)
        
        timeline = soup.new_tag('div', **{'class': 'timeline'})
        for item in sections[4].split('\n'):
            if item.strip():
                timeline_item = soup.new_tag('div', **{'class': 'timeline-item'})
                timeline_item.append(BeautifulSoup(process_content(item), 'html.parser'))
                timeline.append(timeline_item)
        content_div.append(timeline)
    
    # Adicionar parágrafos adicionais
    for i in range(5, 7):
        if i < len(sections) and sections[i].strip():
            p = soup.new_tag('p')
            p.append(BeautifulSoup(process_content(sections[i]), 'html.parser'))
            content_div.append(p)
    
    # Adicionar destaque final
    if len(sections) > 7 and sections[7].strip():
        highlight = soup.new_tag('div', **{'class': 'highlight'})
        highlight.append(BeautifulSoup(process_content(sections[7]), 'html.parser'))
        content_div.append(highlight)
    
    # Adicionar conclusão
    if len(sections) > 8 and sections[8].strip():
        p = soup.new_tag('p')
        p.append(BeautifulSoup(process_content(sections[8]), 'html.parser'))
        content_div.append(p)
    
    new_article.append(content_div)
    
    # Adicionar botão "Ler mais"
    read_more = soup.new_tag('span', **{'class': 'read-more'})
    read_more.string = "Ler mais"
    new_article.append(read_more)
    
    # Encontrar o título "Blog Lunar"
    blog_title = soup.find('h1', class_='blog-title')
    
    # Inserir o novo artigo após o título "Blog Lunar"
    if blog_title:
        blog_title.insert_after(new_article)
    else:
        # Se o título não for encontrado, inserir no início do container
        blog_container = soup.find('div', class_='blog-container')
        blog_container.insert(0, new_article)
    
    # Limitar o número de posts (opcional)
    all_posts = soup.find_all('article', class_='blog-post')
    if len(all_posts) > 5:  # Manter apenas os 5 posts mais recentes
        all_posts[-1].decompose()
    
    # Salvar o arquivo HTML atualizado
    with open('blog.html', 'w', encoding='utf-8') as file:
        file.write(str(soup))
    
    print(f"Blog atualizado em {datetime.now().strftime('%d de %B de %Y às %H:%M:%S')}")

def run_update():
    print("Iniciando atualização do blog...")
    update_blog()
    print("Atualização concluída. Próxima atualização agendada para amanhã às 10:00.")

# Agendar a atualização do blog para todos os dias às 10:00
schedule.every().day.at("10:00").do(run_update)

print("Script iniciado. Aguardando horário de atualização...")

# Loop principal para manter o script rodando
while True:
    schedule.run_pending()
    time.sleep(60)  # Verifica a cada minuto se há tarefas agendadas para executar