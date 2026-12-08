# Disclaimer

Este documento explica o que o projeto é de verdade, o que ele faz com os seus dados e quais são os seus limites. Para instalar, veja a [instalação](installation.pt-BR.md); para usar, o [guia de uso](usage.pt-BR.md).

[English version](disclaimer.en-US.md) · [README](../README.md)

---

## O que este projeto é

- Um programa **pessoal**, com uma página local no navegador, mantido por uma pessoa ([Rodrigo Bernardi](https://github.com/rhobernardi)), sem empresa por trás e **sem garantia de funcionamento**.
- Um exportador da **sua própria** estante do Skoob, que usa a API do site com a sua conta autenticada.
- Código aberto, executado **na sua máquina**. A página que ele mostra roda em `127.0.0.1`, só neste computador, e não existe servidor na internet: não tem telemetria, não tem analytics e não envia os seus dados para ninguém.

## O que ele não é

- **Não é um scraper.** Ele não varre o site, não lê páginas públicas em massa, não contorna autenticação, captcha ou Cloudflare e não imita a navegação de um usuário anônimo.
- **Não acessa a estante de outras pessoas.** Exporta somente a biblioteca da conta com que você se autentica.
- **Não é o aplicativo oficial do Skoob** nem tem qualquer vínculo com o Skoob. É um projeto independente, feito por um usuário.
- **Não funciona sem conta.** Sem um login válido, o Skoob não entrega a estante, e o programa não tem de onde tirar os dados.
- **Não é um serviço.** Não existe hospedagem, banco de dados na nuvem nem conta em site nenhum: o único armazenamento é o arquivo JSON na pasta `out/`, no seu computador.

## Como ele fala com o Skoob

Todas as requisições vão para `prd-api.skoob.com.br`, com o token da sua conta, e nenhum outro servidor é contatado:

| O que é lido | Quando |
|---|---|
| a sua estante (lista completa de livros e status) | uma vez por exportação |
| as opções de cada livro (meta de leitura, formato, datas) | um pedido por livro que será buscado |
| o ISBN de cada livro | um pedido por livro que será buscado |
| o seu perfil (código de usuário e nome) | a cada execução |
| o login por e-mail e senha | somente quando não há um token válido |

O programa **não** lê a página de cada livro no site: ela está atrás do Cloudflare e o ISBN vem da API. Também não baixa capas, resenhas ou qualquer outro conteúdo.

## As suas credenciais e os seus dados

- O `.env` fica na sua máquina e está no `.gitignore` do projeto: ele nunca vai para o Git.
- O e-mail e a senha servem só para pedir um token ao próprio Skoob. Esse token é o que o programa usa para ler a estante e é ele que fica gravado no `.env`.
- **A senha só chega ao disco se você escrever `PASSWORD` no `.env`.** Sem essa linha, o programa pede a senha na página local (ou no terminal, com `--terminal`) quando o token não vale mais; o que você digita ali existe apenas na memória, durante a requisição, e não é gravado em lugar nenhum. Com essa linha preenchida, o programa a apaga do arquivo assim que o login devolve um token.
- O token expira em cerca de 30 dias. Renovar significa repetir o login (automático, se houver `PASSWORD`; pela página, se não houver).
- Os arquivos de `out/` contêm dados pessoais: o seu ID, o seu e-mail, o seu username do Skoob e o seu histórico de leitura. Não os publique nem os compartilhe sem antes renomear ou editar.
- Os arquivos CSV servem para importação e não trazem dados pessoais além do nome de identificação.

## Limites conhecidos

- **Livros sem ISBN no Skoob** não são um erro: eles aparecem no fim da execução com o ISBN vazio e o programa tenta de novo depois de `SKOOB_RETRY_INCOMPLETE_DAYS` dias. Você também pode trocar a edição do livro no site do Skoob por uma que tenha ISBN e exportar de novo.
- **O CSV preenche apenas as colunas que o Skoob tem** (título, autor, ISBN, nota, status, datas); as demais colunas do Goodreads ficam vazias.
- **Progresso de leitura** (páginas ou porcentagem) não é exportado: esse dado não vem da API usada pelo programa.
- **Autenticação** foi testada com e-mail e senha do Skoob. Outros meios de login (por exemplo, Skeelo) não foram testados, mas qualquer sessão autenticada no navegador pode fornecer o `TOKEN_CLIENT`.
- **A API não é sua** e pode mudar sem aviso: se o Skoob alterar endpoints ou bloquear o acesso, o programa pode parar de funcionar até ser atualizado.
- O ritmo padrão de 2 segundos entre livros (`SKOOB_REQUEST_DELAY`) existe para não sobrecarregar o Skoob. Use o programa com moderação e dentro dos termos de uso do site.
- **Sem garantia.** Faça backup do JSON de `out/`: ele é a única cópia dos seus dados.

## Melhorias planejadas

Ainda não implementadas — a lista está no [README](../README.md#melhorias-planejadas).

## Uso e responsabilidade

O programa é para uso pessoal, na sua própria conta. Quem o executa é responsável por cumprir os termos do Skoob e por guardar os arquivos gerados em local seguro.
