// Demo local da pontos-94-104-api: nucleo espelhado da API, contrato testado.
const DIAS_POR_ANO = 365.2425;
function pontosExigidos(sexo, ano) {
  const base = sexo === "feminino" ? 86 : 96;
  const teto = sexo === "feminino" ? 100 : 105;
  return Math.min(teto, base + Math.max(0, ano - 2019));
}
function idadeMinimaMeses(sexo, ano) {
  const base = sexo === "feminino" ? 56 * 12 : 61 * 12;
  const teto = sexo === "feminino" ? 62 * 12 : 65 * 12;
  return Math.min(teto, base + 6 * Math.max(0, ano - 2019));
}
function paraData(texto, campo) {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(String(texto))) throw new Error(campo + ": informe a data, por exemplo 10/03/1967.");
  const d = new Date(texto + "T00:00:00Z");
  if (Number.isNaN(d.getTime()) || d.toISOString().slice(0, 10) !== texto) throw new Error(campo + ": data invalida.");
  return d;
}
function somarDias(data, dias) { const d = new Date(data.getTime()); d.setUTCDate(d.getUTCDate() + dias); return d; }
function iso(data) { return data.toISOString().slice(0, 10); }
function consultar(entrada) {
  const sexo = entrada.sexo;
  if (sexo !== "feminino" && sexo !== "masculino") throw new Error("Sexo: escolha feminino ou masculino.");
  const nascimento = paraData(entrada.dataNascimento, "Nascimento");
  const referencia = paraData(entrada.dataReferencia || "2027-01-01", "Referencia");
  const tempo = entrada.tempoContribuicaoDias;
  if (!Number.isInteger(tempo) || tempo < 0 || tempo > 60 * 366) throw new Error("Contribuicao: informe dias entre 0 e 21960.");
  if (nascimento >= referencia) throw new Error("Nascimento: precisa ser anterior a referencia.");
  const projeta = entrada.projetaContribuicao !== false;
  const minimaAnos = sexo === "feminino" ? 30 : 35;
  const contribuicaoEm = (quando) => projeta
    ? Math.max(0, tempo + Math.round((quando - referencia) / 86400000)) : tempo;
  const idadeDias = (quando) => Math.round((quando - nascimento) / 86400000);
  const pontosEm = (quando) => (idadeDias(quando) + contribuicaoEm(quando)) / DIAS_POR_ANO;
  const fechaPontos = (quando, fixa) =>
    contribuicaoEm(quando) >= minimaAnos * DIAS_POR_ANO &&
    pontosEm(quando) >= (fixa || pontosExigidos(sexo, quando.getUTCFullYear()));
  const fechaIdade = (quando) =>
    contribuicaoEm(quando) >= minimaAnos * DIAS_POR_ANO &&
    idadeDias(quando) / DIAS_POR_ANO * 12 >= idadeMinimaMeses(sexo, quando.getUTCFullYear());
  const primeira = (criterio) => {
    let quando = referencia;
    for (let i = 0; i <= 45 * 366; i += 1) {
      if (criterio(quando)) return quando;
      quando = somarDias(quando, 1);
    }
    return null;
  };
  const fim2026 = paraData("2026-12-31", "Referencia");
  const fechou2026 = fechaPontos(fim2026, pontosExigidos(sexo, 2026));
  const data2027 = primeira((q) => fechaPontos(q, pontosExigidos(sexo, 2027)));
  const dataPontos = primeira((q) => fechaPontos(q));
  const dataIdade = primeira(fechaIdade);
  const candidatas = [dataPontos, dataIdade].filter(Boolean);
  const maisCedo = candidatas.length ? new Date(Math.min(...candidatas.map((d) => d.getTime()))) : null;
  const pontos = pontosEm(referencia);
  const exigencia = pontosExigidos(sexo, referencia.getUTCFullYear());
  const faltaContribuicao = Math.max(0, Math.round(minimaAnos * DIAS_POR_ANO - contribuicaoEm(referencia)));
  const avisos = [];
  if (!fechou2026) avisos.push("A regra de 2026 nao fechou ate 31/12/2026 nesta projecao: vale a exigencia nova de 01/01/2027.");
  if (!projeta) avisos.push("Projecao sem novas contribuicoes: so a idade avanca.");
  if (faltaContribuicao) avisos.push("Faltam " + faltaContribuicao + " dias para a contribuicao minima de " + minimaAnos + " anos.");
  avisos.push("Nao substitui o Meu INSS: confira o tempo reconhecido no CNIS antes de protocolar.");
  const arred = (v) => Math.round(v * 10000) / 10000;
  return {
    sexo, data_nascimento: iso(nascimento), data_referencia: iso(referencia),
    projeta_contribuicao: projeta,
    idade_anos: arred(idadeDias(referencia) / DIAS_POR_ANO),
    tempo_contribuicao_dias: contribuicaoEm(referencia),
    tempo_contribuicao_anos: arred(contribuicaoEm(referencia) / DIAS_POR_ANO),
    contribuicao_minima_anos: minimaAnos, falta_contribuicao_dias: faltaContribuicao,
    pontos_atuais: arred(pontos), pontos_exigidos_ano_referencia: exigencia,
    falta_pontos: arred(Math.max(0, exigencia - pontos)),
    regra_pontos_fechada_na_referencia: fechaPontos(referencia),
    regra_2026: { pontos_exigidos: pontosExigidos(sexo, 2026),
      pontos_em_2026_12_31: arred(pontosEm(fim2026)), fechada_ate_2026_12_31: fechou2026 },
    regra_2027: { pontos_exigidos: pontosExigidos(sexo, 2027),
      data_fechamento: data2027 ? iso(data2027) : null },
    data_fechamento_pontos: dataPontos ? iso(dataPontos) : null,
    idade_progressiva: { idade_minima_meses_ano_referencia: idadeMinimaMeses(sexo, referencia.getUTCFullYear()),
      idade_minima_anos_ano_referencia: idadeMinimaMeses(sexo, referencia.getUTCFullYear()) / 12,
      data_fechamento: dataIdade ? iso(dataIdade) : null },
    fechamento_mais_cedo: { via: maisCedo ? (dataPontos && maisCedo.getTime() === dataPontos.getTime() ? "pontos" : "idade_progressiva") : null,
      data: maisCedo ? iso(maisCedo) : null },
    vigencia: "Regra de pontos de 94 (mulheres) e 104 (homens) desde 01/01/2027; idade minima progressiva de 60 e 65 anos em 2027.",
    fundamento: "Emenda Constitucional 103/2019, art. 15 (pontos) e art. 16 (idade minima progressiva).",
    fontes: ["ec-103-2019-art-15-16", "analise-mercado-2026-12-31"], avisos,
    versao_dados: "2026.12.31",
  };
}
if (typeof module !== "undefined" && module.exports) {
  module.exports = { consultar, pontosExigidos, idadeMinimaMeses };
}
if (typeof document !== "undefined") {
  const $ = (id) => document.getElementById(id);
  const exemplos = {
    fechou: { sexo: "feminino", nascimento: "1967-01-01", anos: 34, referencia: "2027-01-01", projeta: true },
    quase: { sexo: "feminino", nascimento: "1968-06-15", anos: 32, referencia: "2027-01-01", projeta: true },
    homem: { sexo: "masculino", nascimento: "1962-06-15", anos: 38, referencia: "2027-01-01", projeta: true },
    semprojecao: { sexo: "masculino", nascimento: "1963-01-01", anos: 36, referencia: "2027-01-01", projeta: false },
  };
  function dataBr(texto) { return texto ? texto.split("-").reverse().join("/") : "não fecha nesta projeção"; }
  function atualizar() {
    const erro = $("erro");
    $("carregando").hidden = true;
    document.querySelector(".resultado").setAttribute("aria-busy", "false");
    try {
      const anos = Number($("contribuicao-anos").value);
      if (!Number.isInteger(anos) || anos < 0 || anos > 60) throw new Error("Contribuição: informe anos inteiros de 0 a 60.");
      const r = consultar({
        sexo: $("sexo").value, dataNascimento: $("nascimento").value,
        tempoContribuicaoDias: anos * 365, dataReferencia: $("referencia").value,
        projetaContribuicao: $("projeta").checked,
      });
      erro.hidden = true;
      const pct = Math.min(100, Math.round(r.pontos_atuais / r.pontos_exigidos_ano_referencia * 100));
      $("medidor").style.setProperty("--pct", pct + "%");
      $("medidor").setAttribute("aria-label", "Medidor de pontos: " + pct + " por cento da exigência");
      $("pontos-grande").textContent = r.pontos_atuais.toFixed(2).replace(".", ",");
      $("pontos-meta").textContent = "de " + r.pontos_exigidos_ano_referencia + " pontos";
      $("fase").textContent = r.regra_2026.fechada_ate_2026_12_31
        ? "Fechou a regra de 2026 com " + r.regra_2026.pontos_em_2026_12_31.toFixed(2).replace(".", ",") + " pontos em 31/12/2026."
        : "Não fechou em 2026. A conta de 2027 fecha em " + dataBr(r.regra_2027.data_fechamento) + ".";
      $("pontos").textContent = r.pontos_atuais.toFixed(2).replace(".", ",");
      $("exigencia").textContent = r.pontos_exigidos_ano_referencia + " pontos";
      $("regra-2026").textContent = r.regra_2026.fechada_ate_2026_12_31 ? "fechada" : "não fechou";
      $("fecha-2027").textContent = dataBr(r.regra_2027.data_fechamento);
      $("fecha-idade").textContent = dataBr(r.idade_progressiva.data_fechamento);
      $("mais-cedo").textContent = r.fechamento_mais_cedo.data
        ? dataBr(r.fechamento_mais_cedo.data) + " (" + (r.fechamento_mais_cedo.via === "pontos" ? "pontos" : "idade") + ")"
        : "não fecha nesta projeção";
      $("fundamento").textContent = "Fundamento: " + r.fundamento;
      $("avisos").replaceChildren(...r.avisos.map((texto) => {
        const item = document.createElement("li"); item.textContent = texto; return item;
      }));
      $("json-resposta").textContent = JSON.stringify(r, null, 2);
    } catch (e) {
      erro.textContent = e.message; erro.hidden = false;
      $("fase").textContent = "Confira os dados da conta para ver a resposta.";
    }
  }
  document.querySelectorAll("[data-exemplo]").forEach((botao) => {
    botao.addEventListener("click", () => {
      const ex = exemplos[botao.dataset.exemplo];
      $("sexo").value = ex.sexo; $("nascimento").value = ex.nascimento;
      $("contribuicao-anos").value = ex.anos; $("referencia").value = ex.referencia;
      $("projeta").checked = ex.projeta; atualizar();
    });
  });
  ["sexo", "nascimento", "contribuicao-anos", "referencia", "projeta"].forEach((id) => {
    $(id).addEventListener("input", atualizar); $(id).addEventListener("change", atualizar);
  });
  atualizar();
}
