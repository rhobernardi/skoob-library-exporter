# Como usar

Este guia começa com o programa instalado e o `.env` preenchido. Se você ainda não chegou lá, faça primeiro a [instalação](installation.pt-BR.md).

[English version](usage.en-US.md) · [README](../README.md)

---

## Abrir o programa

- **Windows:** dê um duplo clique em `skoob-library-exporter.exe`, na pasta em que você o colocou.
- **Linux:** no terminal, entre na pasta do projeto, ative o ambiente virtual e rode:

```
cd ~/skoob-library-exporter
source skoob_export/bin/activate
python3 skoob_exporter.py
```

Se você não quiser ativar o ambiente, chame o Python dele direto: `./skoob_export/bin/python skoob_exporter.py`.

O programa sobe um site local e abre uma aba nova no seu navegador padrão. Na primeira vez a página pede o login (a [instalação](installation.pt-BR.md#3-primeira-execução-o-env-e-o-login) mostra os dois caminhos); depois, com o login feito, ela mostra os botões:

- **Verificar dados exportados**
- **Exportar e gerar CSV**

Clique no botão da ação que você quer e acompanhe a barra de progresso. Para fechar tudo, use **Fechar**, no rodapé da página. Com o login feito, o rodapé mostra também **Sair da conta**, que apaga o token salvo e volta para a tela de login. A janela do console precisa continuar aberta, porque é ela que serve o site. Quem preferir o menu antigo do console roda `python3 skoob_exporter.py --terminal`.

## O que cada opção faz

- **Verificar dados exportados** (opção `1` no terminal, onde aparece como *Conferir banco local*) — compara o JSON que você já tem com a estante no Skoob e mostra quantos livros estão em dia, quantos serão buscados e quantos estão sem ISBN. **Não grava nada** e não baixa livro nenhum: é só uma conferência, útil para saber quanto tempo a exportação vai levar.
- **Exportar biblioteca Skoob (JSON)** (opção `2`) — exporta a sua estante para o JSON.
- **Gerar CSV do Goodreads** (opção `3`) — gera o CSV a partir do JSON já exportado.
- **Exportar e gerar o CSV** (opção `4`) — faz as duas coisas de uma vez. **É a ação recomendada na primeira execução.**
- **Fechar** (opção `0` no terminal) — fecha o site e o programa, e tenta fechar a aba do navegador.

## Primeira exportação, passo a passo

1. Abra o programa, como mostrado acima, e faça o login na página.
2. Clique em **Exportar e gerar o CSV**.
3. A página mostra uma barra de progresso enquanto busca cada livro da sua estante, um por um. Ele espera cerca de 2 segundos entre um livro e outro para não sobrecarregar o Skoob, então uma estante grande pode levar alguns minutos. Deixe a página e a janela do console abertas até o fim.
4. No fim, a página avisa que terminou e o console lista o que mudou em relação ao backup anterior (livros adicionados, alterados e removidos), avisando se algum livro ficou sem ISBN.
5. Os arquivos aparecem na lista **Arquivos gerados:**, cada um com o botão **Baixar**; eles ficam na pasta `out/` — veja a seção seguinte.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/09-exportando.png`
> <!-- ![Barra de progresso da exportação](images/windows/pt-BR/09-exportando.png) -->

## Onde ficam os arquivos

Os dois arquivos são criados na pasta `out/`, dentro da pasta do programa:

- **Windows:** `<pasta do .exe>\out\`
- **Linux:** `~/skoob-library-exporter/out/`

| Arquivo | Para que serve |
|---|---|
| `skoob-data-<userid>-<username>.json` | o seu backup: status de leitura, datas, formato e ISBN de cada livro |
| `goodreads-library-<userid>-<username>.csv` | a sua biblioteca pronta para importar no Goodreads |

O `.csv` é o arquivo que você importa no Goodreads, em **My Books → Import and export**. O `.json` é o backup: guarde-o e use-o para as próximas atualizações.

Para abrir a pasta rapidamente: no Windows, **Win + R** e cole o caminho da pasta do executável seguido de `\out`; no Linux, `ls -lh out/` mostra os arquivos.

> 📷 **Imagem:** salve o print em `docs/images/windows/pt-BR/11-pasta-out.png`
> <!-- ![Pasta out com os arquivos](images/windows/pt-BR/11-pasta-out.png) -->

## Nas próximas execuções

Rodar o programa de novo **não baixa tudo outra vez**. O JSON é atualizado: os livros que já estão completos são mantidos sem nenhuma requisição, e só os novos e os incompletos são buscados. O CSV é sempre gerado a partir do JSON.

- O JSON é gravado no disco a cada 10 livros (`SKOOB_CHECKPOINT_EVERY`) e também quando a execução é interrompida por erro de rede, Ctrl+C ou qualquer falha: o que já foi buscado não se perde, e a próxima execução continua de onde parou. Essas gravações não escrevem nada na tela, para não quebrar a barra de progresso; se uma delas falhar, aparece um aviso.
- A gravação é atômica (um arquivo temporário é trocado no final), então uma interrupção no meio da escrita não corrompe o arquivo.
- Para forçar um download do zero, apague `out/skoob-data-*.json` e exporte de novo.

## Senha e credenciais

Suas credenciais ficam **apenas na sua máquina**, no arquivo `.env`, em texto puro, na mesma pasta do programa (ou do executável, no Windows).

- O `.env` **não é enviado para lugar nenhum**: o programa não tem servidor, não tem telemetria e não manda os seus dados para terceiros.
- O e-mail e a senha são usados em um único lugar: na requisição de login para o próprio Skoob, que devolve um token de acesso. É esse token que o programa usa para ler a sua estante.
- O `.env` está no `.gitignore` do projeto, então ele nunca vai para o Git.
- **A senha não precisa estar no arquivo.** Quando não há um token válido, a página pede o e-mail e a senha no formulário (no menu do console, a senha é digitada com um `*` por caractere). O que você digita existe só na memória, durante a requisição: nada é gravado. O arquivo guarda o e-mail e o token.
- Se você mesmo escrever `PASSWORD` no `.env`, aí a senha vai para o disco em texto puro — é o único caminho em que ela chega ao arquivo — e o programa apaga essa linha assim que o login devolve um token.
- Se não se sentir confortável nem em digitar a senha, use a opção alternativa `TOKEN_CLIENT`: você mesmo faz a autenticação no site e cola o token da sua sessão do navegador. O passo a passo está na [instalação](installation.pt-BR.md#preencher-o-env).
- O token expira (cerca de 30 dias). Quando isso acontece, o programa usa o `PASSWORD` do arquivo se você tiver preenchido essa linha de novo; senão, pede a senha na página (ou no terminal, com `--terminal`) e grava o novo token.

Os arquivos JSON gerados em `out/` contêm o seu ID, o seu e-mail, o seu username do Skoob e os seus dados de leitura: evite compartilhá-los sem antes renomeá-los. Os arquivos CSV são próprios para importação e não contêm dados pessoais além do nome de identificação.

## Idioma

A página abre no idioma gravado em `.env` e os botões **PT** e **EN**, no canto da tela, trocam o idioma a qualquer momento. Quando o `.env` ainda não tem `LANGUAGE`, ela começa em **Português (Brasil)**; a escolha fica gravada na linha `LANGUAGE` e as execuções seguintes já começam naquele idioma. Todos os textos e mensagens de log usam o idioma escolhido. Para trocar, edite a linha `LANGUAGE` (ou apague o valor) e rode de novo.

## Configuração (`.env`)

| Variável | Obrigatória | O que é |
|---|---|---|
| `EMAIL` | sim | e-mail da sua conta no Skoob |
| `PASSWORD` | não | sua senha, se você quiser deixá-la no arquivo; sem ela o programa pergunta na página. É o único caso em que a senha chega ao disco, e a linha fica vazia depois do login |
| `TOKEN_CLIENT` | sim, se não houver `PASSWORD` | token JWT copiado de uma sessão autenticada no navegador |
| `USERID` | não | código do seu perfil; lido e corrigido automaticamente |
| `SKOOB_USERNAME` | não | nome do seu perfil; lido e corrigido automaticamente |
| `SKOOB_REQUEST_DELAY` | não | segundos entre livros (padrão `2`) |
| `SKOOB_RETRY_INCOMPLETE_DAYS` | não | dias antes de procurar de novo o ISBN de um livro (padrão `7`) |
| `SKOOB_CHECKPOINT_EVERY` | não | livros entre gravações do JSON durante a exportação (padrão `10`; `0` desliga) |
| `LANGUAGE` | não | idioma dos textos: `en` ou `pt`; vazio pergunta na próxima execução e grava a resposta |

`EMAIL` é a única linha que vale a pena preencher à mão: a página já pede e grava o e-mail no primeiro login, e o menu do console usa essa linha como valor sugerido.

## Problemas comuns

| Mensagem / sintoma | Causa provável | O que fazer |
|---|---|---|
| o programa fecha na hora (Windows) | janela aberta por duplo clique em outro local | abra o **PowerShell** na pasta do executável, rode `.\\skoob-library-exporter.exe` e leia a última mensagem antes do “Press Enter to close” |
| o navegador não abriu | outro programa respondeu pelo endereço padrão | abra o endereço `http://127.0.0.1:...` que aparece na janela do console |
| token recusado pelo servidor | token expirado ou copiado errado | copie de novo do DevTools, ou volte para `EMAIL` + `PASSWORD` |
| pede a senha a cada execução | o token não foi gravado | confira se o `.env` está na pasta do programa e se o arquivo não está somente leitura |
| livros listados sem ISBN | a edição não tem ISBN cadastrado no Skoob | não é erro; o programa tenta de novo depois de `SKOOB_RETRY_INCOMPLETE_DAYS` dias |
| requisições falhando em sequência | o Skoob está limitando o ritmo | aumente `SKOOB_REQUEST_DELAY` (por exemplo `5`) no `.env` e rode de novo |

Erros na hora de instalar ou de fazer login estão na [instalação](installation.pt-BR.md#se-algo-falhar-na-instalação).

## Perguntas rápidas

**Preciso instalar Python?**
No Windows, não: o `.exe` já traz tudo o que o programa precisa. No Linux, sim, e a [instalação](installation.pt-BR.md#1-conferir-o-python) mostra como conferir e instalar.

**Rodar de novo baixa tudo outra vez?**
Não. Só os livros novos e os incompletos são buscados; os já completos são mantidos.

**Funciona por SSH ou sem interface gráfica?**
Sim, com `--terminal`: o programa roda no console, sem abrir navegador, e fala apenas com a API do Skoob. No modo normal ele serve uma página em `127.0.0.1`, que precisa de um navegador na mesma máquina.

**Posso usar a estante de outra pessoa?**
Não. O programa exporta somente a estante da conta com que você se autentica.
