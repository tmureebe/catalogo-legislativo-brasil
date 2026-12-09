const porId = id => document.getElementById(id);
function elemento(tag, texto) {
  const el = document.createElement(tag);
  el.textContent = texto;
  return el;
}
function cartao(p) {
  const el = document.createElement("article");
  el.append(elemento("small", [p.esfera,p.tipo,p.situacao].join(" · ")), elemento("h2",p.titulo),
    elemento("p",p.ementa), elemento("p",p.autor+" · "+p.tema+" · "+p.repositorio));
  const nav = document.createElement("nav");
  nav.setAttribute("aria-label", "Acessar " + p.titulo);
  for (const [titulo,url] of Object.entries(destinos(p))) {
    const a = elemento("a",titulo);
    a.href = url;
    nav.append(a);
  }
  el.append(nav);
  return el;
}
async function iniciar() {
  const resposta = await fetch("catalogo.json");
  if (!resposta.ok) throw Error();
  const dados = await resposta.json();
  const controles = {};
  for (const [campo,titulo] of Object.entries(campos)) {
    const label = elemento("label",titulo);
    const sel = document.createElement("select");
    sel.add(new Option("Todos",""));
    const valores = new Set(dados.proposicoes.map(p => p[campo]));
    for (const valor of [...valores].sort((a,b)=>a.localeCompare(b,"pt-BR"))) sel.add(new Option(valor,valor));
    controles[campo] = sel;
    label.append(sel);
    porId("filtros").append(label);
  }
  function mostrar() {
    const filtros = Object.fromEntries(Object.entries(controles).map(([c,s])=>[c,s.value]));
    const lista = selecionar(dados.proposicoes,porId("busca").value,filtros);
    porId("status").textContent = lista.length ? "Proposições encontradas: "+lista.length :
      dados.proposicoes.length ? "Nenhuma proposição corresponde à consulta." : "Nenhuma proposição catalogada nesta atualização.";
    porId("resultados").replaceChildren(...lista.map(cartao));
  }
  porId("consulta").onsubmit = e => e.preventDefault();
  porId("consulta").oninput = mostrar;
  porId("consulta").onreset = () => setTimeout(mostrar,0);
  porId("data").textContent = "Última coleta: "+new Date(dados.atualizado).toLocaleString("pt-BR");
  mostrar();
}
iniciar().catch(()=>{porId("status").textContent="Falha ao carregar o índice. Recarregue a página para tentar novamente.";});
