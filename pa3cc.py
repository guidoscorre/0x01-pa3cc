import sys
import time
from pathlib import Path

# A gente vai fazer com objetos da classe Trecho, e mais facil colocar o alagado
class Trecho:
    def __init__(self, origem, destino, tempo):
        self.origem = origem
        self.destino = destino
        self.tempo = tempo
        self.alagado = False

class TabelaHash:
    def __init__(self):
        self.capacidade = 16
        self.chaves = [None] * self.capacidade 
        self.valores = [-1] * self.capacidade
        self.quantidade = 0

    def calcular_hash(self, codigo):
        valor = 2166136261

        for caractere in codigo:
            valor = ((valor ^ ord(caractere)) * 16777619) & 0xFFFFFFFF

        return valor % self.capacidade

    def localizar(self, codigo):
        posicao = self.calcular_hash(codigo)

        while (self.chaves[posicao] is not None and self.chaves[posicao] != codigo):
            posicao = (posicao + 1) % self.capacidade

        return posicao

    def buscar (self, codigo):
        posicao = self.localizar(codigo)

        if self.chaves[posicao] is None:
            return -1

        return self.valores[posicao]

    def inserir(self, codigo, indice):
        if  (self.quantidade + 1) * 10 > self.capacidade * 7:
            self.redimensionar()

        posicao = self.localizar(codigo)

        if self.chaves[posicao] is None:
            self.quantidade += 1


        self.chaves[posicao] = codigo
        self.valores[posicao] = indice

    def redimensionar(self):
        chaves_antigas = self.chaves
        valores_antigos = self.valores

        self.capacidade *= 2
        self.chaves = [None] * self.capacidade
        self.valores = [-1] * self.capacidade
        self.quantidade = 0

        for i in range(len(chaves_antigas)):
            if chaves_antigas[i] is not None:
                self.inserir(chaves_antigas[i], valores_antigos[i])

pontos = [] # Guarda vertice
e_ubs = [] # Guarda vertice
trechos: list[Trecho] = [] # Ele que guarda as arestas. # Vscode n reconheceu, entao coloquei o list.
# A gente vai fazer uma lista de arestas primeiro e depois adapta para uma lista de adjascencia, que fica mais facil de adaptar na proxima semana.

indices = TabelaHash()

# Funcoes que mexem nas listas (vamos adicionar depois)
def adicionar_ponto(codigo, ubs):
    if buscar_indice(codigo) != -1:
        return "DUPLICADO"
    
    indice = len(pontos)

    pontos.append(codigo)    
    indices.inserir(codigo, indice)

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

def buscar_indice(codigo):

    return indices.buscar(codigo)    

def dijkstra(origem):
    n = len(pontos)

    distancias = [float("inf")] * n
    visitados = [False] * n
    predecessores = [-1] * n

    indice_origem  = buscar_indice(origem)

    if indice_origem == -1:
        return distancias, predecessores

    distancias[indice_origem] = 0

    for _ in range(n):
        atual = -1
        menor = float("inf")

        #busca o vertice com menor distancia
        for i in range(n):
            if not visitados[i] and distancias[i] < menor:
                menor = distancias[i]
                atual = i

        #nao existe mais pontos que podem ser alcancados
        if atual == -1:
            break

        visitados[atual] = True

        #percorre a lista de arestas
        for trecho in trechos:

            if trecho.alagado:
                 continue

            if trecho.origem == pontos[atual]:
                vizinho = trecho.destino

            elif trecho.destino == pontos[atual]:
                vizinho = trecho.origem

            else:
                continue

            indice_vizinho = buscar_indice(vizinho)

            if visitados[indice_vizinho]:
                continue

            nova_distancia = distancias[atual] + trecho.tempo

            if nova_distancia < distancias[indice_vizinho]:
                distancias[indice_vizinho] = nova_distancia
                predecessores[indice_vizinho] = atual

    return distancias, predecessores
def pegar_vizinhos(ponto):
    vizinhos = []
    for trecho in trechos:
        if trecho.alagado:
            continue 
        if trecho.origem == ponto:
            vizinhos.append((trecho.destino, trecho.tempo))
        elif trecho.destino == ponto:
            vizinhos.append((trecho.origem, trecho.tempo))
    return vizinhos

def calcular_passos(origem, destino):
    if origem not in pontos or destino not in pontos:
        return "NAOEXISTE"
    if origem == destino:
        return "0"

    fila = [(origem, 0)]
    visitados = [origem]

    while len(fila) > 0:
        atual, passos = fila.pop(0)

        if atual == destino:
            return str(passos)

        for vizinho, tempo_trecho in pegar_vizinhos(atual):
            if vizinho not in visitados:
                visitados.append(vizinho)
                fila.append((vizinho, passos + 1))
    return "SEMCAMINHO"

def achar_rota(origem, destino): # vou fazer pras 2
    fila = [(0, origem, [origem])]
    visitados = []

    while len(fila) > 0:
        menor = 0
        for i in range(len(fila)):
            if fila[i][0] < fila[menor][0]:
                menor = i

        tempo_atual, atual, rota_atual = fila.pop(menor)

        if atual in visitados:
            continue
        visitados.append(atual)

        if atual == destino:
            return tempo_atual, rota_atual

        for vizinho, tempo_trecho in pegar_vizinhos(atual):
            if vizinho not in visitados:
                novo_tempo = tempo_atual + tempo_trecho
                nova_rota = rota_atual + [vizinho]
                fila.append((novo_tempo, vizinho, nova_rota))

    return None, None

def calcular_tempo(origem, destino):
    if origem not in pontos or destino not in pontos:
        return "NAOEXISTE"
    if origem == destino:
        return "0"

    tempo, rota = achar_rota(origem, destino)
    if tempo == None:
        return "SEMCAMINHO"
    return str(tempo)

def calcular_rota(origem, destino):
    if origem not in pontos or destino not in pontos:
        return "NAOEXISTE"
    if origem == destino:
        return "0 " + origem

    tempo, rota = achar_rota(origem, destino)
    if rota == None:
        return "SEMCAMINHO"

    texto = str(tempo)
    for ponto in rota:
        texto = texto + " " + ponto
    return texto

def buscar_ubs_proxima(origem):
    if origem not in pontos:
        return "NAOEXISTE"
        
    if origem in e_ubs:
        return f"{origem} 0"

    if len(e_ubs) == 0:
        return "NENHUMA" 

    distancias, predecessores = dijkstra(origem)

    melhor_ubs = None
    menor_tempo = float("inf")

    for ubs in e_ubs:
        indice = buscar_indice(ubs)
        tempo = distancias[indice]

        if tempo == float("inf"):
            continue

        if tempo < menor_tempo:
            menor_tempo = tempo
            melhor_ubs = ubs

        elif tempo == menor_tempo:
            if ubs < melhor_ubs:
                melhor_ubs = ubs

    if melhor_ubs is None:
        return "NENHUMA"

    return f"{melhor_ubs} {menor_tempo}"

def listar_isolados():
    visitados = []
    fila = []

    #coloca as ubs como ponto de partida
    for ubs in e_ubs:
        visitados.append(ubs)
        fila.append(ubs)

    inicio = 0

    #BFS com multiplas origens
    while inicio < len(fila):
        atual = fila[inicio]
        inicio += 1

        for trecho in trechos:

            #ignora os trechos alagados
            if trecho.alagado:
                continue

            #verifica se os dois sentidos
            if trecho.origem == atual:
                vizinho = trecho.destino

            elif trecho.destino == atual:
                vizinho = trecho.origem

            else: 
                continue

            #visita os pontos que ainda nao foram alcançados
            if vizinho not in visitados:
                visitados.append(vizinho)
                fila.append(vizinho)
    
    #identifica os pontos isolados
    isolados = []

    for ponto in pontos:
        if ponto not in visitados:
            isolados.append(ponto)
    
    #insertion sort
    for i in range(1, len(isolados)):
        chave = isolados[i]
        j = i - 1

        while j >= 0 and isolados [j] > chave:
            isolados[j + 1] = isolados[j]
            j -= 1

        isolados[j + 1] = chave

    print(len(isolados))

    for ponto in isolados:
        print(ponto)

caminho_arquivo = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / "carga_01000.txt"
with open(caminho_arquivo, encoding="utf-8") as arquivo:
    linhas = arquivo.readlines()

inicio = time.perf_counter()

# Leitura basica do texto convertendo os comandos
for linha in linhas:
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
        print(calcular_passos(partes[1], partes[2]))
    elif comando == "TEMPO":
        print(calcular_tempo(partes[1], partes[2]))
    elif comando == "ROTA":
        print(calcular_rota(partes[1], partes[2]))
    elif comando == "UBSPROX":
        print(buscar_ubs_proxima(partes[1]))
    elif comando == "ISOLADOS":
        listar_isolados()

fim = time.perf_counter()
tempo_ms = (fim - inicio) * 1000
print(f"TEMPO_MS {tempo_ms:.2f}", file=sys.stderr)
