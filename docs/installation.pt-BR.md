# Instalação

Este guia instala o programa no **Windows** ou no **Linux** e deixa ele aberto no menu. Depois dele, siga o [guia de uso](usage.pt-BR.md).

[English version](installation.en-US.md) · [README](../README.md)

---

## Antes de começar

- Uma conta no Skoob com a sua estante.
- Conexão com a internet.
- Um computador com **Windows** ou **Linux**.
- **No Windows você não precisa instalar Python**: o programa é um único arquivo executável.

Escolha a seção do seu sistema. Faça a instalação inteira dela e depois a seção [Preencher o `.env`](#preencher-o-env), que é igual nos dois.

---

## Windows

### 1. Baixar o programa

1. Clique na aba **Releases**, na coluna da direita — ou vá direto em [https://github.com/rhobernardi/skoob-library-exporter/releases](https://github.com/rhobernardi/skoob-library-exporter/releases).
2. Na release mais recente, abra a seção **Assets** (a lista de arquivos).
3. Baixe `skoob-library-exporter.exe`.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/01-releases.png`
> <!-- ![Aba Releases do GitHub](images/windows/pt-BR/01-releases.png) -->

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/02-assets.png`
> <!-- ![Lista de assets da release](images/windows/pt-BR/02-assets.png) -->

> A seção **Assets** precisa ter o `skoob-library-exporter.exe`; se ela estiver vazia, baixe a release anterior.

### 2. Colocar o programa em uma pasta

1. Crie uma pasta sua para o programa, por exemplo `Área de trabalho\skoob`. **Não** rode o executável de dentro da pasta Downloads nem de dentro do ZIP se estiver dentro: o programa grava o `.env` e a pasta `out\` ao lado dele.
2. Mova `skoob-library-exporter.exe` para essa pasta `Área de Trabalho\skoob` que acabou de criar.
3. Se o Windows bloquear o arquivo, clique com o botão direito nele → **Propriedades** → marque **Desbloquear** → **OK**.
4. Se aparecer a tela azul **“O Windows protegeu o computador”**, clique em **Mais informações** e depois em **Executar assim mesmo**. É o aviso padrão do Windows para programas baixados da internet: o executável não tem uma assinatura digital paga.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/03-pasta-portatil.png`
> <!-- ![Executável na pasta escolhida](images/windows/pt-BR/03-pasta-portatil.png) -->

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/04-smartscreen.png`
> <!-- ![Aviso do SmartScreen](images/windows/pt-BR/04-smartscreen.png) -->

### 3. Primeira execução: o `.env` e o login

1. Dê um duplo clique em `skoob-library-exporter.exe`.
2. Na primeira execução ele **não exporta nada ainda**: cria o arquivo de configuração `.env` e a pasta `out\` ao lado do executável.
3. O programa sobe um **site local** no seu computador e abre uma aba nova no seu **navegador padrão**, em `http://127.0.0.1:...`. Tudo acontece nessa página: idioma, login e exportações. Ela só aceita conexões desta máquina e para de responder quando você clica em **Fechar** ou fecha a janela do console — que precisa ficar aberta, porque é ela que serve o site.

Na página, a primeira escolha é o idioma: **Português (Brasil)**, o padrão, ou **English** (o botão fica no canto da tela e a escolha vai para `LANGUAGE` no `.env`). Depois vem o login, com dois caminhos:

- **[1] E-mail e senha** — preencha o e-mail e a senha no formulário da página. A senha vai apenas para o Skoob, por HTTPS (criptografado), direto do seu computador; o que é gravado no `.env` é só o token.
- **[2] Outro método (avançado)** — para quem entra com Google, Facebook, Apple, etc. O botão **Abrir a página de login do Skoob** leva você ao site; entre na conta, copie o cabeçalho `Cookie` inteiro no DevTools (o que tem o `tokenClient` dentro) e cole na caixa da página. **No Windows** o programa também lê a área de transferência sozinho: copie o `Cookie` e clique em **Observar a área de transferência**, que ele reconhece o `tokenClient`, grava em `TOKEN_CLIENT` no `.env` e faz o login. O token não pode ser capturado no redirecionamento para o Skoob: o cookie é do domínio `skoob.com.br` e a página roda em `127.0.0.1`.

O `.env` fica na mesma pasta do `.exe`. No caso desse exemplo:

```
Área de Trabalho\skoob\.env
```

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/05-primeira-execucao.png`
> <!-- ![Primeira execução: a página local do programa](images/windows/pt-BR/05-primeira-execucao.png) -->

Se o login pela página não funcionar por algum motivo, você ainda pode preencher o `.env` à mão com a seção [Preencher o `.env`](#preencher-o-env) e abrir o programa de novo — é também o caminho de quem usa o menu antigo do console.

### 4. Rodar o programa

Com o login feito, dê um duplo clique em `skoob-library-exporter.exe` sempre que quiser usar o programa: a aba do site local abre e a página mostra quatro botões — **Conferir banco local**, **Exportar biblioteca Skoob (JSON)**, **Gerar CSV do Goodreads** e **Exportar e gerar o CSV** —, a barra de progresso de cada exportação e a lista dos arquivos já gerados, cada um com o botão de baixar. O que cada botão faz está no [guia de uso](usage.pt-BR.md).

> A janela do console é o servidor do site: mantenha-a aberta enquanto estiver usando o programa. Quem preferir o menu antigo do console pode rodar `.\skoob-library-exporter.exe --terminal`.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/08-menu.png`
> <!-- ![Menu do programa na página local](images/windows/pt-BR/08-menu.png) -->

---

## Linux

> No Linux o programa é distribuído como código-fonte: o `.exe` da aba Releases é só para Windows. Aqui você baixa o código, cria um ambiente virtual e roda o programa com Python.

### 1. Conferir o Python

Você precisa do Python **3.9 ou mais novo**, com o módulo `venv` e o `pip`. No terminal:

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

### 2. Baixar e extrair o programa

1. Abra <https://github.com/rhobernardi/skoob-library-exporter/releases> e, na release mais recente, baixe **Source code (tar.gz)** — ou **Source code (zip)**, se preferir.
2. No terminal, vá até a pasta do download e extraia:

```
cd ~/Downloads
tar -xzf skoob-library-exporter-*.tar.gz
```

Se baixou o ZIP:

```
cd ~/Downloads
unzip skoob-library-exporter-*.zip
```

3. Mova a pasta para um lugar permanente e entre nela:

```
mv skoob-library-exporter-* ~/skoob-library-exporter
cd ~/skoob-library-exporter
ls
```

Você deve ver `skoob_exporter.py`, `requirements.txt`, `env-template` e os scripts de instalação.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/03-terminal-extrair.png`
> <!-- ![Extração no terminal](images/linux/pt-BR/03-terminal-extrair.png) -->

### 3. Criar o ambiente virtual e instalar as dependências

Dentro da pasta do projeto:

```
python3 -m venv skoob_export
source skoob_export/bin/activate
pip install -r requirements.txt
```

O `source` ativa o ambiente virtual: o prompt passa a mostrar `(skoob_export)` na frente. As dependências ficam isoladas ali, sem mexer no Python do sistema.

Se o `python3 -m venv` falhar com erro de `ensurepip` ou `venv`, instale o pacote `python3-venv` (tabela acima) e repita.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/04-terminal-instalacao.png`
> <!-- ![Instalação das dependências](images/linux/pt-BR/04-terminal-instalacao.png) -->

### 4. Criar o arquivo `.env`

```
cp env-template .env
chmod 600 .env
```

O `chmod 600` deixa o arquivo legível apenas para você — ele guarda as suas credenciais.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/05-terminal-env.png`
> <!-- ![Criação do .env](images/linux/pt-BR/05-terminal-env.png) -->

Agora siga a seção [Preencher o `.env`](#preencher-o-env) e volte ao passo 5.

### 5. Rodar o programa

Com o ambiente virtual ativado, dentro da pasta do projeto:

```
python3 skoob_exporter.py
```

Ou, sem ativar o ambiente, chamando o Python dele diretamente:

```
./skoob_export/bin/python skoob_exporter.py
```

Na primeira execução, a tela pergunta o idioma e depois como você quer entrar no Skoob, do mesmo jeito que no passo 3 do Windows: **[1]** e-mail e senha digitados no terminal, ou **[2]** outro método (avançado), com o `tokenClient` copiado do navegador. No caso do tokenClient, o programa abre a página de login no seu navegador e pede o token: cole ali e ele grava em `TOKEN_CLIENT` no `.env`; se apertar Enter para pular, ele fecha e você cola o valor no `.env` e roda o comando de novo. A leitura automática da área de transferência existe só no Windows, então no Linux o token é sempre colado no terminal.

O programa valida a configuração, faz o login e mostra o menu:

O menu que aparece é o mesmo do passo 4 do Windows, com as [mesmas opções](usage.pt-BR.md).

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/08-menu.png`
> <!-- ![Menu do programa](images/linux/pt-BR/08-menu.png) -->

---

## Preencher o `.env`

Abra o `.env` no editor de texto do seu sistema: no Windows, botão direito → **Abrir com** → **Bloco de Notas**; no Linux, `nano .env` dentro da pasta do projeto.

O conteúdo inicial é este:

```
EMAIL=
PASSWORD=

TOKEN_CLIENT=

USERID=
SKOOB_USERNAME=
SKOOB_RETRY_INCOMPLETE_DAYS=7
```

O e-mail pode continuar vazio: a página pede e grava ele no primeiro login. No terminal, preencha **somente** o e-mail e **uma** das duas formas de autenticação.

### Opção 1 (mais simples e rápida): e-mail + senha

```
EMAIL=seu-email@exemplo.com
PASSWORD=sua-senha-do-skoob
```

Com essas duas linhas o programa faz o login sozinho e guarda o token no próprio `.env`. Por segurança, a senha é apagada desse arquivo assim que o programa conseguir o token; quando o token expirar, o programa pede a senha no terminal, e o que você digitar ali não vai para o disco.

### Opção 2 (mais segura e avançada): e-mail + tokenClient

Caso não se sinta confortável em colocar sua senha fora da plataforma, deixe `PASSWORD` como está e cole o tokenClient:

1. Faça login no Skoob no seu navegador normalmente.
2. Pressione **F12** para abrir o DevTools.
3. Abra a aba **Network** (Rede).
4. Recarregue a página e filtre por `cookie-name:tokenClient`. 
5. Abra qualquer requisição da lista que aparecer.
6. Em **Headers** → **Request Headers**, encontre o cabeçalho `Cookie`.
7. Copie **só o valor** (o texto que começa com `eyJ...` até o `;`, aconselho copiar o valor todo e separar num editor de texto).
8. Cole depois do sinal de igual, sem espaços e sem aspas:

```
TOKEN_CLIENT=eyJhbGciOi...
```

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/06-env-preenchido.png`
> <!-- ![Arquivo .env preenchido](images/windows/pt-BR/06-env-preenchido.png) -->

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/07-devtools-token.png`
> <!-- ![Token no DevTools](images/windows/pt-BR/07-devtools-token.png) -->

**Atalho no Windows:** se você usar a opção **[2]** do programa, não precisa separar o valor nem abrir o `.env`: copie o cabeçalho `Cookie` inteiro no DevTools e o programa reconhece o `tokenClient` sozinho, grava no arquivo e já faz o login.

**Não preencha** `USERID` nem `SKOOB_USERNAME`: o programa lê esses valores da sua conta a cada execução e corrige o arquivo sozinho.

Salve o arquivo e feche o editor: **Ctrl + S** no Bloco de Notas; no `vim`, `:wq`; no `nano`, **Ctrl + O**, **Enter**, **Ctrl + X**.

Com o `.env` preenchido, volte ao passo 4 (Windows) ou ao passo 5 (Linux) para abrir o menu.

---

## Se preferir um comando só (Linux)

O projeto tem um script que faz os passos 1 a 4 do Linux de uma vez: confere o Python e o Git, clona o repositório (ou atualiza o clone existente), cria o ambiente virtual, copia o `env-template` para `.env`, instala as dependências e inicia o programa.

Ele precisa do **Git** instalado e clona o projeto em `~/skoob-library-exporter` por padrão:

```
cd ~/Downloads
bash install-linux.sh                          # instala em ~/skoob-library-exporter
bash install-linux.sh ~/ferramentas/skoob      # ou em outra pasta
```

O script não usa `sudo`: se faltar Python 3.9+, o módulo `venv` ou o Git, ele mostra o comando de instalação da sua distribuição e para. Depois de rodá-lo, preencha o `.env` (veja a seção acima) e rode o programa de novo.

> 📷 **Imagem:** salve o print em `docs/images/linux/pt-BR/09-install-script.png`
> <!-- ![install-linux.sh rodando](images/linux/pt-BR/09-install-script.png) -->

---

## Se algo falhar na instalação

| Mensagem / sintoma | Causa provável | O que fazer |
|---|---|---|
| a tela azul “O Windows protegeu o computador” aparece | o executável não tem assinatura digital | **Mais informações** → **Executar assim mesmo** |
| o arquivo não abre ou some | o Windows marcou o download como bloqueado | botão direito → **Propriedades** → **Desbloquear** |
| `python3: command not found` | Python não instalado | instale com o comando da sua distribuição (tabela no passo 1 do Linux) |
| `ensurepip is not available` / erro no `venv` | falta o pacote `python3-venv` | `sudo apt install -y python3-venv` e repita o passo 3 |
| `Permission denied` ao rodar o script | o arquivo perdeu a permissão de execução | rode com `bash install-linux.sh` |
| `EMAIL is not set in env file` | o `EMAIL` está vazio no `.env` | preencha o `EMAIL` e salve |
| `Set EMAIL and PASSWORD ... or paste the TOKEN_CLIENT` | não há senha válida nem token | preencha `PASSWORD` ou cole um `TOKEN_CLIENT` novo |
| erro 401 no login | senha errada | confira a senha; se a conta só entra por código enviado por e-mail, use `TOKEN_CLIENT` |
| erro 404 no login | e-mail não cadastrado | confira o e-mail da conta |
| o programa fecha na hora (Windows) | janela aberta por duplo clique em outro local | abra o **PowerShell** na pasta do executável, rode `.\\skoob-library-exporter.exe` e leia a última mensagem antes do “Press Enter to close” |

Se a instalação deu certo e o erro apareceu durante o uso, veja [Problemas comuns](usage.pt-BR.md#problemas-comuns) no guia de uso.
