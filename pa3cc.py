from pathlib import Path

caminho_arquivo = Path(__file__).parent / "carga_01000.txt"
arquivo = open(caminho_arquivo, encoding="utf-8")

# A gente vai fazer com objetos da classe Trecho, e mais facil colocar o alagado
class Trecho:
    def __init__(self, origem, destino, tempo):
        self.origem = origem
        self.destino = destino
        self.tempo = tempo
        self.alagado = False

pontos = [] # Guarda vertice
e_ubs = [] # Guarda vertice
trechos: list[Trecho] = [] # Ele que guarda as arestas. # Vscode n reconheceu, entao coloquei o list.
# A gente vai fazer uma lista de arestas primeiro e depois adapta para uma lista de adjascencia, que fica mais facil de adaptar na proxima semana.

# Funcoes que mexem nas listas (vamos adicionar depois)
def adicionar_ponto(codigo, ubs):
    if codigo in pontos:
        return "DUPLICADO"
    pontos.append(codigo)

    if ubs:
        e_ubs.append(codigo)
    return "OK"    
    
def adicionar_trecho(a, b, tempo):
    if a not in pontos or b not in pontos:
        return "NAOEXISTE"

    if a == b or tempo <= 0:
        return "INVALIDO"

    for trecho in trechos:
        if ((trecho.origem == a and trecho.destino == b) or 
        (trecho.origem == b and trecho.destino == a)):
            return "DUPLICADO"

    novo_trecho = Trecho(a, b, tempo)
    trechos.append(novo_trecho) 
    return "OK"           
    
def alagar_trecho(a, b):
    for trecho in trechos:
        if (trecho.origem == a and trecho.destino == b) or (trecho.origem == b and trecho.destino == a):
            if trecho.alagado:
                return "JA"
            trecho.alagado = True
            return "OK"
    return "NAOEXISTE"

def liberar_trecho(a, b):
    for trecho in trechos:
        if (trecho.origem == a and trecho.destino == b) or (trecho.origem == b and trecho.destino == a):
            if not trecho.alagado:
                return "JA"
            trecho.alagado = False
            return "OK"
    return "NAOEXISTE"

def calcular_passos(origem, destino):
    pass
def calcular_tempo(origem, destino):
    pass
def calcular_rota(origem, destino):
    pass
def buscar_ubs_proxima(origem):
    pass
def listar_isolados():
    pass


# Leitura basica do texto convertendo os comandos
for linha in arquivo:
    partes = linha.split()
    if len(partes) == 0 or partes[0][0] == "#":
        continue

    comando = partes[0]

    if comando == "PONTO":
        codigo = partes[1]
        ubs = (len(partes) > 2 and partes[2] == "UBS")
        print(adicionar_ponto(codigo, ubs)) # coloquei o print nas partes que dá pra rodar
    elif comando == "TRECHO":               # pra ja ir conseguindo rodar o codigo
        print(adicionar_trecho(partes[1], partes[2], int(partes[3])))
    elif comando == "ALAGA":
        print(alagar_trecho(partes[1], partes[2]))
    elif comando == "LIBERA":
        print(liberar_trecho(partes[1], partes[2]))
    elif comando == "PASSOS":
        calcular_passos(partes[1], partes[2])
    elif comando == "TEMPO":
        calcular_tempo(partes[1], partes[2])
    elif comando == "ROTA":
        calcular_rota(partes[1], partes[2])
    elif comando == "UBSPROX":
        buscar_ubs_proxima(partes[1])
    elif comando == "ISOLADOS":
        listar_isolados()

arquivo.close()