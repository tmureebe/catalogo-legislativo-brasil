async function carregarEsquema() {
  const resposta = await fetch("schema.json");
  if (!resposta.ok) throw new Error("Falha ao carregar o esquema.");
  return resposta.json();
}

function temChave(objeto, chave) {
  return Object.prototype.hasOwnProperty.call(objeto, chave);
}

function valorAtual(regra, valor) {
  const aliases = regra["x-aliases"] || {};
  return temChave(aliases, valor) ? aliases[valor] : valor;
}

function opcoesDoCampo(regra) {
  if ("const" in regra) return [regra.const];
  if ("enum" in regra) return [...new Set(regra.enum.map(valor => valorAtual(regra, valor)))];
  return null;
}

function errosDaFicha(esquema, ficha) {
  if (ficha === null || typeof ficha !== "object" || Array.isArray(ficha)) {
    return [["", "A ficha precisa ser um objeto JSON."]];
  }
  const erros = [];
  if (esquema.additionalProperties === false && Object.keys(ficha).some(campo => !temChave(esquema.properties, campo))) {
    erros.push(["", "A ficha contém campos que não estão no esquema."]);
  }
  for (const [campo, regra] of Object.entries(esquema.properties)) {
    const valor = temChave(ficha, campo) ? ficha[campo] : undefined;
    if (valor === undefined && !esquema.required.includes(campo)) continue;
    if (typeof valor !== "string" || /[\uD800-\uDFFF]/u.test(valor)) {
      erros.push([campo, "Informe um texto válido."]);
      continue;
    }
    const tamanho = [...valor].length;
    if (tamanho < (regra.minLength || 0) || (regra.pattern && !new RegExp(regra.pattern, "u").test(valor))) {
      erros.push([campo, "Preencha este campo."]);
    } else if ("maxLength" in regra && tamanho > regra.maxLength) {
      erros.push([campo, `Use até ${regra.maxLength} caracteres.`]);
    } else if ((regra.enum && !regra.enum.includes(valor)) || ("const" in regra && valor !== regra.const)) {
      erros.push([campo, "Escolha uma opção da lista."]);
    }
  }
  return erros;
}

function textoDaFicha(esquema, ficha) {
  const atual = Object.fromEntries(Object.entries(esquema.properties)
    .filter(([campo]) => temChave(ficha, campo))
    .map(([campo, regra]) => [campo, valorAtual(regra, ficha[campo])]));
  return JSON.stringify(atual, null, 2) + "\n";
}

function lerFicha(texto) {
  const ficha = JSON.parse(texto);
  // JSON.parse mantém só a última ocorrência. Confira as chaves da raiz no texto original.
  const chaves = new Set();
  let nivel = 0;
  for (const [token, chave] of texto.matchAll(/("(?:[^"\\]|\\.)*")(?=\s*:)|"(?:[^"\\]|\\.)*"|[{}\[\]]/g)) {
    if (chave && nivel === 1) {
      const nome = JSON.parse(chave);
      if (chaves.has(nome)) throw new Error("A ficha contém chaves repetidas.");
      chaves.add(nome);
    } else if (token === "{" || token === "[") {
      nivel++;
    } else if (token === "}" || token === "]") {
      nivel--;
    }
  }
  return ficha;
}
