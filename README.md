# Catálogo legislativo Brasil

Portal de pesquisa de minutas cidadãs mantidas pelos próprios autores no GitHub. [Abrir o portal](https://tmureebe.github.io/catalogo-legislativo-brasil/) · [Gerador de fichas](https://tmureebe.github.io/catalogo-legislativo-brasil/gerador.html) · [Guia ilustrado de publicação](https://github.com/tmureebe/proposicao-legislativa-template/blob/main/docs/guia.md)

## Participação e critérios

A busca REST consulta `topic:proposicao-legislativa-br is:public fork:true`, incluindo forks. Uma proposição corresponde a um repositório público com o tópico, sem a marca administrativa de template. Sua árvore raiz no commit consultado do ramo padrão deve conter os arquivos regulares UTF-8 `proposicao.json` (até 16 KiB) e `texto.md` (até 256 KiB, com conteúdo além de espaços). A ficha deve obedecer ao [esquema v1](schema.json), com chaves únicas. Tema e autor são textos livres, esfera, situação e tipo usam as grafias do esquema. A inclusão independe de posição política, popularidade e filiação. A identidade do autor e a situação legislativa são autodeclaradas.

O gerador usa o mesmo `schema.json` publicado com o portal para montar o formulário e validar a ficha. Ele abre arquivos locais, mostra a prévia e permite copiar ou baixar o JSON. O navegador processa os dados sem enviar a ficha a um servidor.

O catálogo mantém a versão **1** da ficha. **Proposta de emenda** continua aceita como grafia legada e é apresentada e filtrada como **Proposta de emenda à Constituição (PEC)**. O gerador exporta a grafia atual após importar uma ficha antiga. Nenhum arquivo dos repositórios dos cidadãos é alterado pelo catálogo.

**Projeto de lei**, **Projeto de lei complementar** e **Projeto de resolução** mantêm suas denominações. A lista também inclui **Projeto de decreto legislativo (PDL)**, com o valor `Projeto de decreto legislativo` na ficha. **Outro** continua disponível para espécies fora da lista. A classificação descreve a minuta. O protocolo e a tramitação dependem das regras da casa legislativa competente. [Nomenclatura do Senado Federal](https://www25.senado.leg.br/web/atividade/simplificou/o-que-mudou) · [Regimento Interno da Câmara dos Deputados, arts. 100 e 109](https://www2.camara.leg.br/legin/fed/rescad/1989/resolucaodacamaradosdeputados-17-21-setembro-1989-320110-normaatualizada-pl.pdf#page=65).

O coletor lê arquivos pela API, resolve a versão uma vez por repositório e publica metadados, SHA e pendências em `catalogo.json`. O navegador pesquisa título, ementa, tema, tipo, esfera, situação e autor, ignorando caixa e acentos. Os cinco filtros se combinam. Texto e histórico abrem a versão consultada. Forks, issues e pull requests abrem as páginas atuais da fonte. Um repositório pode desabilitar issues.

## Operação e replicação

1. Faça um fork público deste catálogo ou publique o código em seu próprio repositório público, com ramo padrão `main`. Troque as referências ao portal e ao modelo em README e `site/criterios.html` se houver endereços próprios.
2. Em **Settings → Actions → General**, habilite Actions e permita as actions oficiais do GitHub. Em **Settings → Pages → Build and deployment → Source**, selecione **GitHub Actions**.
3. Na aba **Actions**, habilite os workflows do fork, abra **Atualizar catálogo → Run workflow** e escolha `main`. O job **publicar** fornece o endereço do ambiente `github-pages`. Confira o horário no rodapé e abra o índice JSON.
4. O workflow testa cada alteração e atualiza o site em pushes para `main`, manualmente e a cada seis horas, no minuto 23 UTC. Usa o token temporário do Actions e permissões de publicação somente no job de deploy. O consumidor do índice não precisa de token.
5. Para mudar critérios, versione o esquema, o validador e a página pública de regras. Mantenha o esquema e o validador do template em sincronia com as cópias do catálogo. O catálogo é independente do operador original e pode acompanhar o mesmo tópico. Licença do sistema: [Apache 2.0](LICENSE).

## Execução local

Requer Python 3.8+ e Node.js ou GJS para o teste JavaScript. A coleta precisa de HTTPS para a API. Para autenticação opcional, disponibilize `GITHUB_TOKEN` no ambiente local.

```sh
python3 -m unittest discover -s tests -v
python3 catalogar.py
python3 -m http.server 8000 --directory dist
```

Abra `http://localhost:8000/` para a consulta ou `http://localhost:8000/gerador.html` para o gerador. A geração local e a rotina do Pages usam o mesmo ponto de entrada. Os testes simulam a API e funcionam offline.

## Limites operacionais

A descoberta depende do índice de busca do GitHub e das cotas da API. Esta versão aborta a atualização se a busca indicar resultados incompletos, mais de 1.000 correspondências, divergência na contagem paginada ou esgotamento da cota. Nesses casos o Pages conserva a publicação anterior. Consulte o log de **gerar** e execute novamente após a renovação da cota. Acima do teto de busca, o coletor precisa ser ampliado com consultas particionadas. O agendamento pode atrasar; o GitHub pode suspendê-lo após 60 dias sem atividade em repositório público. Reative em **Actions**. [Busca REST](https://docs.github.com/en/rest/search/search) · [Agendamentos](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) · [Deploy no Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)

