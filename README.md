# Skoob Library Exporter

**Português** · [English version](docs/README.en-US.md)

---

## Instalação

Escolha o guia do seu sistema:

| Sistema | Guia |
|---|---|
| Windows | [Guia de instalação — Windows (português)](docs/installation-windows.pt-BR.md) · [English](docs/installation-windows.en-US.md) |
| Linux | [Guia de instalação — Linux (português)](docs/installation-linux.pt-BR.md) · [English](docs/installation-linux.en-US.md) |

Os guias levam você do download na aba Releases até o arquivo CSV pronto para importar no Goodreads, com espaço para os prints de cada passo.

Resumo: baixe o executável na [aba Releases](https://github.com/rhobernardi/skoob-library-exporter/releases), coloque em uma pasta sua, preencha o `.env` com o seu e-mail e senha (ou o token) e rode o programa. No Linux o programa roda com Python 3.9+.

---

## O que é o Skoob Library Exporter

O Skoob Library Exporter é um programa de linha de comando, escrito em Python, que lê a **sua estante do Skoob** e gera dois arquivos:

| Arquivo | Para que serve |
|---|---|
| `out/skoob-data-<userid>-<username>.json` | backup da sua estante, com status de leitura, datas, formato e ISBN de cada livro |
| `out/goodreads-library-<userid>-<username>.csv` | a sua biblioteca no formato de importação do Goodreads |

Você roda o programa, escolhe no menu o que quer gerar e ele busca os dados da sua conta, livro por livro. Usa um simples JSON como data base e é **atualizado** a cada execução (só os livros novos ou incompletos são buscados de novo) e o CSV é sempre gerado a partir dele.

### O que ele NÃO é

**O Skoob Library Exporter não é um scraper.**

Ele não varre o site, não contorna autenticação, não faz requisições anônimas às páginas públicas e não baixa a estante de outras pessoas. Ele exporta **somente a sua biblioteca**, usando os endpoints da API do Skoob com a **sua** conta autenticada.

Por isso, duas coisas são obrigatórias:

1. **Ter uma conta no Skoob** — o programa não funciona sem uma biblioteca para exportar;
2. **Se autenticar com ela** — sem um login válido o Skoob não entrega a sua estante.

### Onde ficam o seu e-mail e a sua senha

Suas credenciais ficam **apenas na sua máquina**, em um arquivo de ambiente `.env` em texto puro, na mesma pasta do programa (ou do executável, no Windows).

- O `.env` **não é enviado para lugar nenhum**: o programa não tem servidor, não tem telemetria e não manda os seus dados para terceiros.
- O e-mail e a senha são usados em um único lugar: na requisição de login para o próprio Skoob, que devolve um token de acesso. É esse token que o programa usa para ler a sua estante.
- O `.env` está no `.gitignore` do projeto, então ele nunca vai para o Git.
- **A senha não precisa estar no arquivo.** Quando não há um token válido, o programa pede o e-mail e a senha no terminal, mostrando um `*` por caractere. O que você digita ali existe só na memória, durante a requisição: nada é gravado. O arquivo guarda o e-mail e o token.
- Se você mesmo escrever `PASSWORD` no `.env`, aí a senha fica em texto puro no disco — é o único caminho em que ela chega ao arquivo.
- Se não se sentir confortável nem em digitar a senha, use a opção alternativa `TOKEN_CLIENT`: você mesmo pode fazer a autenticação no site e cola o token da sua sessão do navegador (os guias de instalação mostram como fazer isso passo a passo).

Os arquivos JSON gerados em `out/` contêm o seu ID, o seu e-mail, o seu username do Skoob e os seus dados de leitura. Evite compartilhá-los sem antes renomeá-los.

Os arquivos CSV são próprios para importação e não contêm dados pessoais a não ser o nome para identificação. Renomeie-os para importar em outros sites.

### Idioma

A primeira tela pede o idioma: **Português (Brasil)**, que é o padrão (basta apertar Enter), ou **English**. Todos os textos e mensagens de log usam o idioma escolhido, e a escolha fica gravada em `LANGUAGE` no `.env`: as execuções seguintes já começam naquele idioma, sem perguntar. Para trocar, edite a linha `LANGUAGE` (ou apague o valor) e rode de novo.

### Uso

Depois de configurar o `.env`, o programa abre um menu:

```
 [1] Check local Skoob database
 [2] Export Skoob library
 [3] Generate Goodreads CSV file to import
 [4] Export Skoob library and generate Goodreads CSV
 [0] Exit
```

- **[1]** compara o JSON já existente com a estante do Skoob: mostra quantos livros estão em dia e quantos serão buscados, e lista os livros sem ISBN. Não grava nada.
- **[2]** exporta a biblioteca para o JSON.
- **[3]** gera o CSV a partir do JSON já exportado.
- **[4]** faz os dois de uma vez — é a opção recomendada na primeira execução.

O JSON é gravado no disco a cada 10 livros (`SKOOB_CHECKPOINT_EVERY`) e também quando a execução é interrompida por erro de rede, Ctrl+C ou qualquer falha: o que já foi buscado não se perde, e a próxima execução continua de onde parou. A gravação é atômica (arquivo temporário trocado no final), então uma interrupção no meio da escrita não corrompe o arquivo.

O programa espera cerca de 2 segundos entre um livro e outro (configurável em `SKOOB_REQUEST_DELAY`) para não sobrecarregar o Skoob, então uma estante grande pode levar alguns minutos.

### Configuração (`.env`)

| Variável | Obrigatória | O que é |
|---|---|---|
| `EMAIL` | sim | e-mail da sua conta no Skoob |
| `PASSWORD` | não | sua senha, se você quiser deixá-la no arquivo; sem ela o programa pergunta no terminal. É o único caso em que a senha chega ao disco |
| `TOKEN_CLIENT` | sim, se não houver `PASSWORD` | token JWT copiado de uma sessão autenticada no navegador |
| `USERID` | não | código do seu perfil; lido e corrigido automaticamente |
| `SKOOB_USERNAME` | não | nome do seu perfil; lido e corrigido automaticamente |
| `SKOOB_REQUEST_DELAY` | não | segundos entre livros (padrão `2`) |
| `SKOOB_RETRY_INCOMPLETE_DAYS` | não | dias antes de procurar de novo o ISBN de um livro (padrão `7`) |
| `SKOOB_CHECKPOINT_EVERY` | não | livros entre gravações do JSON durante a exportação (padrão `10`; `0` desliga) |
| `LANGUAGE` | não | idioma dos textos: `en` ou `pt`; vazio pergunta na próxima execução e grava a resposta |

Apenas `EMAIL` precisa ser preenchida à mão: com ela, o programa pede a senha no terminal quando não houver token válido.

### Limitações conhecidas

- Livros sem ISBN cadastrado no Skoob não são um erro: eles aparecem no fim da execução com o ISBN vazio, e o programa tenta de novo depois de `SKOOB_RETRY_INCOMPLETE_DAYS`. Você pode também tentar mudar a versão do seu livro dentro do site do Skoob para uma versão que tenha o ISBN. Após isso, basta rodar o programa novamente e ele atualiza sua lista automaticamente.
- O CSV preenche as colunas do Goodreads que o Skoob tem (título, autor, ISBN, nota, status, datas); as demais ficam vazias.
- O token expira (cerca de 30 dias); quando isso acontece, o programa usa o `PASSWORD` do arquivo se houver, e senão pede a senha no terminal e grava o novo token.
- Não há como puxar os registros de progresso dos livros, uma vez que esses dados vem do website e não do app de celular. Ele só te entrega a lista de livros com as informações de cada um e as categorias "Quero Ler", "Lendo", "Lido", etc.
- Não testei a autenticação com o Skeelo, somente com email e senha do Skoob. Mas qualquer meio de autenticação é possível resgatar o `TOKEN_CLIENT` e autenticar normalmente.

### Melhorias planejadas

Ainda não implementadas, em ordem de prioridade:

- **Login sem senha.** O site do Skoob autentica com um link enviado por e-mail. Automatizar isso exigiria pedir o link e extrair o token que ele carrega; a requisição por trás do link não é documentada, então o programa não a imita.
- **Guardar o token no cofre do sistema** (Windows Credential Manager, Secret Service no Linux) em vez do `.env` em texto puro.
- **Renovar o token antes de expirar**, e não só quando a execução começa.
- **Um modo `--dry-run`**, que lê a estante e mostra as mudanças sem gravar.

---

## Autor

Feito por **Rodrigo Bernardi** ([@rhobernardi](https://github.com/rhobernardi)).
