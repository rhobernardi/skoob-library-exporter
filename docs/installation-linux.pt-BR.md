# Guia de instalação — Linux

Este guia leva você do download até o arquivo CSV pronto para importar no Goodreads.

[English version](installation-linux.en-US.md) · [README](../README.md)

---

## Antes de começar

- Uma distribuição Linux 64 bits (Ubuntu, Debian, Fedora, Arch, openSUSE ou similar).
- Python **3.9 ou mais novo**, com o módulo `venv` e o `pip`.
- Um terminal e o utilitário `tar` (ou `unzip`, se preferir o ZIP).
- Uma conta no Skoob com a sua estante.
- Conexão com a internet.

> O programa é distribuído como código-fonte para o Linux: o executável `.exe` da aba Releases é só para Windows. Aqui você baixa o código, cria um ambiente virtual e roda o programa com Python.

Confira o que já existe na sua máquina:

```
python3 --version
python3 -m venv --help > /dev/null && echo "venv ok"
```

Se a versão for menor que 3.9 ou o `venv` faltar, instale com o comando da sua distribuição:

| Distribuição | Comando |
|---|---|
| Ubuntu / Debian / Mint | `sudo apt update && sudo apt install -y python3 python3-venv python3-pip` |
| Fedora | `sudo dnf install -y python3 python3-pip` |
| Arch / Manjaro | `sudo pacman -S --needed python` |
| openSUSE | `sudo zypper install python3 python3-pip` |

---

## Passo 1 — Baixar o programa na aba Releases

1. Abra o repositório no GitHub: <https://github.com/rhobernardi/skoob-library-exporter>
2. Clique na aba **Releases** (ou acesse `https://github.com/rhobernardi/skoob-library-exporter/releases`).
3. Na release mais recente, abra a seção **Assets**.
4. Baixe **Source code (tar.gz)** — ou **Source code (zip)**, se preferir.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/01-releases.png`
> <!-- ![Aba Releases do GitHub](images/linux/pt-BR/01-releases.png) -->

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/02-assets.png`
> <!-- ![Source code na lista de assets](images/linux/pt-BR/02-assets.png) -->

---

## Passo 2 — Extrair o arquivo

No terminal, vá até a pasta onde o download foi feito (`~/Downloads` normalmente) e extraia:

```
cd ~/Downloads
tar -xzf skoob-library-exporter-*.tar.gz
```

Se você baixou o ZIP:

```
cd ~/Downloads
unzip skoob-library-exporter-*.zip
```

Isso cria uma pasta como `skoob-library-exporter-<versão>`. Mova-a para um lugar permanente, onde você quer manter o programa e os seus dados:

```
mv skoob-library-exporter-* ~/skoob-library-exporter
cd ~/skoob-library-exporter
ls
```

Você deve ver `skoob_exporter.py`, `requirements.txt`, `env-template` e os scripts de instalação.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/03-terminal-extrair.png`
> <!-- ![Extração no terminal](images/linux/pt-BR/03-terminal-extrair.png) -->

---

## Passo 3 — Criar o ambiente virtual e instalar as dependências

Dentro da pasta do projeto:

```
python3 -m venv skoob_export
source skoob_export/bin/activate
pip install -r requirements.txt
```

O `source` ativa o ambiente virtual: o prompt passa a mostrar `(skoob_export)` na frente. As dependências ficam isoladas ali, sem mexer no Python do sistema.

Se o comando `python3 -m venv` falhar com erro do módulo `ensurepip` ou `venv`, instale o pacote `python3-venv` (veja a tabela acima) e repita.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/04-terminal-instalacao.png`
> <!-- ![Instalação das dependências](images/linux/pt-BR/04-terminal-instalacao.png) -->

---

## Passo 4 — Criar o arquivo `.env`

Copie o modelo de configuração:

```
cp env-template .env
chmod 600 .env
```

O `chmod 600` deixa o arquivo legível apenas para você — ele guarda as suas credenciais.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/05-terminal-env.png`
> <!-- ![Criação do .env](images/linux/pt-BR/05-terminal-env.png) -->

---

## Passo 5 — Preencher o `.env`

Abra o arquivo no editor que preferir (aqui, `nano`):

```
nano .env
```

O conteúdo inicial é:

```
EMAIL=email@email.com
USERID=profile_code_like_7345a1ce0df52513449ba330
SKOOB_USERNAME=optional_name_filled_automatically
TOKEN_CLIENT=login_and_paste_jwt_token_here
PASSWORD=optional_skoob_password
SKOOB_RETRY_INCOMPLETE_DAYS=7
```

Preencha **somente** o e-mail e **uma** das duas formas de autenticação.

### Opção 1 (mais simples): e-mail + senha

```
EMAIL=seu-email@exemplo.com
PASSWORD=sua-senha-do-skoob
```

Com essas duas linhas o programa faz o login sozinho, guarda o token no próprio `.env` e o renova quando expira. A desvantagem é a senha em texto puro no arquivo.

### Opção 2 (mais segura): e-mail + token

Mantenha `PASSWORD` como está e cole o token:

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

**Não preencha** `USERID` nem `SKOOB_USERNAME`: o programa lê esses valores da sua conta a cada execução e corrige o arquivo sozinho.

Salve e saia do editor (`Ctrl + O`, **Enter**, `Ctrl + X` no `nano`).

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/06-env-preenchido.png`
> <!-- ![Arquivo .env preenchido](images/linux/pt-BR/06-env-preenchido.png) -->

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/07-devtools-token.png`
> <!-- ![Token no DevTools](images/linux/pt-BR/07-devtools-token.png) -->

---

## Passo 6 — Rodar o programa

Com o ambiente virtual ativado, dentro da pasta do projeto:

```
python3 skoob_exporter.py
```

Ou, sem ativar o ambiente, chamando o Python dele diretamente:

```
./skoob_export/bin/python skoob_exporter.py
```

O programa valida a configuração, faz o login e abre o menu:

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

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/08-menu.png`
> <!-- ![Menu do programa](images/linux/pt-BR/08-menu.png) -->

> **Se aparecer um erro em vermelho:** veja a seção [Problemas comuns](#problemas-comuns) antes de continuar.

---

## Passo 7 — Exportar a biblioteca

Digite **`4`** e pressione **Enter** para exportar a estante e gerar o CSV em uma única passada. É a opção recomendada na primeira execução.

Se preferir separar as etapas, digite **`2`** (só o JSON) e depois **`3`** (só o CSV).

O programa mostra uma barra de progresso enquanto busca cada livro e espera cerca de 2 segundos entre eles para não sobrecarregar o Skoob — uma estante grande pode levar alguns minutos. No fim, ele lista o que mudou em relação ao backup anterior e avisa se algum livro ficou sem ISBN.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/09-exportando.png`
> <!-- ![Barra de progresso da exportação](images/linux/pt-BR/09-exportando.png) -->

---

## Passo 8 — Gerar o CSV do Goodreads

Se você usou a opção **`4`**, o CSV já foi gerado no passo anterior. Se usou a **`2`**, digite **`3`** agora e pressione **Enter**.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/10-csv-gerado.png`
> <!-- ![Mensagem de CSV gerado](images/linux/pt-BR/10-csv-gerado.png) -->

---

## Passo 9 — Encontrar os arquivos gerados

Os dois arquivos ficam na pasta `out/`, dentro da pasta do projeto:

```
out/skoob-data-<userid>-<username>.json
out/goodreads-library-<userid>-<username>.csv
```

Para listar:

```
ls -lh out/
```

O `.csv` é o arquivo que você importa no Goodreads (**My Books → Import and export**). O `.json` é o seu backup.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/11-pasta-out.png`
> <!-- ![Pasta out com os arquivos](images/linux/pt-BR/11-pasta-out.png) -->

Pronto: o CSV está gerado e pode ser importado.

---

## Alternativa: um comando só

Se você prefere não fazer os passos 2 a 6 à mão, o projeto tem um script que faz tudo: confere o Python e o Git, clona o repositório (ou atualiza o clone existente), cria o ambiente virtual, copia o `env-template` para `.env`, instala as dependências e inicia o programa.

Ele precisa do **Git** instalado e clona o projeto em `~/skoob-library-exporter` por padrão:

```
cd ~/Downloads
bash install-linux.sh                          # instala em ~/skoob-library-exporter
bash install-linux.sh ~/ferramentas/skoob      # ou em outra pasta
```

O script não usa `sudo`: se faltar Python 3.9+, o módulo `venv` ou o Git, ele mostra o comando de instalação da sua distribuição e para. Depois de rodá-lo, continue no passo 5 (preencher o `.env`) — ele abre o programa já com o arquivo criado.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/12-install-script.png`
> <!-- ![install-linux.sh rodando](images/linux/pt-BR/12-install-script.png) -->

---

## Perguntas rápidas

**A senha fica salva onde?**
No `.env`, em texto puro, na sua máquina. Nada é enviado para fora: o programa fala apenas com o próprio Skoob. Se não quiser guardar a senha, use `TOKEN_CLIENT`.

**Preciso ativar o ambiente virtual sempre?**
Sim, ou chame `./skoob_export/bin/python skoob_exporter.py` diretamente. O ambiente tem as dependências instaladas; o Python do sistema não.

**Rodar de novo baixa tudo outra vez?**
Não. O JSON é atualizado: livros já completos não são buscados de novo, só os novos e os incompletos. Para forçar um download do zero, apague `out/skoob-data-*.json`.

**Funciona por SSH ou sem interface gráfica?**
Sim. O programa é de linha de comando e fala apenas com a API do Skoob: não abre navegador nem precisa de janela.

---

## Problemas comuns

| Mensagem / sintoma | Causa provável | O que fazer |
|---|---|---|
| `python3: command not found` | Python não instalado | instale com o comando da sua distribuição (tabela no início) |
| `ensurepip is not available` / erro no `venv` | falta o pacote `python3-venv` | `sudo apt install -y python3-venv` e repita o passo 3 |
| `EMAIL is not set in env file` | o `EMAIL` está vazio | preencha o `EMAIL` no `.env` e salve |
| `Set EMAIL and PASSWORD ... or paste the TOKEN_CLIENT` | não há senha válida nem token | preencha `PASSWORD` ou cole um `TOKEN_CLIENT` novo no `.env` |
| erro 401 no login | senha errada | confira a senha; se a conta só entra por código enviado por e-mail, use `TOKEN_CLIENT` |
| erro 404 no login | e-mail não cadastrado | confira o e-mail da conta |
| token recusado pelo servidor | token expirado ou copiado errado | copie de novo do DevTools, ou volte para `EMAIL` + `PASSWORD` |
| livros listados sem ISBN | a edição não tem ISBN cadastrado no Skoob | não é erro; o programa tenta de novo depois de `SKOOB_RETRY_INCOMPLETE_DAYS` dias |
| requisições falhando em sequência | o Skoob está limitando o ritmo | aumente `SKOOB_REQUEST_DELAY` (por exemplo `5`) no `.env` e rode de novo |
| `Permission denied` ao rodar o script | o arquivo perdeu a permissão de execução | rode com `bash install-linux.sh` |
