"""#1288: o responsavel gravado nas linhas de envio segue a agenda do ERP, sozinho, depois da leitura do dia.

O que estes testes seguram:
(a) com a chave desligada (como nasce), nada muda;
(b) ligada, a linha cujo WhatsApp do responsavel difere do da agenda muda, o "antes" e gravado e desfaz;
(c) grafia diferente do mesmo responsavel (mesmo WhatsApp) NAO e troca;
(d) a linha `sem_responsavel` NAO e religada sozinha;
(e) o cadastro sem responsavel na agenda, ou com dois, fica como esta;
(f) acima do teto, nada e gravado;
(g) o resumo guardado do numero antigo deixa de sair;
(h) a chave tem ficha na lista unica (o painel de Chaves a mostra)."""
from datetime import timedelta

from backend import chaves
from backend import responsavel_do_dia as R
from backend.banco import conexao
from tests.test_1285_reatribuir_responsavel import AGORA, CERES, DJ, DONO, envio, linha, script, ver  # noqa: F401


def na_agenda(cfg, codigo, numero, resp=DONO, canal="dono"):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.agenda (numero, codigo, nome, papeis, contato_setor, contato_nome,
                                                       responsavel_nome, responsavel_whatsapp, responsavel_canal)
                       VALUES (%s, %s, %s, '{cliente}', 'comercial', '', %s, %s, %s)""",
                    (numero, codigo, "Cliente %d" % codigo, resp[0], resp[1], canal))


def ligar(cfg, valor=True):
    with conexao(cfg) as con:
        con.execute("""INSERT INTO atendimento.ajustes (chave, valor) VALUES (%s, %s::jsonb)
                       ON CONFLICT (chave) DO UPDATE SET valor = excluded.valor""", (R.AJUSTE, "true" if valor else "false"))


def test_a_desligada_como_nasce_nada_muda(cfg, tmp_path):
    e = envio(cfg)
    a = linha(cfg, e, 100, "5549911110001")
    na_agenda(cfg, 100, "5549911110001")
    with conexao(cfg) as con:
        assert R.ligado(con) is False
    assert R.seguir(cfg, AGORA, tmp_path)["estado"] == "desligada"
    assert ver(cfg, a)["responsavel_whatsapp"] == CERES[1] and not list(tmp_path.iterdir())


def test_b_ligada_a_linha_segue_a_agenda_grava_o_antes_e_desfaz(cfg, tmp_path):
    e = envio(cfg)
    a = linha(cfg, e, 100, "5549911110001")
    b = linha(cfg, e, 101, "5549911110002", pos=2)
    na_agenda(cfg, 100, "5549911110001")                                      # passou ao dono
    na_agenda(cfg, 101, "5549911110002", resp=CERES, canal="representante")   # continua com a Ceres
    ligar(cfg)
    r = R.seguir(cfg, AGORA, tmp_path)
    assert r["estado"] == "gravado" and r["linhas"] == 1
    la = ver(cfg, a)
    assert (la["responsavel_nome"], la["responsavel_whatsapp"], la["responsavel_canal"]) == (DONO[0], DONO[1], "dono")
    assert ver(cfg, b)["responsavel_whatsapp"] == CERES[1]
    # rodar de novo nao acha mais nada
    assert R.seguir(cfg, AGORA + timedelta(minutes=1), tmp_path)["estado"] == "nada"
    # o "antes" desfaz pelo script de sempre
    with conexao(cfg) as con:
        assert len(script.desfazer(con, r["antes"], True)) == 3   # nome, whatsapp e canal
    assert ver(cfg, a)["responsavel_whatsapp"] == CERES[1]


def test_c_so_a_grafia_do_nome_nao_e_troca(cfg, tmp_path):
    e = envio(cfg)
    a = linha(cfg, e, 100, "5549911110001", resp=("MAICON GREGORY", DONO[1]), canal="dono")
    na_agenda(cfg, 100, "5549911110001")
    ligar(cfg)
    assert R.seguir(cfg, AGORA, tmp_path)["estado"] == "nada"
    assert ver(cfg, a)["responsavel_nome"] == "MAICON GREGORY"


def test_d_a_sem_responsavel_nao_e_religada_sozinha(cfg, tmp_path):
    e = envio(cfg)
    a = linha(cfg, e, 100, "5549911110001", resp=("", ""), canal=None, situacao="sem_responsavel")
    na_agenda(cfg, 100, "5549911110001")
    ligar(cfg)
    assert R.seguir(cfg, AGORA, tmp_path)["estado"] == "nada"
    la = ver(cfg, a)
    assert la["situacao"] == "sem_responsavel" and not la["responsavel_whatsapp"]


def test_e_sem_responsavel_na_agenda_ou_com_dois_fica_como_esta(cfg, tmp_path):
    e = envio(cfg)
    a = linha(cfg, e, 100, "5549911110001")
    b = linha(cfg, e, 101, "5549911110002", pos=2)
    na_agenda(cfg, 100, "5549911110001", resp=("", ""), canal="")             # a agenda nao diz
    na_agenda(cfg, 101, "5549911110002")                                      # diz de dois jeitos
    na_agenda(cfg, 101, "5549911110009", resp=DJ, canal="representante")
    na_agenda(cfg, 200, "5549911110003")                                      # ha agenda com responsavel (nao e "sem_agenda")
    ligar(cfg)
    assert R.seguir(cfg, AGORA, tmp_path)["estado"] == "nada"
    assert ver(cfg, a)["responsavel_whatsapp"] == CERES[1] and ver(cfg, b)["responsavel_whatsapp"] == CERES[1]
    with conexao(cfg) as con:
        assert set(R.da_agenda(con)) == {200}


def test_f_acima_do_teto_nada_e_gravado(cfg, tmp_path, monkeypatch):
    monkeypatch.setattr(R, "TETO", 2)
    e = envio(cfg)
    ids = []
    for k in range(3):
        ids.append(linha(cfg, e, 100 + k, "554991111000%d" % k, pos=k + 1))
        na_agenda(cfg, 100 + k, "554991111000%d" % k)
    ligar(cfg)
    r = R.seguir(cfg, AGORA, tmp_path)
    assert r["estado"] == "teto" and r["linhas"] == 3
    assert all(ver(cfg, i)["responsavel_whatsapp"] == CERES[1] for i in ids) and not list(tmp_path.iterdir())


def test_g_o_resumo_guardado_do_numero_antigo_deixa_de_sair(cfg, tmp_path):
    e = envio(cfg)
    linha(cfg, e, 100, "5549911110001")
    na_agenda(cfg, 100, "5549911110001")
    with conexao(cfg) as con:
        aviso = con.execute("""INSERT INTO atendimento.avisos (tipo, para_nome, para_whatsapp, sobre)
                               VALUES (%s, %s, %s, 'Ceres|1 cliente') RETURNING id""",
                            (R.RESUMO, CERES[0], CERES[1])).fetchone()["id"]
    ligar(cfg)
    r = R.seguir(cfg, AGORA, tmp_path)
    assert r["estado"] == "gravado" and r["avisos"] == 1
    with conexao(cfg) as con:
        a = con.execute("SELECT nao_visto_em, erro FROM atendimento.avisos WHERE id = %s", (aviso,)).fetchone()
    assert a["nao_visto_em"] is not None and "#1285" in a["erro"]


def test_h_a_chave_tem_ficha_e_nasce_desligada():
    f = chaves.ficha(R.AJUSTE)
    assert f is not None and f.tipo == chaves.LIGA and f.padrao is False and f.chamado == "#1288"
