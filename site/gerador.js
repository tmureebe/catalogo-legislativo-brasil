const porId = id => document.getElementById(id);
const ficha = porId("ficha");
const importar = porId("importar");
const mensagem = porId("mensagem");
const previa = porId("previa");
const copiar = porId("copiar");
const baixar = porId("baixar");

function criarCampo(campo, regra, obrigatorio) {
  const bloco = document.createElement("div");
  const rotulo = document.createElement("label");
  const ajuda = document.createElement("small");
  const opcoes = opcoesDoCampo(regra);
  const controle = document.createElement(opcoes ? "select" : "textarea");
  rotulo.htmlFor = controle.id = "ficha-" + campo;
  rotulo.textContent = regra.title ?? campo;
  ajuda.id = controle.id + "-ajuda";
  ajuda.textContent = regra.description ?? "";
  if ("maxLength" in regra) ajuda.textContent += ` Até ${regra.maxLength} caracteres.`;
  controle.setAttribute("aria-describedby", ajuda.id);
  controle.required = obrigatorio;
  if (opcoes) {
    if (!("const" in regra)) controle.add(new Option("Selecione", ""));
    for (const opcao of opcoes) controle.add(new Option(opcao, opcao));
  } else {
    controle.rows = regra["x-rows"] ?? 1;
  }
  bloco.append(rotulo, controle, ajuda);
  porId("campos-ficha").append(bloco);
  return controle;
}

function exibirPrevia(texto) {
  previa.value = texto;
  copiar.disabled = baixar.disabled = !texto;
}

async function iniciarGerador() {
  const esquema = await carregarEsquema();
  const camposFicha = Object.entries(esquema.properties);
  const controles = Object.fromEntries(camposFicha.map(([campo, regra]) =>
    [campo, criarCampo(campo, regra, esquema.required.includes(campo))]));
  let revisao = 0;

  function limparErros() {
    for (const controle of Object.values(controles)) controle.removeAttribute("aria-invalid");
  }

  function gerar() {
    limparErros();
    exibirPrevia("");
    const dados = Object.fromEntries(camposFicha.map(([campo]) => [campo, controles[campo].value]));
    const erros = errosDaFicha(esquema, dados);
    if (erros.length) {
      for (const [campo] of erros) controles[campo]?.setAttribute("aria-invalid", "true");
      const [campo, explicacao] = erros[0];
      mensagem.textContent = campo ? `${esquema.properties[campo].title} — ${explicacao}` : explicacao;
      controles[campo]?.focus();
      return false;
    }
    const texto = textoDaFicha(esquema, dados);
    if (new TextEncoder().encode(texto).length > esquema["x-maxBytes"]) {
      mensagem.textContent = "O arquivo ficou maior que o permitido. Encurte os textos.";
      return false;
    }
    exibirPrevia(texto);
    mensagem.textContent = "Ficha válida. Você pode copiar ou baixar o arquivo.";
    return true;
  }

  ficha.addEventListener("submit", evento => {
    evento.preventDefault();
    gerar();
  });
  porId("campos-ficha").addEventListener("input", evento => {
    revisao++;
    evento.target.removeAttribute("aria-invalid");
    exibirPrevia("");
    mensagem.textContent = "Gere uma nova prévia para conferir as alterações.";
  });
  importar.addEventListener("change", async () => {
    const arquivo = importar.files[0];
    if (!arquivo) return;
    importar.value = "";
    const leitura = ++revisao;
    try {
      if (arquivo.size > esquema["x-maxBytes"]) throw new Error("O arquivo excede o tamanho permitido.");
      const bytes = await arquivo.arrayBuffer();
      if (leitura !== revisao) return;
      const texto = new TextDecoder("utf-8", {fatal: true, ignoreBOM: true}).decode(bytes);
      const dados = lerFicha(texto);
      const erros = errosDaFicha(esquema, dados);
      if (erros.length) {
        const [campo, explicacao] = erros[0];
        throw new Error(campo ? `${esquema.properties[campo].title} — ${explicacao}` : explicacao);
      }
      const atualizado = camposFicha.some(([campo, regra]) => valorAtual(regra, dados[campo]) !== dados[campo]);
      for (const [campo, regra] of camposFicha) {
        controles[campo].value = valorAtual(regra, dados[campo]) ?? "";
      }
      if (gerar()) {
        mensagem.textContent = atualizado
          ? "Ficha importada. A denominação antiga foi atualizada na prévia."
          : "Ficha importada. Edite os campos ou baixe a ficha.";
      }
    } catch (erro) {
      if (leitura !== revisao) return;
      const motivo = erro instanceof SyntaxError || erro instanceof TypeError
        ? "Use um arquivo JSON válido em UTF-8."
        : erro.message;
      mensagem.textContent = `Falha ao importar. ${motivo}`;
    }
  });

  copiar.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(previa.value);
      mensagem.textContent = "JSON copiado.";
    } catch {
      previa.focus();
      previa.select();
      mensagem.textContent = "Use o comando de copiar do navegador para copiar o texto selecionado.";
    }
  });
  baixar.addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob([previa.value], {type: "application/json"}));
    const link = document.createElement("a");
    link.href = url;
    link.download = "proposicao.json";
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });

  ficha.hidden = porId("saida").hidden = false;
  mensagem.textContent = "";
}

iniciarGerador().catch(() => {
  mensagem.textContent = "Falha ao carregar o formulário. Recarregue a página para tentar novamente.";
});
