# Skoob Library Exporter

**Português** · [English version](docs/README.en-US.md)

O Skoob Library Exporter é um programa em Python, com uma página local no navegador, que lê a **sua estante do Skoob** e gera dois arquivos na pasta `out/`:

| Arquivo | Para que serve |
|---|---|
| `out/skoob-data-<userid>-<username>.json` | backup da sua estante, com status de leitura, datas, formato e ISBN de cada livro |
| `out/goodreads-library-<userid>-<username>.csv` | a sua biblioteca no formato de importação do Goodreads |

Você roda o programa, escolhe no menu o que quer gerar e ele busca os dados da sua conta, livro por livro. O JSON é a base de dados: ele é **atualizado** a cada execução (só os livros novos ou incompletos são buscados de novo) e o CSV é sempre gerado a partir dele.

## O que ele NÃO é

**O Skoob Library Exporter não é um scraper.**

Ele não varre o site, não contorna autenticação, não faz requisições anônimas às páginas públicas e não baixa a estante de outras pessoas. Ele exporta **somente a sua biblioteca**, usando os endpoints da API do Skoob com a **sua** conta autenticada.

Por isso, duas coisas são obrigatórias:

1. **Ter uma conta no Skoob** — o programa não funciona sem uma biblioteca para exportar;
2. **Se autenticar com ela** — sem um login válido o Skoob não entrega a sua estante.

## Documentação

| O que você quer | Abra |
|---|---|
| **Instalar** no Windows ou no Linux | [Instalação](docs/installation.pt-BR.md) |
| **Usar** o programa: menu, senha, `.env`, idioma | [Como usar](docs/usage.pt-BR.md) |
| **Disclaimer**: o que o projeto faz de verdade, onde ficam os seus dados e quais são os limites | [Disclaimer](docs/disclaimer.pt-BR.md) |

Se é a sua primeira vez, comece pela instalação: o guia termina com o programa aberto no menu, e o de uso continua a partir dali. Você não precisa ter visto o GitHub antes — os guias são clicáveis e feitos passo a passo.

## Melhorias planejadas

Ainda não implementadas, em ordem de prioridade:

- **Login sem senha.** O site do Skoob autentica com um link enviado por e-mail. Automatizar isso exigiria pedir o link e extrair o token que ele carrega; a requisição por trás do link não é documentada, então o programa não a imita.
- **Guardar o token no cofre do sistema** (Windows Credential Manager, Secret Service no Linux) em vez do `.env` em texto puro.
- **Renovar o token antes de expirar**, e não só quando a execução começa.
- **Um modo `--dry-run`**, que lê a estante e mostra as mudanças sem gravar.

## Autor

Feito por **Rodrigo Bernardi** ([@rhobernardi](https://github.com/rhobernardi)).
