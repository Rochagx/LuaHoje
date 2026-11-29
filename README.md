# 🌙 Lua Hoje

Projeto web desenvolvido com **HTML, CSS, JavaScript e Python** para exibir informações sobre a Lua de forma interativa.

**[Acessar o site](https://luahoje.vercel.app)**

## Funcionalidades

- Fase da Lua e dados lunares em tempo real (Moon Phase API, via RapidAPI)
- Visualização 3D da Lua e sistema solar interativo (Three.js)
- Alternância de idioma
- Blog com artigos sobre astronomia gerados automaticamente (Gemini + imagens do Unsplash)

## Tecnologias

- HTML, CSS e JavaScript
- Three.js
- Python (`update_blog.py`)
- Função serverless da Vercel (`api/moon.js`)

## Chaves de API

Nenhuma chave fica no código. Copie o `.env.example` para `.env` (que não vai para o Git) e preencha:

| Variável | Onde é usada | Onde conseguir |
| --- | --- | --- |
| `RAPIDAPI_KEY` | `api/moon.js`, que o site chama em `/api/moon` | [Moon Phase API na RapidAPI](https://rapidapi.com/) |
| `GEMINI_API_KEY` | `update_blog.py` | [Google AI Studio](https://aistudio.google.com/) |
| `UNSPLASH_ACCESS_KEY` | `update_blog.py` (opcional; sem ela usa imagem genérica) | [Unsplash Developers](https://unsplash.com/developers) |

Na Vercel, cadastre `RAPIDAPI_KEY` em **Settings → Environment Variables** do projeto.

## Como rodar

**Site:** com a [Vercel CLI](https://vercel.com/docs/cli), rode `vercel dev` na pasta do projeto (assim a função `/api/moon` também funciona).

**Blog automático:**

```bash
pip install google-generativeai schedule beautifulsoup4 requests
export GEMINI_API_KEY=sua_chave
export UNSPLASH_ACCESS_KEY=sua_chave   # opcional
python3 update_blog.py
```

## Autor

Guilherme Rocha — [GitHub](https://github.com/Rochagx) · [LinkedIn](https://www.linkedin.com/in/guilherme-rocha-tech)
