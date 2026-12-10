function conferir(condicao, descricao) {
  if (!condicao) throw new Error(descricao);
}

const tipo = esquema.properties.tipo;
const pec = "Proposta de emenda à Constituição (PEC)";
const antiga = {...exemplo, tipo: "Proposta de emenda"};
const importada = lerFicha(JSON.stringify(antiga));
conferir(errosDaFicha(esquema, importada).length === 0, "Ficha antiga válida");
conferir(opcoesDoCampo(tipo).includes(pec), "PEC disponível");
conferir(!opcoesDoCampo(tipo).includes(antiga.tipo), "Grafia antiga fora do menu");
conferir(opcoesDoCampo(tipo).includes("Projeto de decreto legislativo"), "PDL disponível");
conferir(opcoesDoCampo(esquema.properties.versao).join() === "1", "Versão fixa");

const atual = textoDaFicha(esquema, importada);
conferir(JSON.parse(atual).tipo === pec, "Exportação usa a grafia atual");
const pdl = textoDaFicha(esquema, {...exemplo, tipo: "Projeto de decreto legislativo"});
for (const [campos, valido] of [
  [{titulo: "🗳".repeat(180)}, true],
  [{titulo: "🗳".repeat(181)}, false],
  [{titulo: "\u001c\u0085\u00a0"}, false],
  [{titulo: "\uFEFF"}, true],
  [{titulo: "\uD800"}, false],
  [{titulo: undefined}, false],
  [{titulo: 42}, false],
  [{tema: ""}, false],
  [{tipo: "Tipo inexistente"}, false],
  [{versao: "2"}, false],
  [{outro: ""}, false],
]) {
  conferir((errosDaFicha(esquema, {...exemplo, ...campos}).length === 0) === valido, JSON.stringify(campos));
}
conferir(errosDaFicha(esquema, []).length > 0, "Rejeita uma lista");
conferir(lerFicha('{"titulo":"{ texto \\"titulo\\": }"}').titulo.includes("titulo"), "Aspas no texto");
let rejeitouRepetida = false;
try {
  lerFicha('{"titulo":"a","tit\\u0075lo":"b"}');
} catch (erro) {
  rejeitouRepetida = erro.message.includes("repetidas");
}
conferir(rejeitouRepetida, "Rejeita chaves equivalentes após decodificar");
const saida = JSON.stringify({antiga: JSON.stringify(antiga), atual, pdl});
if (typeof print === "function") print(saida);
else console.log(saida);
