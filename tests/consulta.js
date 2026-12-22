const p = {titulo:"Acesso à cultura",ementa:"Bibliotecas públicas",tema:"Cultura",tipo:"Projeto de lei",esfera:"Municipal",autor:"Ana",situacao:"Rascunho",repositorio:"ana/acervo",commit:"a".repeat(40)};
const q = {...p,titulo:"Saúde",tema:"Saúde",autor:"Bia",esfera:"Federal"};
function conferir(condicao, descricao) { if (!condicao) throw Error(descricao); }
conferir(selecionar([p,q],"PUBLICAS acesso",{}).length === 1,"Busca por termos sem acentos");
for (const campo of Object.keys(campos)) {
  conferir(selecionar([p],"",{[campo]:p[campo]}).length === 1,campo);
  conferir(selecionar([p],"",{[campo]:"valor ausente"}).length === 0,campo);
}
conferir(selecionar([p,q],"",{tema:"Cultura",autor:"Bia"}).length === 0,"Interseção");
conferir(selecionar([p,q],"",{}).length === 2,"Limpar");
const links = Object.values(destinos(p));
conferir(destinos(p)["Abrir repositório"] === "https://github.com/ana/acervo", "Repositório da proposição");
for (const sufixo of ["/blob/"+p.commit+"/texto.md","/commits/"+p.commit+"/texto.md","/forks","/issues","/pulls"]) {
  conferir(links.includes("https://github.com/ana/acervo"+sufixo),sufixo);
}

