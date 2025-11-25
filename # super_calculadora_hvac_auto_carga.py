# super_calculadora_hvac_auto_carga.py

from dataclasses import dataclass
from typing import Optional, List


# =========================================================
# BLOCO 0 - FORMULÁRIO DE ENTRADA (VOCÊ PREENCHE APENAS DADOS BRUTOS)
# =========================================================

VALORES_PROJETO = {
    # Identificação
    "nome_ambiente": "UTI Pediátrica 01",
    "id_uta": "UTA_01",

    # Geometria
    "area_m2": 60.0,             # área do ambiente [m²]
    "pe_direito_m": 3.0,         # pé-direito [m]

    # Ocupação
    "n_pessoas": 4,              # nº de pessoas típicas (paciente + equipe)

    # Iluminação
    "n_lampadas": 6,             # nº de luminárias
    "pot_lampada_W": 40.0,       # potência de cada lâmpada [W]

    # Equipamentos
    "pot_equipamentos_W": 1500.0,  # potência aproximada dos equipamentos [W]

    # Envoltória (simplificado) - carga sensível média da casca [W/m²]
    # (pode ser 15~30 W/m² em ambientes internos, ou valor que você adotar)
    "carga_envelope_W_m2": 20.0,

    # Temperaturas de projeto (VOCÊ NÃO CALCULA ΔT, O CÓDIGO CALCULA)
    "temperatura_interna_C": 22.0,     # temp. desejada no ambiente [°C]
    "temperatura_insuflacao_C": 16.0,  # temp. do ar insuflado [°C]

    # Difusores de insuflação
    "n_difusores_insuf": 4,
    "area_face_insuf_m2": 0.16,       # ex.: 0,4 x 0,4 m

    # Difusores / grades de retorno
    "n_difusores_retorno": 2,
    "area_face_retorno_m2": 0.20,

    # Pontos de exaustão
    "n_pontos_exaustao": 0,
    "area_face_exaustao_m2": 0.00,

    # Se quiser forçar ACH maior que o mínimo da norma, pode colocar aqui.
    # Se não quiser, deixe como None e ele usa o mínimo da NBR 7256.
    "ach_total_projeto": None,
}


# =========================================================
# BLOCO NORMATIVO (EU TE ENTREGO PREENCHIDO POR AMBIENTE)
# =========================================================
# ATENÇÃO: os valores abaixo são APENAS exemplo.
# Em projeto real, eu te envio um bloco NBR específico para o ambiente
# e você cola aqui no lugar deste.

VALORES_NBR_7256 = {
    "codigo_ambiente_norma": "UTI_PEDIATRICA",

    # EXEMPLOS (não usar em projeto real sem conferir na NBR 7256)
    "ach_total_min": 8.0,            # trocas/h mínimas totais
    "ach_ar_exterior_min": 2.0,      # trocas/h mínimas de ar exterior
    "fracao_ar_exterior_min": 0.25,  # fração mínima de ar exterior

    "exige_exaustao": False,
    "ach_exaustao": 0.0,

    "pressurizacao": "positiva",

    "ref_nbr": "NBR 7256:2022 - Tabela A.x - UTI Pediátrica (EXEMPLO)",
    "ref_rdc50": "RDC 50/2002 - Anexo I - item xx.x (EXEMPLO)",
}


# =========================================================
# BLOCO 0.1 - PARÂMETROS DE ENGENHARIA (CONSTANTES)
# =========================================================
# Aqui você pode ajustar os valores padrão se quiser,
# mas não precisa fazer cálculo manual.

GANHO_SENSIVEL_POR_PESSOA_W = 75.0      # pessoa em repouso/leve atividade [W sensível]
FATOR_USO_ILUMINACAO = 1.0              # 1.0 = 100% carga ligada
FATOR_USO_EQUIPAMENTOS = 0.8            # 80% da potência nominal em média


# =========================================================
# BLOCO 1 - MODELOS DE DADOS
# =========================================================

@dataclass
class DadosNormativosAmbiente:
    codigo_ambiente: str
    ach_total_min: float
    ach_ar_exterior_min: float
    fracao_ar_exterior_min: float
    exige_exaustao: bool
    ach_exaustao: float
    pressurizacao: str
    ref_nbr: str
    ref_rdc50: Optional[str] = None


@dataclass
class ParametrosProjetoAmbiente:
    nome_ambiente: str
    id_uta: str
    area_m2: float
    pe_direito_m: float
    n_pessoas: int
    n_lampadas: int
    pot_lampada_W: float
    pot_equipamentos_W: float
    carga_envelope_W_m2: float
    temperatura_interna_C: float
    temperatura_insuflacao_C: float
    n_difusores_insuf: int
    area_face_insuf_m2: float
    n_difusores_retorno: int
    area_face_retorno_m2: float
    n_pontos_exaustao: int
    area_face_exaustao_m2: float
    ach_total_projeto: Optional[float]


@dataclass
class ResultadoVazoesAmbiente:
    nome_ambiente: str
    id_uta: str
    volume_m3: float

    # Carga térmica
    carga_sensivel_total_W: float
    carga_sensivel_total_kW: float

    # ACH e vazões
    ach_total_normativo: float
    q_insuf_norm_m3h: float
    q_insuf_por_carga_m3h: float
    ach_total_utilizado: float
    q_insuf_projeto_m3h: float
    q_ar_exterior_m3h: float
    q_exaustao_m3h: float
    q_retorno_m3h: float

    dados_normativos: DadosNormativosAmbiente


@dataclass
class ResultadoDifusoresAmbiente:
    vazoes_insuf_por_difusor_m3h: List[float]
    velocidades_insuf_face_ms: List[float]
    vazoes_retorno_por_difusor_m3h: List[float]
    velocidades_retorno_face_ms: List[float]
    vazoes_exaustao_por_ponto_m3h: List[float]
    velocidades_exaustao_face_ms: List[float]


# =========================================================
# BLOCO 2 - MONTAGEM DOS PARÂMETROS
# =========================================================

def montar_parametros_projeto(val_proj: dict) -> ParametrosProjetoAmbiente:
    return ParametrosProjetoAmbiente(
        nome_ambiente=val_proj["nome_ambiente"],
        id_uta=val_proj["id_uta"],
        area_m2=val_proj["area_m2"],
        pe_direito_m=val_proj["pe_direito_m"],
        n_pessoas=val_proj["n_pessoas"],
        n_lampadas=val_proj["n_lampadas"],
        pot_lampada_W=val_proj["pot_lampada_W"],
        pot_equipamentos_W=val_proj["pot_equipamentos_W"],
        carga_envelope_W_m2=val_proj["carga_envelope_W_m2"],
        temperatura_interna_C=val_proj["temperatura_interna_C"],
        temperatura_insuflacao_C=val_proj["temperatura_insuflacao_C"],
        n_difusores_insuf=val_proj["n_difusores_insuf"],
        area_face_insuf_m2=val_proj["area_face_insuf_m2"],
        n_difusores_retorno=val_proj["n_difusores_retorno"],
        area_face_retorno_m2=val_proj["area_face_retorno_m2"],
        n_pontos_exaustao=val_proj["n_pontos_exaustao"],
        area_face_exaustao_m2=val_proj["area_face_exaustao_m2"],
        ach_total_projeto=val_proj["ach_total_projeto"],
    )


def montar_dados_normativos(val_nbr: dict) -> DadosNormativosAmbiente:
    return DadosNormativosAmbiente(
        codigo_ambiente=val_nbr["codigo_ambiente_norma"],
        ach_total_min=val_nbr["ach_total_min"],
        ach_ar_exterior_min=val_nbr["ach_ar_exterior_min"],
        fracao_ar_exterior_min=val_nbr["fracao_ar_exterior_min"],
        exige_exaustao=val_nbr["exige_exaustao"],
        ach_exaustao=val_nbr["ach_exaustao"],
        pressurizacao=val_nbr["pressurizacao"],
        ref_nbr=val_nbr["ref_nbr"],
        ref_rdc50=val_nbr["ref_rdc50"],
    )


# =========================================================
# BLOCO 3 - CÁLCULO DA CARGA TÉRMICA E VAZÕES
# =========================================================

def calcular_carga_sensivel(proj: ParametrosProjetoAmbiente,
                            norm: DadosNormativosAmbiente) -> float:
    """
    Calcula a carga térmica sensível aproximada a partir de:
    - pessoas
    - iluminação
    - equipamentos
    - envoltória (simplificada W/m²)
    - (opcionalmente ventilação, se quisermos somar depois)
    """

    # Pessoas
    q_pessoas_W = proj.n_pessoas * GANHO_SENSIVEL_POR_PESSOA_W

    # Iluminação
    pot_ilum_total_W = proj.n_lampadas * proj.pot_lampada_W
    q_ilum_W = pot_ilum_total_W * FATOR_USO_ILUMINACAO

    # Equipamentos
    q_equip_W = proj.pot_equipamentos_W * FATOR_USO_EQUIPAMENTOS

    # Envoltória (simplificado)
    q_env_W = proj.carga_envelope_W_m2 * proj.area_m2

    # Neste primeiro momento, não estamos adicionando explicitamente
    # carga de ventilação (poderemos somar depois com base em Q_ar_exterior).
    q_total_W = q_pessoas_W + q_ilum_W + q_equip_W + q_env_W

    return q_total_W


def calcular_vazoes_ambiente(
    proj: ParametrosProjetoAmbiente,
    norm: DadosNormativosAmbiente
) -> ResultadoVazoesAmbiente:
    """
    1) Calcula volume.
    2) Calcula carga sensível total (W) a partir dos dados brutos.
    3) Calcula ΔT automaticamente a partir das temperaturas.
    4) Calcula vazão por carga térmica.
    5) Calcula vazão normativa por ACH mínimo.
    6) Define vazão de insuflação final = max(normativa, carga).
    7) Calcula ar exterior, exaustão e retorno.
    """

    volume_m3 = proj.area_m2 * proj.pe_direito_m

    # Carga sensível total (W)
    carga_sensivel_W = calcular_carga_sensivel(proj, norm)
    carga_sensivel_kW = carga_sensivel_W / 1000.0

    # ΔT (K) a partir das temperaturas de projeto
    deltaT_K = proj.temperatura_interna_C - proj.temperatura_insuflacao_C
    if deltaT_K <= 0:
        raise ValueError("temperatura_insuflacao_C deve ser menor que temperatura_interna_C.")

    # Propriedades do ar
    rho_ar = 1.2       # kg/m³
    cp_ar = 1000.0     # J/kg.K

    # Vazão por carga térmica (m³/s)
    # Q_carga (W) = ρ * Q(m³/s) * cp * ΔT
    # Q(m³/s) = Q_carga / (ρ * cp * ΔT)
    q_load_m3s = carga_sensivel_W / (rho_ar * cp_ar * deltaT_K)
    q_load_m3h = q_load_m3s * 3600.0

    # Vazão normativa (ACH mínimo)
    ach_total_normativo = norm.ach_total_min
    q_insuf_norm_m3h = volume_m3 * ach_total_normativo

    # ACH base (se quiser forçar um valor > mínimo)
    ach_base = proj.ach_total_projeto or ach_total_normativo
    q_insuf_por_ach_base_m3h = volume_m3 * ach_base

    # Vazão de insuflação final: precisa atender carga e ACH base
    q_insuf_projeto_m3h = max(q_insuf_por_ach_base_m3h, q_load_m3h)

    # ACH efetivo utilizado
    ach_total_utilizado = q_insuf_projeto_m3h / volume_m3 if volume_m3 > 0 else 0.0

    # Vazão mínima de ar exterior
    q_ext_por_ach = volume_m3 * norm.ach_ar_exterior_min
    q_ext_por_fracao = q_insuf_projeto_m3h * norm.fracao_ar_exterior_min
    q_ar_exterior_m3h = max(q_ext_por_ach, q_ext_por_fracao)

    # Vazão de exaustão
    if norm.exige_exaustao and norm.ach_exaustao > 0:
        q_exaustao_m3h = volume_m3 * norm.ach_exaustao
    else:
        q_exaustao_m3h = 0.0

    # Vazão de retorno
    q_retorno_m3h = q_insuf_projeto_m3h - q_exaustao_m3h - q_ar_exterior_m3h
    if q_retorno_m3h < 0:
        q_retorno_m3h = 0.0

    return ResultadoVazoesAmbiente(
        nome_ambiente=proj.nome_ambiente,
        id_uta=proj.id_uta,
        volume_m3=volume_m3,
        carga_sensivel_total_W=carga_sensivel_W,
        carga_sensivel_total_kW=carga_sensivel_kW,
        ach_total_normativo=ach_total_normativo,
        q_insuf_norm_m3h=q_insuf_norm_m3h,
        q_insuf_por_carga_m3h=q_load_m3h,
        ach_total_utilizado=ach_total_utilizado,
        q_insuf_projeto_m3h=q_insuf_projeto_m3h,
        q_ar_exterior_m3h=q_ar_exterior_m3h,
        q_exaustao_m3h=q_exaustao_m3h,
        q_retorno_m3h=q_retorno_m3h,
        dados_normativos=norm
    )


# =========================================================
# BLOCO 4 - DISTRIBUIÇÃO EM DIFUSORES
# =========================================================

def distribuir_por_difusores(
    res_vaz: ResultadoVazoesAmbiente,
    proj: ParametrosProjetoAmbiente
) -> ResultadoDifusoresAmbiente:

    def distribuir(q_total_m3h: float, n: int) -> List[float]:
        if n <= 0 or q_total_m3h <= 0:
            return []
        q_unit = q_total_m3h / n
        return [q_unit for _ in range(n)]

    def velocidades(qs_m3h: List[float], area_m2: float) -> List[float]:
        if area_m2 <= 0:
            return [0.0 for _ in qs_m3h]
        out = []
        for q in qs_m3h:
            q_m3s = q / 3600.0
            v = q_m3s / area_m2
            out.append(v)
        return out

    # Insuflação
    q_insuf = distribuir(res_vaz.q_insuf_projeto_m3h, proj.n_difusores_insuf)
    v_insuf = velocidades(q_insuf, proj.area_face_insuf_m2)

    # Retorno
    q_ret = distribuir(res_vaz.q_retorno_m3h, proj.n_difusores_retorno)
    v_ret = velocidades(q_ret, proj.area_face_retorno_m2)

    # Exaustão
    q_ex = distribuir(res_vaz.q_exaustao_m3h, proj.n_pontos_exaustao)
    v_ex = velocidades(q_ex, proj.area_face_exaustao_m2)

    return ResultadoDifusoresAmbiente(
        vazoes_insuf_por_difusor_m3h=q_insuf,
        velocidades_insuf_face_ms=v_insuf,
        vazoes_retorno_por_difusor_m3h=q_ret,
        velocidades_retorno_face_ms=v_ret,
        vazoes_exaustao_por_ponto_m3h=q_ex,
        velocidades_exaustao_face_ms=v_ex
    )


# =========================================================
# BLOCO 5 - RELATÓRIO
# =========================================================

def imprimir_relatorio(res_vaz: ResultadoVazoesAmbiente,
                       res_dif: ResultadoDifusoresAmbiente) -> None:
    print("=" * 110)
    print(f"AMBIENTE: {res_vaz.nome_ambiente}")
    print(f"UTA:      {res_vaz.id_uta}")
    print(f"Volume:   {res_vaz.volume_m3:.2f} m³")
    print()
    print(">> CARGA TÉRMICA SENSÍVEL (APROX.)")
    print(f"  Q_sensível: {res_vaz.carga_sensivel_total_W:.1f} W  "
          f"({res_vaz.carga_sensivel_total_kW:.2f} kW)")
    print()
    print(">> VAZÕES")
    print(f"  ACH normativo mínimo: {res_vaz.ach_total_normativo:.2f} trocas/h")
    print(f"  Vazão por norma:      {res_vaz.q_insuf_norm_m3h:.2f} m³/h")
    print(f"  Vazão por carga térm.:{res_vaz.q_insuf_por_carga_m3h:.2f} m³/h")
    print(f"  ACH utilizado:        {res_vaz.ach_total_utilizado:.2f} trocas/h")
    print(f"  Vazão insuflação:     {res_vaz.q_insuf_projeto_m3h:.2f} m³/h")
    print(f"  Vazão ar exterior:    {res_vaz.q_ar_exterior_m3h:.2f} m³/h")
    print(f"  Vazão exaustão:       {res_vaz.q_exaustao_m3h:.2f} m³/h")
    print(f"  Vazão retorno:        {res_vaz.q_retorno_m3h:.2f} m³/h")
    print()
    print(">> DIFUSORES - INSUFLAÇÃO")
    for i, (q, v) in enumerate(zip(res_dif.vazoes_insuf_por_difusor_m3h,
                                   res_dif.velocidades_insuf_face_ms), start=1):
        print(f"  INSUF {i:02d}: {q:.2f} m³/h | v_face = {v:.2f} m/s")
    print(">> DIFUSORES - RETORNO")
    for i, (q, v) in enumerate(zip(res_dif.vazoes_retorno_por_difusor_m3h,
                                   res_dif.velocidades_retorno_face_ms), start=1):
        print(f"  RET {i:02d}:   {q:.2f} m³/h | v_face = {v:.2f} m/s")
    print(">> PONTOS DE EXAUSTÃO")
    for i, (q, v) in enumerate(zip(res_dif.vazoes_exaustao_por_ponto_m3h,
                                   res_dif.velocidades_exaustao_face_ms), start=1):
        print(f"  EX {i:02d}:    {q:.2f} m³/h | v_face = {v:.2f} m/s")
    print()
    print("Referências normativas:")
    print(f"  - {res_vaz.dados_normativos.ref_nbr}")
    if res_vaz.dados_normativos.ref_rdc50:
        print(f"  - {res_vaz.dados_normativos.ref_rdc50}")
    print("=" * 110)


# =========================================================
# BLOCO 6 - MAIN
# =========================================================

def main():
    proj = montar_parametros_projeto(VALORES_PROJETO)
    norm = montar_dados_normativos(VALORES_NBR_7256)

    res_vaz = calcular_vazoes_ambiente(proj, norm)
    res_dif = distribuir_por_difusores(res_vaz, proj)

    imprimir_relatorio(res_vaz, res_dif)


if __name__ == "__main__":
    main()
