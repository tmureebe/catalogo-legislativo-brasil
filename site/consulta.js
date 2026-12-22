const campos = {tema:"Tema", tipo:"Tipo de proposição", esfera:"Esfera legislativa", autor:"Autor", situacao:"Situação"};
function normalizar(valor) {
  return valor.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLocaleLowerCase("pt-BR");
}
function selecionar(itens, busca, filtros) {
  const termos = normalizar(busca.trim()).split(/\s+/);
  return itens.filter(item => {
    const texto = normalizar([item.titulo, item.ementa, ...Object.keys(campos).map(c => item[c])].join(" "));
    return termos.every(t => texto.includes(t)) &&
      Object.entries(filtros).every(([campo, valor]) => !valor || item[campo] === valor);
  });
}
function destinos(item) {
  const base = "https://github.com/" + item.repositorio.split("/").map(encodeURIComponent).join("/");
  return {"Abrir repositório":base, "Texto integral":base+"/blob/"+item.commit+"/texto.md", "Histórico":base+"/commits/"+item.commit+"/texto.md",
    "Forks":base+"/forks", "Issues":base+"/issues", "Pull requests":base+"/pulls"};
}
if (typeof module !== "undefined") module.exports = {selecionar, destinos, campos};
