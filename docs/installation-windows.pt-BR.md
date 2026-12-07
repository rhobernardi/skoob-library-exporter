# Guia de instalação — Windows

Este guia leva você do download até o arquivo CSV pronto para importar no Goodreads.

[English version](installation-windows.en-US.md) · [README](../README.md)

---

## Antes de começar

- Windows 10 ou 11 (64 bits).
- Uma conta no Skoob com a sua estante.
- Conexão com a internet.
- **Python não é necessário**: o executável já traz tudo o que o programa precisa.

O programa é distribuído como um único arquivo executável para Windows. Não há instalador: você baixa o arquivo, coloca em uma pasta sua e roda.

---

## Passo 1 — Baixar o programa na aba Releases

1. Abra o repositório no GitHub: <https://github.com/rhobernardi/skoob-library-exporter>
2. Clique na aba **Releases** (na coluna da direita, ou em `https://github.com/rhobernardi/skoob-library-exporter/releases`).
3. Na release mais recente, abra a seção **Assets**.
4. Baixe o arquivo:

| Arquivo | O que é |
|---|---|
| `skoob-library-exporter.exe` | o programa inteiro, em um arquivo só |

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/01-releases.png`
> <!-- ![Aba Releases do GitHub](images/windows/pt-BR/01-releases.png) -->

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/02-assets.png`
> <!-- ![Lista de assets da release](images/windows/pt-BR/02-assets.png) -->

> **Se a seção Assets estiver vazia:** use o link **Source code (zip)** da mesma release (ou **Code → Download ZIP** no repositório) e siga o [Apêndice: instalar a partir do ZIP](#apêndice-instalar-a-partir-do-zip) no fim deste guia.

---

## Passo 2 — Colocar o programa em uma pasta

1. Crie uma pasta sua para o programa, por exemplo `Documentos\skoob-library-exporter`. **Não** rode o executável de dentro da pasta Downloads nem de dentro do ZIP: o programa grava o `.env` e a pasta `out\` ao lado dele.
2. Mova `skoob-library-exporter.exe` para essa pasta.
3. Se o Windows bloquear o arquivo, clique com o botão direito nele → **Propriedades** → marque **Desbloquear** → **OK**.
4. Se aparecer a tela azul **"O Windows protegeu o computador"** ao abrir o programa, clique em **Mais informações** e depois em **Executar assim mesmo**. Isso acontece porque o executável não tem uma assinatura digital paga; é o aviso padrão do Windows para programas baixados da internet.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/03-pasta-portatil.png`
> <!-- ![Executável na pasta escolhida](images/windows/pt-BR/03-pasta-portatil.png) -->

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/04-smartscreen.png`
> <!-- ![Aviso do SmartScreen](images/windows/pt-BR/04-smartscreen.png) -->

---

## Passo 3 — Primeira execução (o programa cria o `.env`)

1. Dê um duplo clique em `skoob-library-exporter.exe`.
2. Na primeira execução ele **não exporta nada**: cria o arquivo de configuração `.env` ao lado do executável e mostra a mensagem:

```
A new .env was created next to the executable.
Set EMAIL and PASSWORD (or TOKEN_CLIENT) in it and run again.
Press Enter to close...
```

3. Pressione **Enter** para fechar.

O `.env` fica na mesma pasta do `.exe`:

```
<pasta do .exe>\.env
```

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/05-primeira-execucao.png`
> <!-- ![Primeira execução criando o .env](images/windows/pt-BR/05-primeira-execucao.png) -->

> **Dica:** para abrir a pasta do `.env` rapidamente, use **Win + R** e cole o caminho da pasta do executável → **Enter**.

---

## Passo 4 — Preencher o `.env`

Abra o `.env` no Bloco de Notas (botão direito → **Abrir com** → **Bloco de Notas**). O conteúdo inicial é este:

```
EMAIL=email@email.com
USERID=profile_code_like_7345a1ce0df52513449ba330
SKOOB_USERNAME=optional_name_filled_automatically
TOKEN_CLIENT=login_and_paste_jwt_token_here
PASSWORD=optional_skoob_password
SKOOB_RETRY_INCOMPLETE_DAYS=7
```

Preencha **somente** o e-mail e **uma** das duas formas de autenticação:

### Opção 1 (mais simples): e-mail + senha

```
EMAIL=seu-email@exemplo.com
PASSWORD=sua-senha-do-skoob
```

Com essas duas linhas o programa faz o login sozinho, pega o token e grava ele no próprio `.env`. Quando o token expira, ele é renovado automaticamente. A desvantagem é que a senha fica em texto puro no arquivo.

### Opção 2 (mais segura): e-mail + token

Deixe `PASSWORD` como está e cole o token:

1. Faça login no Skoob no seu navegador normalmente.
2. Pressione **F12** para abrir o DevTools.
3. Abra a aba **Network** (Rede).
4. Recarregue a página e clique em qualquer requisição para `prd-api.skoob.com.br`.
5. Em **Headers** → **Request Headers**, encontre o cabeçalho `Authorization`.
6. Copie **só o valor** (o texto que começa com `eyJ...`, sem a palavra `Bearer`).
7. Cole depois do sinal de igual, sem espaços e sem aspas:

```
TOKEN_CLIENT=eyJhbGciOi...
```

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/06-env-preenchido.png`
> <!-- ![Arquivo .env preenchido](images/windows/pt-BR/06-env-preenchido.png) -->

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/07-devtools-token.png`
> <!-- ![Token no DevTools](images/windows/pt-BR/07-devtools-token.png) -->

**Não preencha** `USERID` nem `SKOOB_USERNAME`: o programa lê esses valores da sua conta a cada execução e corrige o arquivo sozinho.

Salve o arquivo (**Ctrl + S**) e feche o Bloco de Notas.

---

## Passo 5 — Rodar o programa

Dê um duplo clique no `.exe` de novo. Agora ele valida a configuração, faz o login e mostra o menu:

```
========================================
       SKOOB LIBRARY EXPORTER
========================================

 User: seu-email@exemplo.com

 [1] Check local Skoob database
 [2] Export Skoob library
 [3] Generate Goodreads CSV file to import
 [4] Export Skoob library and generate Goodreads CSV
 [0] Exit
========================================
Choose an option:
```

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/08-menu.png`
> <!-- ![Menu do programa](images/windows/pt-BR/08-menu.png) -->

> **Se aparecer um erro em vermelho:** veja a seção [Problemas comuns](#problemas-comuns) antes de continuar.

---

## Passo 6 — Exportar a biblioteca

Digite **`4`** e pressione **Enter** para exportar a estante e já gerar o CSV em uma única passada. É a opção recomendada na primeira execução.

Se preferir separar as etapas, digite **`2`** (só o JSON) e depois **`3`** (só o CSV).

O programa mostra uma barra de progresso enquanto busca cada livro. Ele espera cerca de 2 segundos entre um livro e outro para não sobrecarregar o Skoob, então uma estante grande pode levar alguns minutos. No fim, ele lista o que mudou em relação ao backup anterior e avisa se algum livro ficou sem ISBN.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/09-exportando.png`
> <!-- ![Barra de progresso da exportação](images/windows/pt-BR/09-exportando.png) -->

---

## Passo 7 — Gerar o CSV do Goodreads

Se você usou a opção **`4`**, o CSV já foi gerado no passo anterior. Se usou a **`2`**, digite **`3`** agora e pressione **Enter**.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/10-csv-gerado.png`
> <!-- ![Mensagem de CSV gerado](images/windows/pt-BR/10-csv-gerado.png) -->

---

## Passo 8 — Encontrar os arquivos gerados

Os dois arquivos ficam na pasta `out\`, criada ao lado do `.exe`:

```
<pasta do .exe>\out\skoob-data-<userid>-<username>.json
<pasta do .exe>\out\goodreads-library-<userid>-<username>.csv
```

O `.csv` é o arquivo que você importa no Goodreads (**My Books → Import and export**). O `.json` é o seu backup.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/11-pasta-out.png`
> <!-- ![Pasta out com os arquivos](images/windows/pt-BR/11-pasta-out.png) -->

Para abrir a pasta rapidamente, use **Win + R** e cole o caminho da pasta do executável seguido de `\out`.

Pronto: o CSV está gerado e pode ser importado.

---

## Perguntas rápidas

**Preciso instalar Python?**
Não, o `.exe` já traz tudo o que o programa precisa. Só o caminho do ZIP precisa do Python, e o script do apêndice instala sozinho.

**A senha fica salva onde?**
No `.env`, em texto puro, na sua máquina. Nada é enviado para fora: o programa fala apenas com o próprio Skoob. Se não quiser guardar a senha, use `TOKEN_CLIENT`.

**Rodar de novo baixa tudo outra vez?**
Não. O JSON é atualizado: livros já completos não são buscados de novo, só os novos e os incompletos. Para forçar um download do zero, apague o `out\skoob-data-*.json`.

**Onde vejo o que mudou na minha estante?**
No fim de cada exportação o programa lista os livros adicionados, alterados e removidos.

---

## Problemas comuns

| Mensagem / sintoma | Causa provável | O que fazer |
|---|---|---|
| `EMAIL is not set in env file` | o `EMAIL` está vazio | preencha o `EMAIL` no `.env` e salve |
| `Set EMAIL and PASSWORD ... or paste the TOKEN_CLIENT` | não há senha válida nem token | preencha `PASSWORD` ou cole um `TOKEN_CLIENT` novo no `.env` |
| erro 401 no login | senha errada | confira a senha; se a conta só entra por código enviado por e-mail, use `TOKEN_CLIENT` |
| erro 404 no login | e-mail não cadastrado | confira o e-mail da conta |
| token recusado pelo servidor | token expirado ou copiado errado | copie de novo do DevTools, ou volte para `EMAIL` + `PASSWORD` |
| o programa fecha na hora | janela aberta por duplo clique em outro local | abra o **PowerShell** na pasta do executável, rode `.\skoob-library-exporter.exe` e leia a última mensagem antes do "Press Enter to close" |
| livros listados sem ISBN | a edição não tem ISBN cadastrado no Skoob | não é erro; o programa tenta de novo depois de `SKOOB_RETRY_INCOMPLETE_DAYS` dias |
| requisições falhando em sequência | o Skoob está limitando o ritmo | aumente `SKOOB_REQUEST_DELAY` (por exemplo `5`) no `.env` e rode de novo |

Para ver mais detalhes, rode o programa pelo **PowerShell** na pasta do executável, para que o log completo fique no terminal.

---

## Apêndice: instalar a partir do ZIP

Use este caminho quando a release não tiver o `.exe`, ou quando quiser o projeto completo.

1. Baixe **Source code (zip)** na release (ou **Code → Download ZIP** no repositório).
2. Extraia o ZIP em uma pasta sua (não rode nada de dentro do ZIP).
3. Entre na pasta extraída e dê um duplo clique em `install-windows.ps1`, ou abra o **PowerShell** ali e rode:

```
powershell -ExecutionPolicy Bypass -File install-windows.ps1
```

O script confere se você tem Python 3.9+ (e instala com o `winget` se faltar), cria o ambiente virtual `skoob_export`, copia o `env-template` para `.env`, instala as dependências, abre o `.env` no Bloco de Notas para você preencher e já inicia o programa. A partir daí os passos 4 a 8 deste guia são os mesmos, com os arquivos gerados na pasta `out\` dentro da pasta extraída.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/12-install-script.png`
> <!-- ![install-windows.ps1 rodando](images/windows/pt-BR/12-install-script.png) -->
