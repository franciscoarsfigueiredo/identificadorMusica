# Identificador de Músicas

## Informações

A informação sobre a versão e a compatibilidade com o NVDA consta do manifesto do extra, acessível através da Loja de extras ou do gestor de extras.

[Descarregar a versão mais recente](https://github.com/franciscoarsfigueiredo/identificadorMusica/releases/latest/download/identificadorMusica.nvda-addon)

## Apresentação

Este extra permite identificar músicas que estão a tocar no computador, músicas captadas pelo microfone e ficheiros musicais. Permite também consultar os metadados da música em reprodução no Windows.

## Comandos de teclado

- NVDA+Shift+M: identificar música através da fonte de áudio configurada.
- NVDA+Shift+Alt+M: identificar o ficheiro selecionado no Explorador do Windows.

Os comandos podem ser alterados em Preferências, Definir comandos, na categoria Identificador de Músicas.

## Menu do extra

Pressione NVDA+N e entre em Ferramentas, Identificador de música.

- Configuração: alterar as preferências e as chaves de acesso.
- Identificar ficheiro: escolher um ficheiro musical e o serviço de identificação.
- Metadados do Windows: consultar a música em reprodução.
- Repetir pesquisa: pesquisar novamente a última gravação, escolhendo o serviço.
- Abrir pasta do Chromaprint: abrir a pasta onde deve colocar o fpcalc.exe.
- Abrir diagnóstico: abrir a pasta dos ficheiros de diagnóstico.
- Ajuda: abrir este documento.

## Configuração

### Fonte de áudio

Escolha Áudio do sistema para identificar música reproduzida no computador ou Microfone para identificar música ambiente. Neste último caso, escolha o dispositivo de entrada ou mantenha o microfone predefinido do Windows.

### Duração e serviço

Escolha Shazam, AudD ou ACRCloud como serviço de identificação de áudio. A duração da captação pode variar entre 10 e 120 segundos; o valor inicial é 15 segundos. AudD e ACRCloud recebem os primeiros 10 segundos da gravação.

A opção de pesquisa automática permite tentar outro serviço quando necessário. Para permitir pesquisas automáticas pagas, autorize individualmente AudD e ACRCloud. A escolha direta de um serviço pago também pode gerar custos.

## Serviços de identificação

### Shazam

Permite identificar áudio do sistema, do microfone e ficheiros musicais. Não exige uma chave API no extra. É utilizada uma interface não oficial através da biblioteca ShazamIO.

O campo de caminho do Python externo permite indicar python.exe ou py quando necessário.

### AcoustID

Destina-se à identificação de ficheiros musicais completos. Utiliza o Chromaprint (fpcalc.exe) para gerar uma impressão digital dos primeiros 120 segundos e envia também a duração total do ficheiro.

Registe uma aplicação para obter a chave API de aplicação.

[Registar aplicação no AcoustID](https://acoustid.org/new-application)

Obtenha também a chave de utilizador e introduza-a no campo correspondente. A partir de 1 de janeiro de 2027, esta chave é obrigatória.

[Obter chave de utilizador do AcoustID](https://acoustid.org/api-key)

Introduza as chaves na configuração do extra.

#### Instalar o Chromaprint

O fpcalc.exe não acompanha o extra. Descarregue o arquivo ZIP oficial para Windows de 64 bits (windows-x86_64), por exemplo a versão 1.6.2.

[Descarregar Chromaprint](https://github.com/acoustid/chromaprint/releases)

Descompacte o ZIP. No menu do extra, escolha Abrir pasta do Chromaprint e copie para essa pasta apenas o ficheiro fpcalc.exe.

Numa instalação normal do NVDA, a pasta é:

`%APPDATA%\nvda\identificadorMusica`

Numa versão portátil, a pasta identificadorMusica fica dentro da configuração ativa do NVDA. A opção do menu abre sempre a pasta correta.

Não é necessário reiniciar o NVDA. O executável permanece na pasta de configuração durante as atualizações do extra. Se atualizar de uma versão anterior, instale o executável neste novo local. Sem o executável, apenas a identificação por AcoustID fica indisponível.

### AudD

Permite identificar áudio do sistema ou do microfone. Crie uma conta e obtenha o token API no painel do serviço.

[Painel do AudD](https://dashboard.audd.io/)

Introduza o token no campo Token AudD. Consulte as condições e os custos na sua conta antes de utilizar o serviço.

### ACRCloud

Permite identificar áudio do sistema ou do microfone. Entre na consola e crie um projeto de reconhecimento de música com a base de dados ACRCloud Music, adequado a áudio gravado (Recorded Audio).

[Consola do ACRCloud](https://console.acrcloud.com/)

Copie os três dados do projeto para os campos correspondentes do extra: Host para Servidor ACRCloud, Access Key para Chave ACRCloud e Access Secret para Segredo ACRCloud.

Consulte as condições e os custos na sua conta antes de utilizar o serviço.

## Identificar música durante a reprodução

Configure a fonte de áudio e o serviço pretendido. Com a música a tocar, pressione NVDA+Shift+M e aguarde o resultado. Evite outras fontes de som durante a captação.

## Identificar um ficheiro musical

Selecione um ficheiro no Explorador do Windows e pressione NVDA+Shift+Alt+M. Se o extra não conseguir obter o ficheiro selecionado, abre uma janela para o escolher.

Também pode utilizar a opção Identificar ficheiro no menu do extra.

Escolha AcoustID ou Shazam e aguarde o resultado. O ficheiro original não é alterado.

## Metadados do Windows

Com a música a tocar, escolha Metadados do Windows no menu do extra. Esta opção consulta a sessão multimédia atual através do PowerShell, sem captar áudio. Depende do suporte do leitor multimédia e das políticas do Windows.

## Resultados

A janela de resultados apresenta o título, o intérprete e a pontuação de correspondência, quando disponibilizada pelo serviço. Utilize Copiar informação para copiar o resultado ou Fechar para sair.

## Diagnóstico e privacidade

A opção Abrir diagnóstico dá acesso à gravação audio.wav e aos ficheiros diagnostico.json e diagnostico-ficheiro.json, quando existentes.

As configurações são guardadas no ficheiro identificadorMusica.json, na pasta de configuração do NVDA. Numa instalação normal, o caminho é `%APPDATA%\nvda\identificadorMusica.json`.

As chaves API são guardadas localmente em texto simples. Não partilhe este ficheiro. O áudio é enviado aos serviços de reconhecimento acústico escolhidos; o AcoustID recebe a impressão digital e a duração do ficheiro. A gravação permanece localmente disponível para repetir a pesquisa.

## Licenças

O código original do extra utiliza a licença GNU GPL versão 2 ou posterior. Os componentes de terceiros mantêm as suas próprias licenças.

[Licença GPL](../../COPYING.txt)

[Avisos de terceiros](../licenses/THIRD-PARTY-NOTICES.txt)

O extra inclui componentes de terceiros. Os serviços de reconhecimento têm condições de utilização próprias.

[Consultar licenças de terceiros](../licenses/index.html)

## Alterações

### Versão 2.0

Tradução da interface para inglês e ajuda no idioma do NVDA; sem alterações no reconhecimento musical.

Preparação da primeira edição pública; sem alterações no reconhecimento musical.

### Versão 1.7.6

Encerramento dos processos externos, autenticação AcoustID por cabeçalhos e proteção dos diagnósticos.

### Versão 1.7.5

Chromaprint instalado separadamente numa pasta fixa da configuração do NVDA. Nova opção de menu para abrir a pasta; removido o campo de caminho do executável.

### Versão 1.7.4

Reorganização da ajuda e dos avisos de licenças. Sem alterações funcionais.

### Versão 1.7.3

Correção da gestão do foco nas janelas de escolha do ficheiro, do serviço e de repetição de pesquisa.

### Versões 1.7 a 1.7.2

Introdução de AudD, ACRCloud, identificação de ficheiros e metadados do Windows. Melhoria dos resultados AcoustID e correção do manifesto de instalação.
